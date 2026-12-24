"""jc 上位机命令行入口（当前仅提供 `open` 子命令，对应实验 01-B）。"""

from __future__ import annotations

import argparse
import ctypes
from pathlib import Path
import struct
import sys

from jc.core.driver import (
    CanDeviceBackend,
    MockZlgBackend,
    ZCAN_USBCANFD_100U,
    ZcanDeviceInfo,
    ZlgDllBackend,
    open_inspect_close,
)


def build_arg_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="jc", description="jc · 通用 CAN/CAN FD 上位机工具")
    subparsers = parser.add_subparsers(dest="command", required=True)

    open_parser = subparsers.add_parser("open", help="实验 01-B：打开设备、读取设备信息并关闭")
    open_parser.add_argument(
        "--mode",
        choices=("mock", "zlg"),
        default="mock",
        help="运行模式：mock（模拟演练，默认）或 zlg（Windows 真机 SDK）",
    )
    open_parser.add_argument(
        "--scenario",
        choices=MockZlgBackend.VALID_SCENARIOS,
        default="ok",
        help="仅 mock 模式生效：选择模拟场景",
    )
    open_parser.add_argument(
        "--dll",
        type=Path,
        default=Path("zlgcan.dll"),
        help="仅 zlg 模式生效：zlgcan.dll 路径（须与 kerneldlls/ 同目录）",
    )
    open_parser.add_argument(
        "--device-type",
        type=int,
        default=ZCAN_USBCANFD_100U,
        help="设备类型号（默认 42 = USBCANFD-100U；200U=41，MINI=43）",
    )
    open_parser.add_argument(
        "--device-index",
        type=int,
        default=0,
        help="设备索引号（单台设备为 0）",
    )
    return parser


def _run_open_command(args: argparse.Namespace) -> int:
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

    result = open_inspect_close(backend, device_type=args.device_type, device_index=args.device_index)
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


def main(argv: list[str] | None = None) -> int:
    args = build_arg_parser().parse_args(argv)
    if args.command == "open":
        return _run_open_command(args)
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
