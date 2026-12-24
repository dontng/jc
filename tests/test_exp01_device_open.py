"""实验 01-B 的无硬件单元测试（验证范围：仅模拟/Mock，非真机）。"""

from __future__ import annotations

import ctypes
from pathlib import Path
import sys
import unittest

# 允许直接通过 `python -m unittest discover -s tests` 运行，无需额外安装
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "python"))

import exp01_device_open as exp01  # noqa: E402


class TestExp01DeviceOpen(unittest.TestCase):
    def test_struct_layout_matches_x64_sdk_header(self) -> None:
        info = exp01.ZcanDeviceInfo
        self.assertEqual(ctypes.sizeof(info), 80)
        self.assertEqual(ctypes.alignment(info), 2)
        expected_offsets = {
            "hw_Version": 0,
            "fw_Version": 2,
            "dr_Version": 4,
            "in_Version": 6,
            "irq_Num": 8,
            "can_Num": 10,
            "str_Serial_Num": 11,
            "str_hw_Type": 31,
            "reserved": 72,
        }
        for field, offset in expected_offsets.items():
            with self.subTest(field=field):
                self.assertEqual(getattr(info, field).offset, offset)

    def test_version_and_serial_helpers(self) -> None:
        self.assertEqual(exp01.format_bcd_version(0x0100), "V1.00")
        self.assertEqual(exp01.format_bcd_version(0x0121), "V1.21")
        self.assertEqual(exp01.mask_serial("MOCKSN00012345"), "MO***45")
        self.assertEqual(exp01.mask_serial("1234"), "****")
        self.assertEqual(exp01.mask_serial(""), "<empty>")

    def test_mock_ok_and_reopen(self) -> None:
        backend = exp01.MockZlgBackend(scenario="ok")

        first = exp01.run_device_open(backend, device_type=exp01.ZCAN_USBCANFD_100U, device_index=0)
        self.assertTrue(first.ok)
        self.assertEqual(first.stage, "done")
        self.assertTrue(first.handle_opened)
        self.assertTrue(first.handle_closed)
        self.assertIsNotNone(first.summary)
        assert first.summary is not None
        self.assertEqual(first.summary.can_channels, 1)
        self.assertEqual(first.summary.hw_type, "USBCANFD-100U (MOCK)")
        self.assertEqual(first.summary.serial_masked, "MO***45")
        self.assertNotIn("000123", first.summary.serial_masked)

        # 验证关闭后可再次打开，且每次打开获得独立句柄
        second = exp01.run_device_open(backend, device_type=exp01.ZCAN_USBCANFD_100U, device_index=0)
        self.assertTrue(second.ok)
        self.assertEqual(len(backend.closed_handles), 2)
        self.assertNotEqual(backend.closed_handles[0], backend.closed_handles[1])

    def test_mock_open_fail(self) -> None:
        backend = exp01.MockZlgBackend(scenario="open_fail")
        result = exp01.run_device_open(backend)
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "open")
        self.assertFalse(result.handle_opened)
        self.assertFalse(result.handle_closed)
        self.assertEqual(backend.closed_handles, [])

    def test_wrong_device_index_fails_at_open(self) -> None:
        backend = exp01.MockZlgBackend(scenario="ok")
        result = exp01.run_device_open(backend, device_index=1)
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "open")
        self.assertEqual(backend.closed_handles, [])

    def test_info_fail_still_closes_handle(self) -> None:
        backend = exp01.MockZlgBackend(scenario="info_fail")
        result = exp01.run_device_open(backend)
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "get_info")
        self.assertTrue(result.handle_opened)
        self.assertTrue(result.handle_closed)
        self.assertEqual(len(backend.closed_handles), 1)

    def test_close_fail_is_reported(self) -> None:
        backend = exp01.MockZlgBackend(scenario="close_fail")
        result = exp01.run_device_open(backend)
        self.assertFalse(result.ok)
        self.assertEqual(result.stage, "close")
        self.assertTrue(result.handle_opened)
        self.assertFalse(result.handle_closed)
        self.assertIsNotNone(result.summary)

    def test_cli_exit_codes(self) -> None:
        self.assertEqual(exp01.main(["--mode", "mock", "--scenario", "ok"]), 0)
        self.assertEqual(exp01.main(["--mode", "mock", "--scenario", "open_fail"]), 1)
        self.assertEqual(exp01.main(["--mode", "mock", "--scenario", "info_fail"]), 1)
        self.assertEqual(exp01.main(["--mode", "mock", "--scenario", "load_fail"]), 1)


if __name__ == "__main__":
    unittest.main()
