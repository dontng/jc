"""第二讲配套可执行代码：实例状态（self）、接口契约（Protocol）与资源释放（try / finally）。

对应工程源码：
- src/jc/core/driver/base.py
- src/jc/core/driver/mock.py

运行方式：
    python python-learning/lessons/02_class_protocol_finally.py
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class RunReport:
    ok: bool
    stage: str
    handle_closed: bool
    detail: str


class DeviceBackend(Protocol):
    """接口契约：只约定打开、读信息、关闭三个动作。"""

    def open_device(self, index: int) -> int: ...

    def read_model(self, handle: int) -> str | None: ...

    def close_device(self, handle: int) -> bool: ...


class MockBackend:
    """实现一：带内部状态的模拟后端（未显式继承 DeviceBackend，但满足其契约）。"""

    VALID_MODES = ("ok", "open_fail", "read_fail", "read_crash")

    def __init__(self, mode: str = "ok") -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(f"非法模式: {mode!r}，可选: {self.VALID_MODES}")
        self.mode = mode
        self._active_handle: int | None = None
        self._next_handle = 0x1001
        self.closed_handles: list[int] = []

    def open_device(self, index: int) -> int:
        # 模拟“同一设备只能打开一次”与“仅存在索引 0”
        if self.mode == "open_fail" or self._active_handle is not None or index != 0:
            return 0
        handle = self._next_handle
        self._next_handle += 1
        self._active_handle = handle
        return handle

    def read_model(self, handle: int) -> str | None:
        if handle != self._active_handle:
            return None
        if self.mode == "read_crash":
            raise RuntimeError("模拟读取阶段突发异常")
        if self.mode == "read_fail":
            return None
        return "USBCANFD-100U (MOCK)"

    def close_device(self, handle: int) -> bool:
        if handle != self._active_handle:
            return False
        self._active_handle = None
        self.closed_handles.append(handle)
        return True


def run_lifecycle(backend: DeviceBackend, index: int = 0) -> RunReport:
    """通用主流程：只依赖 DeviceBackend 契约，保证打开后必执行关闭。"""
    handle = backend.open_device(index)
    if handle == 0:
        return RunReport(False, "open", False, f"打开失败 (index={index})")

    model: str | None = None
    closed = False
    try:
        model = backend.read_model(handle)
    finally:
        # 无论 read_model 返回 None 还是抛出异常，此处都会执行
        closed = backend.close_device(handle)

    if model is None:
        return RunReport(False, "read", closed, "读取型号失败，但已执行关闭")
    if not closed:
        return RunReport(False, "close", False, f"型号={model}，但关闭失败")
    return RunReport(True, "done", True, f"型号={model}")


def main() -> int:
    # 1. 正常打开 -> 读取 -> 关闭，并验证可二次重开
    ok_dev = MockBackend(mode="ok")
    print("1a:", run_lifecycle(ok_dev, index=0))
    print("1b:", run_lifecycle(ok_dev, index=0))
    print("   历史关闭句柄:", [hex(h) for h in ok_dev.closed_handles])

    # 2. 打开失败：未获句柄，不应产生关闭记录
    fail_open = MockBackend(mode="open_fail")
    print("2 :", run_lifecycle(fail_open, index=0))

    # 3. 读取失败：主流程返回失败，但 finally 仍完成关闭
    fail_read = MockBackend(mode="read_fail")
    print("3 :", run_lifecycle(fail_read, index=0))
    print("   读取失败后的关闭记录:", [hex(h) for h in fail_read.closed_handles])

    # 4. 读取直接抛异常：先在 finally 中关闭句柄，再由外层 try/except 捕获
    crash_read = MockBackend(mode="read_crash")
    try:
        run_lifecycle(crash_read, index=0)
    except RuntimeError as exc:
        print(f"4 : 外层捕获异常={exc}；关闭记录={[hex(h) for h in crash_read.closed_handles]}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
