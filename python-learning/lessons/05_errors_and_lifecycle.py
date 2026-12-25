"""第五讲配套可执行代码：try/except/else/finally 与 with 上下文管理器。

对应工程源码：
- src/jc/core/driver/base.py（open_inspect_close）
- src/jc/cli.py（_run_open_command）

运行方式：
    python python-learning/lessons/05_errors_and_lifecycle.py
"""

from __future__ import annotations

from contextlib import contextmanager
from typing import Iterator


class FakeDevice:
    def __init__(self) -> None:
        self.closed_handles: list[int] = []
        self._next = 0x1001

    def open(self) -> int:
        handle = self._next
        self._next += 1
        return handle

    def read(self, handle: int, *, fail: bool = False, crash: bool = False) -> str | None:
        if crash:
            raise RuntimeError(f"读取句柄 0x{handle:X} 时突发异常")
        if fail:
            return None
        return "USBCANFD-100U (DEMO)"

    def close(self, handle: int) -> None:
        self.closed_handles.append(handle)


# 方式 A：直白的 try / finally（与 src/jc/core/driver/base.py 当前写法一致）
def demo_try_finally(dev: FakeDevice, *, fail: bool = False, crash: bool = False) -> str:
    handle = dev.open()
    try:
        data = dev.read(handle, fail=fail, crash=crash)
        if data is None:
            return "read_failed_but_closed"  # 提前 return 依然会触发 finally
        return f"ok:{data}"
    finally:
        dev.close(handle)


# 方式 B：类实现 __enter__ / __exit__，支持 `with`（对标 Java try-with-resources）
class DeviceSession:
    def __init__(self, dev: FakeDevice) -> None:
        self._dev = dev
        self.handle = 0

    def __enter__(self) -> int:
        self.handle = self._dev.open()
        return self.handle

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> bool:
        if self.handle != 0:
            self._dev.close(self.handle)
        # 返回 False 表示不吞掉异常，让异常继续向外传播
        return False


# 方式 C：使用 contextlib.contextmanager 压制样板代码
@contextmanager
def open_session(dev: FakeDevice) -> Iterator[int]:
    handle = dev.open()
    try:
        yield handle
    finally:
        dev.close(handle)


def main() -> int:
    print("=== 1. try / finally：提前 return 仍会关闭句柄 ===")
    d1 = FakeDevice()
    print("  result ->", demo_try_finally(d1, fail=True))
    print("  closed ->", [hex(h) for h in d1.closed_handles])

    print("\n=== 2. try / except / else / finally 完整分支 ===")
    for label, raw in (("正常", "42"), ("非法", "abc")):
        try:
            num = int(raw)
        except ValueError as exc:
            print(f"  [{label}] except: {exc}")
        else:
            print(f"  [{label}] else: 转换成功 num={num}")
        finally:
            print(f"  [{label}] finally: 收尾逻辑始终执行")

    print("\n=== 3. with 语句（__enter__/__exit__ 与异常传播）===")
    d3 = FakeDevice()
    try:
        with DeviceSession(d3) as handle:
            d3.read(handle, crash=True)
    except RuntimeError as exc:
        print(f"  捕获异常 -> {exc}")
        print(f"  closed   -> {[hex(h) for h in d3.closed_handles]}")

    print("\n=== 4. @contextmanager 精简写法 ===")
    d4 = FakeDevice()
    with open_session(d4) as handle:
        print("  read     ->", d4.read(handle))
    print("  closed   ->", [hex(h) for h in d4.closed_handles])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
