"""实验 01-B：最小 CAN 盒打开、读取设备信息并关闭（Python 白盒切片）。

验证范围：
- `--mode mock`：无真机时验证主流程、错误定位与 `finally` 资源释放。
- `--mode zlg`：在 Windows 真机上加载官方 `zlgcan.dll`（同级须有 `kerneldlls/`），
  仅执行 OpenDevice -> GetDeviceInf -> CloseDevice，不初始化 CAN 通道、不收发报文。

参考：
- 《ZLGCAN 接口函数使用手册 V1.21》第 5、37–38、132 页
- experiments/01-device-open.md
"""

from __future__ import annotations

import argparse
import ctypes
from dataclasses import dataclass
from pathlib import Path
import os
import struct
import sys
from typing import Protocol


# 手册 V1.21 附录 1（p.132）设备类型号；实际调用仍以本机 zlgcan.h 为准
ZCAN_USBCANFD_200U = 41
ZCAN_USBCANFD_100U = 42
ZCAN_USBCANFD_MINI = 43

STATUS_ERR = 0
STATUS_OK = 1
INVALID_DEVICE_HANDLE = 0


class ZcanDeviceInfo(ctypes.Structure):
    """对应手册 V1.21 程序清单 3.1 的 ZCAN_DEVICE_INFO。

    注意：ctypes.Structure 默认遵循平台 C 结构体对齐规则。
    若本机 zlgcan.h 对该结构体启用了 `#pragma pack(1)`，请在真机核对
    `ctypes.sizeof(ZcanDeviceInfo)`（默认对齐为 80 字节，1 字节对齐为 79 字节）。
    """

    _fields_ = [
        ("hw_Version", ctypes.c_ushort),
        ("fw_Version", ctypes.c_ushort),
        ("dr_Version", ctypes.c_ushort),
        ("in_Version", ctypes.c_ushort),
        ("irq_Num", ctypes.c_ushort),
        ("can_Num", ctypes.c_ubyte),
        ("str_Serial_Num", ctypes.c_char * 20),
        ("str_hw_Type", ctypes.c_char * 40),
        ("reserved", ctypes.c_ushort * 4),
    ]


@dataclass(frozen=True)
class DeviceSummary:
    """面向终端与实验记录的可公开设备摘要（序列号已脱敏）。"""

    hw_version: str
    fw_version: str
    dr_version: str
    in_version: str
    can_channels: int
    hw_type: str
    serial_masked: str


@dataclass(frozen=True)
class OpenExperimentResult:
    """单次实验 01-B 的完整执行结果，便于区分各阶段失败与资源释放状态。"""

    ok: bool
    stage: str
    message: str
    handle_opened: bool
    handle_closed: bool
    summary: DeviceSummary | None = None


class CanDeviceBackend(Protocol):
    """实验 01-B 所需的最小底层接口：仅打开、读信息、关闭。"""

    def open_device(self, device_type: int, device_index: int, reserved: int = 0) -> int: ...

    def get_device_info(self, handle: int) -> tuple[int, ZcanDeviceInfo]: ...

    def close_device(self, handle: int) -> int: ...


def format_bcd_version(raw: int) -> str:
    """按手册 p.5 说明格式化 16 进制版本号，例如 0x0100 -> V1.00。"""
    major = (raw >> 8) & 0xFF
    minor = raw & 0xFF
    return f"V{major}.{minor:02X}"


def decode_c_string(raw: bytes) -> str:
    """将固定长度 C 字符数组按 NUL 截断并解码为可读字符串。"""
    return raw.split(b"\x00", 1)[0].decode("ascii", errors="replace").strip()


def mask_serial(serial: str) -> str:
    """对设备序列号脱敏，避免公开仓库泄露真实序列号。"""
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"


def summarize_device_info(info: ZcanDeviceInfo) -> DeviceSummary:
    """将原始 C 结构体转换为可安全打印的摘要对象。"""
    return DeviceSummary(
        hw_version=format_bcd_version(info.hw_Version),
        fw_version=format_bcd_version(info.fw_Version),
        dr_version=format_bcd_version(info.dr_Version),
        in_version=format_bcd_version(info.in_Version),
        can_channels=int(info.can_Num),
        hw_type=decode_c_string(bytes(info.str_hw_Type)),
        serial_masked=mask_serial(decode_c_string(bytes(info.str_Serial_Num))),
    )


class MockZlgBackend:
    """模拟后端：无真机时演练正常流程与典型失败分支。

    支持的 scenario：
    - ok: 正常打开、读信息、关闭
    - open_fail: 模拟设备未插入或已被占用（OpenDevice 返回 0）
    - info_fail: 模拟打开成功但 GetDeviceInf 返回 0（验证 finally 仍关闭）
    - close_fail: 模拟关闭返回 0
    - load_fail: 模拟 DLL 加载失败（位数不匹配或缺少 kerneldlls）
    """

    VALID_SCENARIOS = ("ok", "open_fail", "info_fail", "close_fail", "load_fail")

    def __init__(self, scenario: str = "ok") -> None:
        if scenario not in self.VALID_SCENARIOS:
            raise ValueError(f"不支持的模拟场景: {scenario}，可选: {self.VALID_SCENARIOS}")
        if scenario == "load_fail":
            raise OSError("模拟 DLL 加载失败：请核对 Python/DLL 位数（x64）及同级 kerneldlls 目录")
        self.scenario = scenario
        self._active_handle: int | None = None
        self._next_handle = 0x1001
        self.closed_handles: list[int] = []

    def open_device(self, device_type: int, device_index: int, reserved: int = 0) -> int:
        # 手册 p.37：同一设备只能被打开一次
        if self.scenario == "open_fail" or self._active_handle is not None:
            return INVALID_DEVICE_HANDLE
        if device_type != ZCAN_USBCANFD_100U or device_index != 0 or reserved != 0:
            return INVALID_DEVICE_HANDLE
        handle = self._next_handle
        self._next_handle += 1
        self._active_handle = handle
        return handle

    def get_device_info(self, handle: int) -> tuple[int, ZcanDeviceInfo]:
        info = ZcanDeviceInfo()
        if handle != self._active_handle or self.scenario == "info_fail":
            return STATUS_ERR, info
        info.hw_Version = 0x0100
        info.fw_Version = 0x0102
        info.dr_Version = 0x0100
        info.in_Version = 0x0121
        info.irq_Num = 0
        info.can_Num = 1
        info.str_Serial_Num = b"MOCKSN00012345"
        info.str_hw_Type = b"USBCANFD-100U (MOCK)"
        return STATUS_OK, info

    def close_device(self, handle: int) -> int:
        if handle != self._active_handle:
            return STATUS_ERR
        self._active_handle = None
        self.closed_handles.append(handle)
        if self.scenario == "close_fail":
            return STATUS_ERR
        return STATUS_OK


class ZlgDllBackend:
    """真机后端：通过 ctypes 加载 Windows 下的 zlgcan.dll。"""

    def __init__(self, dll_path: Path) -> None:
        if sys.platform != "win32":
            raise RuntimeError("zlgcan.dll 仅支持 Windows；当前非 Windows 环境请使用 --mode mock")
        resolved = dll_path.expanduser().resolve()
        if not resolved.is_file():
            raise FileNotFoundError(f"未找到 DLL 文件: {resolved}")

        # 确保 Windows 能找到同级的 kerneldlls 目录
        self._dll_dir_handle = None
        if hasattr(os, "add_dll_directory"):
            self._dll_dir_handle = os.add_dll_directory(str(resolved.parent))

        self._dll = ctypes.WinDLL(str(resolved))

        self._dll.ZCAN_OpenDevice.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_uint]
        self._dll.ZCAN_OpenDevice.restype = ctypes.c_void_p

        self._dll.ZCAN_GetDeviceInf.argtypes = [ctypes.c_void_p, ctypes.POINTER(ZcanDeviceInfo)]
        self._dll.ZCAN_GetDeviceInf.restype = ctypes.c_uint

        self._dll.ZCAN_CloseDevice.argtypes = [ctypes.c_void_p]
        self._dll.ZCAN_CloseDevice.restype = ctypes.c_uint

    def open_device(self, device_type: int, device_index: int, reserved: int = 0) -> int:
        handle = self._dll.ZCAN_OpenDevice(device_type, device_index, reserved)
        return int(handle or INVALID_DEVICE_HANDLE)

    def get_device_info(self, handle: int) -> tuple[int, ZcanDeviceInfo]:
        info = ZcanDeviceInfo()
        status = int(self._dll.ZCAN_GetDeviceInf(ctypes.c_void_p(handle), ctypes.byref(info)))
        return status, info

    def close_device(self, handle: int) -> int:
        return int(self._dll.ZCAN_CloseDevice(ctypes.c_void_p(handle)))


def run_device_open(
    backend: CanDeviceBackend,
    device_type: int = ZCAN_USBCANFD_100U,
    device_index: int = 0,
) -> OpenExperimentResult:
    """执行实验 01-B：Open -> GetDeviceInf -> Close（保证打开成功后必尝试关闭）。"""
    handle = backend.open_device(device_type, device_index, 0)
    if handle == INVALID_DEVICE_HANDLE:
        return OpenExperimentResult(
            ok=False,
            stage="open",
            message=(
                f"ZCAN_OpenDevice({device_type}, {device_index}, 0) 返回无效句柄 (0)。"
                "请检查设备连接、类型号、索引，以及是否被 ZCANPRO 或其他程序占用。"
            ),
            handle_opened=False,
            handle_closed=False,
        )

    summary: DeviceSummary | None = None
    info_status = STATUS_ERR
    close_status = STATUS_ERR
    try:
        info_status, raw_info = backend.get_device_info(handle)
        if info_status == STATUS_OK:
            summary = summarize_device_info(raw_info)
    finally:
        close_status = backend.close_device(handle)

    closed = close_status == STATUS_OK

    if info_status != STATUS_OK:
        return OpenExperimentResult(
            ok=False,
            stage="get_info",
            message=(
                f"设备已打开，但 ZCAN_GetDeviceInf 返回失败 ({info_status})；"
                f"关闭状态: {'STATUS_OK' if closed else f'STATUS_ERR({close_status})'}。"
            ),
            handle_opened=True,
            handle_closed=closed,
        )

    if not closed:
        return OpenExperimentResult(
            ok=False,
            stage="close",
            message=f"读取设备信息成功，但 ZCAN_CloseDevice 返回失败 ({close_status})。",
            handle_opened=True,
            handle_closed=False,
            summary=summary,
        )

    return OpenExperimentResult(
        ok=True,
        stage="done",
        message="打开、读取设备信息并关闭全部成功。",
        handle_opened=True,
        handle_closed=True,
        summary=summary,
    )


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="实验 01-B：识别并打开 ZLG USBCANFD 盒")
    parser.add_argument(
        "--mode",
        choices=("mock", "zlg"),
        default="mock",
        help="运行模式：mock（模拟演练，默认）或 zlg（Windows 真机 SDK）",
    )
    parser.add_argument(
        "--scenario",
        choices=MockZlgBackend.VALID_SCENARIOS,
        default="ok",
        help="仅 mock 模式生效：选择模拟场景",
    )
    parser.add_argument(
        "--dll",
        type=Path,
        default=Path("zlgcan.dll"),
        help="仅 zlg 模式生效：zlgcan.dll 路径（须与 kerneldlls/ 同目录）",
    )
    parser.add_argument(
        "--device-type",
        type=int,
        default=ZCAN_USBCANFD_100U,
        help="设备类型号（默认 42 = USBCANFD-100U；200U=41，MINI=43）",
    )
    parser.add_argument(
        "--device-index",
        type=int,
        default=0,
        help="设备索引号（单台设备为 0）",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    pointer_bits = struct.calcsize("P") * 8
    print(f"[env] platform={sys.platform} python_bits={pointer_bits} struct_size={ctypes.sizeof(ZcanDeviceInfo)}")

    try:
        if args.mode == "mock":
            print(f"[mode] mock (scenario={args.scenario}) —— 非真机验证")
            backend: CanDeviceBackend = MockZlgBackend(scenario=args.scenario)
        else:
            print(f"[mode] zlg (dll={args.dll}) —— 真机验证")
            backend = ZlgDllBackend(args.dll)
    except Exception as exc:
        print(f"[FAIL][load] {exc}")
        return 1

    result = run_device_open(backend, device_type=args.device_type, device_index=args.device_index)
    if result.summary is not None:
        s = result.summary
        print(
            "[info] "
            f"hw_type={s.hw_type!r} channels={s.can_channels} "
            f"hw={s.hw_version} fw={s.fw_version} dr={s.dr_version} in={s.in_version} "
            f"serial={s.serial_masked}"
        )

    tag = "OK" if result.ok else "FAIL"
    print(f"[{tag}][{result.stage}] {result.message}")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
