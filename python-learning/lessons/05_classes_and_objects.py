"""第 05 章配套程序：类、__init__、self 状态隔离与 @dataclass(frozen=True)。

运行方式：
    python python-learning/lessons/05_classes_and_objects.py
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass


# 1. 有状态的普通类：把“数据（句柄与关闭记录）”和“动作（打开/关闭）”打包在一起
class SimpleDevice:
    def __init__(self, name: str) -> None:
        self.name = name
        self._handle = 0
        self.closed_handles: list[int] = []
        self._next_handle = 0x1001

    def open(self) -> int:
        # 同一台设备不能重复打开
        if self._handle != 0:
            return 0
        self._handle = self._next_handle
        self._next_handle += 1
        return self._handle

    def close(self) -> bool:
        if self._handle == 0:
            return False
        self.closed_handles.append(self._handle)
        self._handle = 0
        return True

    def status_text(self) -> str:
        state = f"已打开(0x{self._handle:X})" if self._handle != 0 else "已关闭"
        return f"{self.name}: {state}"


# 2. 只读数据载体：@dataclass(frozen=True) 自动生成构造、打印与相等比较
@dataclass(frozen=True)
class DeviceSummary:
    hw_type: str
    channels: int
    hw_version: str


print("=== 1. 两个对象各自维护独立状态 ===")
dev_a = SimpleDevice("100U-A")
dev_b = SimpleDevice("100U-B")

h1 = dev_a.open()
print("打开 dev_a -> handle =", hex(h1))
print("重复打开 dev_a ->", dev_a.open(), "(返回 0 表示已被占用)")
print(" ", dev_a.status_text())
print(" ", dev_b.status_text(), "(dev_b 不受 dev_a 影响)")

dev_a.close()
h2 = dev_a.open()
dev_a.close()
print("关闭后重开 dev_a -> 新 handle =", hex(h2))
print("dev_a 历史关闭句柄:", [hex(h) for h in dev_a.closed_handles])

print("\n=== 2. @dataclass(frozen=True) 只读数据记录 ===")
s1 = DeviceSummary(hw_type="USBCANFD-100U", channels=1, hw_version="V1.00")
s2 = DeviceSummary(hw_type="USBCANFD-100U", channels=1, hw_version="V1.00")
print("直接打印:", s1)
print("内容相等 s1 == s2:", s1 == s2)

try:
    s1.channels = 2  # type: ignore[misc]
except FrozenInstanceError as exc:
    print(f"只读保护生效: {type(exc).__name__}: {exc}")
