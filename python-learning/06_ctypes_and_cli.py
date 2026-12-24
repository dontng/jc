"""第 06 阶：ctypes C 结构体内存对齐 + argparse 命令行 + 程序入口 main()。

学完本文件，你可以直接看懂 python/exp01_device_open.py 的剩余全部内容：
- 第 35–51 行：ZcanDeviceInfo(ctypes.Structure) 与 80 字节自然对齐
- 第 182–219 行：ZlgDllBackend 里的 argtypes / restype / byref
- 第 284–351 行：build_arg_parser()、main() 与 if __name__ == "__main__":

运行方式：
    python python-learning/06_ctypes_and_cli.py
    python python-learning/06_ctypes_and_cli.py --device-type 41 --device-index 1
"""

from __future__ import annotations

import argparse
import ctypes
import struct


# 1. ctypes.Structure：在 Python 里精确描述 C 语言的 struct 内存布局
#    下面就是 exp01 里的 ZCAN_DEVICE_INFO（对照手册 V1.21 程序清单 3.1）。
class DemoDeviceInfo(ctypes.Structure):
    _fields_ = [
        ("hw_Version", ctypes.c_ushort),     # 2 字节，偏移 0
        ("fw_Version", ctypes.c_ushort),     # 2 字节，偏移 2
        ("dr_Version", ctypes.c_ushort),     # 2 字节，偏移 4
        ("in_Version", ctypes.c_ushort),     # 2 字节，偏移 6
        ("irq_Num", ctypes.c_ushort),        # 2 字节，偏移 8
        ("can_Num", ctypes.c_ubyte),         # 1 字节，偏移 10
        ("str_Serial_Num", ctypes.c_char * 20),  # 20 字节，偏移 11..30
        ("str_hw_Type", ctypes.c_char * 40),     # 40 字节，偏移 31..70
        # 注意：reserved 是 2 字节对齐的 ushort 数组，偏移 71 会自动空出 1 字节填充！
        ("reserved", ctypes.c_ushort * 4),   # 8 字节，偏移 72..79
    ]


def show_struct_layout() -> None:
    print(f"当前 Python 指针位数 = {struct.calcsize('P') * 8} 位")
    print(f"sizeof(DemoDeviceInfo) = {ctypes.sizeof(DemoDeviceInfo)} 字节, alignment = {ctypes.alignment(DemoDeviceInfo)}")
    for field_name, _ in DemoDeviceInfo._fields_:
        field_desc = getattr(DemoDeviceInfo, field_name)
        print(f"  {field_name:<15} offset={field_desc.offset:<2} size={field_desc.size}")

    # ctypes.byref(info) 等价于 C 里的 &info（把结构体地址传给 DLL 函数去填充）
    info = DemoDeviceInfo(can_Num=1, str_hw_Type=b"USBCANFD-100U")
    pointer_arg = ctypes.byref(info)
    print("byref 传参对象:", pointer_arg, "-> can_Num =", info.can_Num)


# 2. argparse：解析终端里敲的 --device-type 42 --device-index 0
def parse_cli(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="第 06 阶：命令行参数演示")
    parser.add_argument("--device-type", type=int, default=42, help="设备类型号（默认 42）")
    parser.add_argument("--device-index", type=int, default=0, help="设备索引（默认 0）")
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_cli(argv)
    print(f"[cli] device_type={args.device_type} device_index={args.device_index}")
    show_struct_layout()
    return 0


# 3. 为什么几乎所有可运行脚本底部都有这两行？
#    - 直接运行 `python 06_ctypes_and_cli.py` 时，__name__ == "__main__"，会执行 main()；
#    - 被单元测试 `import` 时，__name__ 是模块名，不会自动执行 main()，方便单测单独调用函数。
if __name__ == "__main__":
    raise SystemExit(main())

# 4. 动手改一处（验证理解）：
#    (1) 在 DemoDeviceInfo 类里临时加一行 `_pack_ = 1`，再运行看 sizeof 从 80 变成 79、
#        reserved 的 offset 从 72 变成 71（这就是 C 语言 `#pragma pack(1)` 的效果）。
#    (2) 在终端传一个非法数字 `--device-type abc`，观察 argparse 自动给出的报错提示。
