"""致远电子（ZLG）ZLGCAN Windows 动态库接口封装。

仅基于公开《ZLGCAN 接口函数使用手册 V1.21》（p.5, p.37–38, p.132）与官方 x64 头文件，
不含任何私有业务协议。当前切片仅实现 OpenDevice -> GetDeviceInf -> CloseDevice。
"""

from __future__ import annotations

import ctypes
import os
from pathlib import Path
import sys


# 手册 V1.21 附录 1（p.132）设备类型号；实际调用仍以本机 zlgcan.h 为准
ZCAN_USBCANFD_200U = 41
ZCAN_USBCANFD_100U = 42
ZCAN_USBCANFD_MINI = 43

STATUS_ERR = 0
STATUS_OK = 1
INVALID_DEVICE_HANDLE = 0


class ZcanDeviceInfo(ctypes.Structure):
    """对应官方 x64 zlgcan.h 的 ZCAN_DEVICE_INFO（2 字节自然对齐，共 80 字节）。

    str_hw_Type 占偏移 31–70，偏移 71 为对齐填充，reserved 从偏移 72 开始。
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


class ZlgDllBackend:
    """Windows 真机后端：通过 ctypes 加载官方 zlgcan.dll。"""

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
