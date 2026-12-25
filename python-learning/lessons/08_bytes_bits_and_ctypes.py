"""第 08 章配套程序：十六进制与位运算、bytes 解码、ctypes.Structure 内存对齐。

对应工程源码：
- src/jc/core/driver/base.py
- src/jc/core/driver/zlgcan.py

运行方式：
    python python-learning/lessons/08_bytes_bits_and_ctypes.py
"""

from __future__ import annotations

import ctypes
import struct


def format_bcd_version(raw: int) -> str:
    major = (raw >> 8) & 0xFF
    minor = raw & 0xFF
    return f"V{major}.{minor:02X}"


def decode_c_string(raw: bytes) -> str:
    before_nul = raw.split(b"\x00", 1)[0]
    return before_nul.decode("ascii", errors="replace").strip()


class DemoZcanDeviceInfo(ctypes.Structure):
    """对应官方 x64 zlgcan.h 的 ZCAN_DEVICE_INFO（自然对齐 80 字节）。"""

    # 取消下面这行注释可对比 1 字节紧凑对齐（总大小变为 79，reserved 偏移变为 71）：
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


def main() -> int:
    print("=== 1. 位运算解析版本号 ===")
    for raw in (0x0100, 0x0102, 0x0121, 0x020A):
        print(f"  0x{raw:04X} -> {format_bcd_version(raw)}")

    print("\n=== 2. bytes 与 C 字符串 NUL 截断 ===")
    raw_buf = b"USBCANFD-100U\x00DIRTY_TAIL"
    print(f"  原始 bytes : {raw_buf!r}")
    print(f"  解码结果   : {decode_c_string(raw_buf)!r}")

    print("\n=== 3. ctypes.Structure 内存布局与 byref ===")
    bits = struct.calcsize("P") * 8
    print(f"  Python 位数={bits}, sizeof={ctypes.sizeof(DemoZcanDeviceInfo)}, align={ctypes.alignment(DemoZcanDeviceInfo)}")
    for name, _ in DemoZcanDeviceInfo._fields_:
        desc = getattr(DemoZcanDeviceInfo, name)
        print(f"  {name:<15} offset={desc.offset:<2} size={desc.size}")

    info = DemoZcanDeviceInfo(
        hw_Version=0x0100,
        fw_Version=0x0121,
        can_Num=1,
        str_hw_Type=b"USBCANFD-100U",
    )
    ptr = ctypes.byref(info)
    raw_bytes = bytes(info)
    print(f"  byref={ptr}, 总字节数={len(raw_bytes)}, 前 12 字节={raw_bytes[:12].hex(' ')}")
    print(f"  读出结果: hw={format_bcd_version(info.hw_Version)}, fw={format_bcd_version(info.fw_Version)}, model={decode_c_string(bytes(info.str_hw_Type))}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
