"""第四讲配套可执行代码：argparse 子命令、Path 路径与 unittest 单元测试。

对应工程源码：
- pyproject.toml
- src/jc/cli.py
- tests/test_driver_open.py

运行方式：
    python python-learning/lessons/04_cli_packaging_testing.py
"""

from __future__ import annotations

import argparse
from pathlib import Path
import unittest


def build_parser() -> argparse.ArgumentParser:
    """构建带子命令的参数解析器（与 src/jc/cli.py 同构）。"""
    parser = argparse.ArgumentParser(prog="jc-demo", description="第四讲：子命令解析演示")
    subparsers = parser.add_subparsers(dest="command", required=True)

    open_cmd = subparsers.add_parser("open", help="打开并读取设备信息")
    open_cmd.add_argument("--mode", choices=("mock", "zlg"), default="mock")
    open_cmd.add_argument("--device-type", type=int, default=42)
    open_cmd.add_argument("--dll", type=Path, default=Path("zlgcan.dll"))
    return parser


def run_cli(argv: list[str]) -> tuple[int, str]:
    """解析给定参数列表，返回 (退出码, 描述信息)。"""
    args = build_parser().parse_args(argv)
    if args.command == "open":
        if args.mode == "zlg" and not args.dll.is_file():
            return 1, f"DLL 不存在: {args.dll}"
        return 0, f"command={args.command} mode={args.mode} type={args.device_type} dll={args.dll}"
    return 2, "未知子命令"


class TestLesson04Cli(unittest.TestCase):
    """使用标准库 unittest 验证成功路径、失败路径与参数校验。"""

    def test_default_mock_args(self) -> None:
        code, msg = run_cli(["open"])
        self.assertEqual(code, 0)
        self.assertIn("mode=mock", msg)
        self.assertIn("type=42", msg)

    def test_custom_device_type(self) -> None:
        code, msg = run_cli(["open", "--mode", "mock", "--device-type", "41"])
        self.assertEqual(code, 0)
        self.assertIn("type=41", msg)

    def test_missing_dll_returns_nonzero(self) -> None:
        code, msg = run_cli(["open", "--mode", "zlg", "--dll", "nonexistent_zlgcan.dll"])
        self.assertEqual(code, 1)
        self.assertIn("DLL 不存在", msg)

    def test_subtest_multiple_cases(self) -> None:
        # subTest 允许批量断言：即使某一项失败，其余项仍会继续运行并汇总报告
        cases = [
            ("100U", "42", 42),
            ("200U", "41", 41),
            ("MINI", "43", 43),
        ]
        for label, raw_arg, expected_int in cases:
            with self.subTest(model=label):
                args = build_parser().parse_args(["open", "--device-type", raw_arg])
                self.assertEqual(args.device_type, expected_int)


if __name__ == "__main__":
    print("=== 1. 直接调用 run_cli 观察解析结果 ===")
    print("  ok  ->", run_cli(["open", "--mode", "mock", "--device-type", "42"]))
    print("  err ->", run_cli(["open", "--mode", "zlg", "--dll", "missing.dll"]))

    print("\n=== 2. 运行本文件内嵌 unittest 测试套件 ===", flush=True)
    suite = unittest.defaultTestLoader.loadTestsFromTestCase(TestLesson04Cli)
    result = unittest.TextTestRunner(stream=__import__("sys").stdout, verbosity=2).run(suite)
    raise SystemExit(0 if result.wasSuccessful() else 1)
