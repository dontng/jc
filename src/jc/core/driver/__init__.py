"""CAN/CAN FD 硬件驱动适配层（先落最小打开、读信息、关闭闭环）。"""

from jc.core.driver.base import (
    CanDeviceBackend,
    DeviceSummary,
    OpenResult,
    decode_c_string,
    format_bcd_version,
    mask_serial,
    open_inspect_close,
    summarize_device_info,
)
from jc.core.driver.mock import MockZlgBackend
from jc.core.driver.zlgcan import (
    INVALID_DEVICE_HANDLE,
    STATUS_ERR,
    STATUS_OK,
    ZCAN_USBCANFD_100U,
    ZCAN_USBCANFD_200U,
    ZCAN_USBCANFD_MINI,
    ZcanDeviceInfo,
    ZlgDllBackend,
)

__all__ = [
    "CanDeviceBackend",
    "DeviceSummary",
    "INVALID_DEVICE_HANDLE",
    "MockZlgBackend",
    "OpenResult",
    "STATUS_ERR",
    "STATUS_OK",
    "ZCAN_USBCANFD_100U",
    "ZCAN_USBCANFD_200U",
    "ZCAN_USBCANFD_MINI",
    "ZcanDeviceInfo",
    "ZlgDllBackend",
    "decode_c_string",
    "format_bcd_version",
    "mask_serial",
    "open_inspect_close",
    "summarize_device_info",
]
