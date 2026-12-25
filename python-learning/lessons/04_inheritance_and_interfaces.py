"""第四讲配套可执行代码：继承、super()、ABC 抽象基类与 Protocol 接口。

对应工程源码：
- src/jc/core/driver/base.py（CanDeviceBackend Protocol）
- src/jc/core/driver/mock.py
- src/jc/core/driver/zlgcan.py

运行方式：
    python python-learning/lessons/04_inheritance_and_interfaces.py
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from typing import Protocol


# 1. 单继承 + super()（对应 Java `extends`）
class BaseAdapter:
    def __init__(self, model: str) -> None:
        self.model = model

    def label(self) -> str:
        return f"adapter:{self.model}"


class DualChannelAdapter(BaseAdapter):
    def __init__(self, model: str, channels: int) -> None:
        # Python 不会自动调父类 __init__，必须显式 super()
        super().__init__(model)
        self.channels = channels

    def label(self) -> str:
        return f"{super().label()} ({self.channels}ch)"


# 2. 抽象基类 ABC（对应 Java `abstract class` / 强制显式 `implements`）
class StrictDriver(ABC):
    @abstractmethod
    def open_device(self) -> int: ...

    @abstractmethod
    def close_device(self, handle: int) -> bool: ...


class IncompleteDriver(StrictDriver):
    # 故意漏实现 close_device：实例化时立即报错
    def open_device(self) -> int:
        return 1


class ConcreteStrictDriver(StrictDriver):
    def open_device(self) -> int:
        return 0x2001

    def close_device(self, handle: int) -> bool:
        return handle == 0x2001


# 3. Protocol 结构化子类型（jc 采用的解耦方式：无需显式继承）
class DriverProtocol(Protocol):
    def open_device(self) -> int: ...

    def close_device(self, handle: int) -> bool: ...


class AlwaysBusy:
    """未继承任何父类，但方法签名满足 DriverProtocol。"""

    def open_device(self) -> int:
        return 0

    def close_device(self, handle: int) -> bool:
        return False


def run_once(driver: DriverProtocol) -> str:
    handle = driver.open_device()
    if handle == 0:
        return "open_fail"
    closed = driver.close_device(handle)
    return f"ok (handle=0x{handle:X}, closed={closed})"


def main() -> int:
    print("=== 1. 单继承与 super() ===")
    dual = DualChannelAdapter("USBCANFD-200U", channels=2)
    print("  label() ->", dual.label())
    print("  MRO     ->", [cls.__name__ for cls in DualChannelAdapter.__mro__])

    print("\n=== 2. ABC 名义子类型：漏实现方法在实例化时立即被拦截 ===")
    try:
        IncompleteDriver()  # type: ignore[abstract]
    except TypeError as exc:
        print(f"  IncompleteDriver 被拦截: {exc}")
    strict = ConcreteStrictDriver()
    print("  ConcreteStrictDriver 传入 Protocol 函数 ->", run_once(strict))

    print("\n=== 3. Protocol 结构化子类型：无需继承即可传入同一主流程 ===")
    print("  AlwaysBusy 传入 Protocol 函数           ->", run_once(AlwaysBusy()))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
