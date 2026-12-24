"""驱动层通用接口、脱敏格式化与最小开/读/关流程。"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol

from jc.core.driver.zlgcan import (
    INVALID_DEVICE_HANDLE,
    STATUS_ERR,
    STATUS_OK,
    ZCAN_USBCANFD_100U,
    ZcanDeviceInfo,
)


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
class OpenResult:
    """单次设备打开-读取-关闭流程的完整执行结果。"""

    ok: bool
    stage: str
    message: str
    handle_opened: bool
    handle_closed: bool
    summary: DeviceSummary | None = None


class CanDeviceBackend(Protocol):
    """最小底层设备接口：仅约定打开、读信息、关闭。"""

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
    """对设备序列号脱敏，避免公开记录泄露真实序列号。"""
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


def open_inspect_close(
    backend: CanDeviceBackend,
    device_type: int = ZCAN_USBCANFD_100U,
    device_index: int = 0,
) -> OpenResult:
    """执行最小闭环：Open -> GetDeviceInf -> Close（打开成功后必尝试关闭）。"""
    handle = backend.open_device(device_type, device_index, 0)
    if handle == INVALID_DEVICE_HANDLE:
        return OpenResult(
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
        return OpenResult(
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
        return OpenResult(
            ok=False,
            stage="close",
            message=f"读取设备信息成功，但 ZCAN_CloseDevice 返回失败 ({close_status})。",
            handle_opened=True,
            handle_closed=False,
            summary=summary,
        )

    return OpenResult(
        ok=True,
        stage="done",
        message="打开、读取设备信息并关闭全部成功。",
        handle_opened=True,
        handle_closed=True,
        summary=summary,
    )
