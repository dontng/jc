"""第三讲配套可执行代码：位运算、字节串（bytes）与 ctypes 内存布局。

对应工程源码：
- src/jc/core/driver/base.py（format_bcd_version / decode_c_string / mask_serial）
- src/jc/core/driver/zlgcan.py（ZcanDeviceInfo / ZlgDllBackend）

运行方式：
    python python-learning/lessons/03_bytes_bits_ctypes.py
"""

from __future__ import annotations

import ctypes
import struct


def format_bcd_version(raw: int) -> str:
    """将 16 位十六进制版本号（如 0x0121）拆分为可读字符串 V1.21。"""
    major = (raw >> 8) & 0xFF
    minor = raw & 0xFF
    return f"V{major}.{minor:02X}"


def decode_c_string(raw: bytes) -> str:
    """按 C 字符串规则在首个 NUL (0x00) 处截断并解码为 str。"""
    before_nul = raw.split(b"\x00", 1)[0]
    return before_nul.decode("ascii", errors="replace").strip()


def mask_serial(serial: str) -> str:
    """对序列号脱敏：长度 > 4 时仅保留首尾各 2 位。"""
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"


class DemoZcanDeviceInfo(ctypes.Structure):
    """对应官方 x64 zlgcan.h 的 ZCAN_DEVICE_INFO（自然对齐 80 字节）。"""

    # 取消下面这行注释可对比 `#pragma pack(1)`（总大小变为 79，reserved 偏移变为 71）：
    # _pack_ = 1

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


def inspect_struct_memory() -> None:
    """打印结构体总大小、对齐值、每个字段的偏移与大小，以及原始字节视图。"""
    pointer_bits = struct.calcsize("P") * 8
    print(f"Python 指针位数={pointer_bits}, sizeof={ctypes.sizeof(DemoZcanDeviceInfo)}, align={ctypes.alignment(DemoZcanDeviceInfo)}")
    for name, _ in DemoZcanDeviceInfo._fields_:
        desc = getattr(DemoZcanDeviceInfo, name)
        print(f"  {name:<15} offset={desc.offset:<2} size={desc.size}")

    # 模拟 DLL 通过指针原地填充结构体
    info = DemoZcanDeviceInfo(
        hw_Version=0x0100,
        fw_Version=0x0121,
        can_Num=1,
        str_Serial_Num=b"SN202600012345",
        str_hw_Type=b"USBCANFD-100U",
    )
    ptr = ctypes.byref(info)
    raw_bytes = bytes(info)
    print(f"byref={ptr}, 序列化总字节数={len(raw_bytes)}, 前 12 字节={raw_bytes[:12].hex(' ')}")
    print(
        "解析结果:",
        format_bcd_version(info.hw_Version),
        format_bcd_version(info.fw_Version),
        decode_c_string(bytes(info.str_hw_Type)),
        mask_serial(decode_c_string(bytes(info.str_Serial_Num))),
    )


def main() -> int:
    print("=== 1. 位运算与版本号格式化 ===")
    for raw in (0x0100, 0x0102, 0x0121, 0x020A):
        print(f"  0x{raw:04X} -> {format_bcd_version(raw)}")

    print("\n=== 2. C 字节缓冲截断与脱敏 ===")
    raw_c_buf = b"USBCANFD-100U\x00DIRTY_TAIL_BYTES"
    print(f"  原始 bytes : {raw_c_buf!r}")
    print(f"  解码结果   : {decode_c_string(raw_c_buf)!r}")
    print(f"  序列号脱敏 : {mask_serial('MOCKSN00012345')} / {mask_serial('1234')} / {mask_serial('   ')}")

    print("\n=== 3. ctypes.Structure 内存布局 ===")
    inspect_struct_memory()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
