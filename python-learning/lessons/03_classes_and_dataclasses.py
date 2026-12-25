"""第三讲配套可执行代码：朴素手写类 vs @dataclass(frozen=True) 与 @property。

对应工程源码：
- src/jc/core/driver/base.py（DeviceSummary / OpenResult）
- src/jc/core/driver/mock.py（MockZlgBackend）

运行方式：
    python python-learning/lessons/03_classes_and_dataclasses.py
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass


# 1. 朴素手写类：新增一个字段必须同时改 4 处，样板多且易漏
class DeviceSummaryManual:
    def __init__(self, hw_type: str, can_channels: int, hw_version: str) -> None:
        self.hw_type = hw_type
        self.can_channels = can_channels
        self.hw_version = hw_version

    def __repr__(self) -> str:
        return (
            f"DeviceSummaryManual(hw_type={self.hw_type!r}, "
            f"can_channels={self.can_channels!r}, hw_version={self.hw_version!r})"
        )

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DeviceSummaryManual):
            return NotImplemented
        return (
            self.hw_type == other.hw_type
            and self.can_channels == other.can_channels
            and self.hw_version == other.hw_version
        )


# 2. @dataclass(frozen=True)：等价表达上述全部逻辑，并强制不可变
@dataclass(frozen=True)
class DeviceSummaryDC:
    hw_type: str
    can_channels: int
    hw_version: str


# 3. 带内部可变状态的对象：用普通 class + @property 暴露只读状态视图
class SimpleSession:
    def __init__(self, name: str) -> None:
        self.name = name
        self._handle: int | None = None

    @property
    def is_open(self) -> bool:
        """调用方写 session.is_open，无需 Java 式 getIsOpen() 样板。"""
        return self._handle is not None

    def open(self, handle: int) -> None:
        self._handle = handle

    def close(self) -> None:
        self._handle = None


def main() -> int:
    print("=== 1. 朴素手写类 vs @dataclass ===")
    m1 = DeviceSummaryManual("USBCANFD-100U", 1, "V1.00")
    m2 = DeviceSummaryManual("USBCANFD-100U", 1, "V1.00")
    print("  manual repr :", m1)
    print("  manual ==   :", m1 == m2)

    d1 = DeviceSummaryDC("USBCANFD-100U", 1, "V1.00")
    d2 = DeviceSummaryDC("USBCANFD-100U", 1, "V1.00")
    print("  dc repr     :", d1)
    print("  dc ==       :", d1 == d2)

    print("\n=== 2. frozen=True 不可变保护 ===")
    try:
        d1.can_channels = 2  # type: ignore[misc]
    except FrozenInstanceError as exc:
        print(f"  修改被拦截: {type(exc).__name__}: {exc}")

    print("\n=== 3. @property 只读计算属性 ===")
    session = SimpleSession("100U")
    print(f"  打开前 is_open={session.is_open}")
    session.open(0x1001)
    print(f"  打开后 is_open={session.is_open}")
    session.close()
    print(f"  关闭后 is_open={session.is_open}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
