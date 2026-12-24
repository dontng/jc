"""无硬件模拟后端：用于离线演练正常流程与典型故障路径。"""

from __future__ import annotations

from jc.core.driver.zlgcan import (
    INVALID_DEVICE_HANDLE,
    STATUS_ERR,
    STATUS_OK,
    ZCAN_USBCANFD_100U,
    ZcanDeviceInfo,
)


class MockZlgBackend:
    """模拟 ZLG 设备后端（仅使用公开虚拟数据，非真机验证）。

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
