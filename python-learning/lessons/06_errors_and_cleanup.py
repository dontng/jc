"""第 06 章配套程序：try/except、raise、try/finally 资源释放与 with 语句。

运行方式：
    python python-learning/lessons/06_errors_and_cleanup.py
"""

from __future__ import annotations


class FakeDevice:
    def __init__(self) -> None:
        self._next = 0x1001
        self.closed_handles: list[int] = []

    def open(self) -> int:
        handle = self._next
        self._next += 1
        return handle

    def read(self, handle: int, *, fail: bool = False, crash: bool = False) -> str | None:
        if crash:
            raise RuntimeError(f"读取句柄 0x{handle:X} 时发生意外崩溃")
        if fail:
            return None
        return "USBCANFD-100U"

    def close(self, handle: int) -> None:
        self.closed_handles.append(handle)


def parse_device_index(raw: str) -> int:
    """演示主动校验与 raise 异常。"""
    index = int(raw)  # 非数字时自动抛出 ValueError
    if index < 0:
        raise ValueError(f"设备索引不能为负数: {index}")
    return index


def run_open_read_close(dev: FakeDevice, *, fail: bool = False, crash: bool = False) -> str:
    """演示 try / finally：无论正常、提前 return 还是抛异常，都必定关闭句柄。"""
    handle = dev.open()
    try:
        data = dev.read(handle, fail=fail, crash=crash)
        if data is None:
            return "读取失败（但已关闭）"
        return f"成功: {data}"
    finally:
        dev.close(handle)


class ManagedSession:
    """支持 with 语句的资源包装类。"""

    def __init__(self, dev: FakeDevice) -> None:
        self._dev = dev
        self._handle = 0

    def __enter__(self) -> int:
        self._handle = self._dev.open()
        return self._handle

    def __exit__(self, exc_type: object, exc_val: object, exc_tb: object) -> bool:
        if self._handle != 0:
            self._dev.close(self._handle)
        return False  # 不吞掉异常


print("=== 1. try / except 捕获预期错误 ===")
for raw in ("0", "-1", "abc"):
    try:
        idx = parse_device_index(raw)
        print(f"  raw={raw!r} -> 合法索引 {idx}")
    except ValueError as exc:
        print(f"  raw={raw!r} -> 捕获 ValueError: {exc}")

print("\n=== 2. try / finally：读取失败提前 return，句柄仍关闭 ===")
d1 = FakeDevice()
print("  结果:", run_open_read_close(d1, fail=True))
print("  已关闭句柄:", [hex(h) for h in d1.closed_handles])

print("\n=== 3. try / finally：中途抛异常，先关闭再向外抛 ===")
d2 = FakeDevice()
try:
    run_open_read_close(d2, crash=True)
except RuntimeError as exc:
    print(f"  外层捕获: {exc}")
    print(f"  已关闭句柄: {[hex(h) for h in d2.closed_handles]}")

print("\n=== 4. with 自动管理生命周期 ===")
d3 = FakeDevice()
with ManagedSession(d3) as handle:
    print("  with 块内读取:", d3.read(handle))
print("  离开 with 后已关闭句柄:", [hex(h) for h in d3.closed_handles])
