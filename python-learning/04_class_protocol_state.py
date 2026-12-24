"""第 04 阶：类 class、self 状态、tuple/list 容器，以及 Protocol 接口约定。

学完本文件，你可以直接看懂 python/exp01_device_open.py 的：
- 第 79–87 行：CanDeviceBackend(Protocol) —— 只约定接口，不绑死硬件
- 第 124–180 行：MockZlgBackend —— 用内存状态模拟句柄打开与关闭

运行方式：
    python python-learning/04_class_protocol_state.py
"""

from __future__ import annotations

from typing import Protocol


# 1. Protocol 是什么？
#    它只写“你必须提供哪几个方法、参数和返回值长什么样”，不写具体实现（... 是占位符）。
#    好处：主流程函数只认 CanDeviceBackend 这个接口——
#    今天传 Mock 后端能跑，明天传真机 ZlgDllBackend 也能跑，主流程一行不用改。
class SimpleBackend(Protocol):
    def open_device(self, device_index: int) -> int: ...

    def close_device(self, handle: int) -> int: ...


# 2. 普通 class：既有数据（self._active_handle 等状态），也有操作数据的函数（方法）。
#    self 就是“当前这个对象自己”（类似 C++ 里的 this 指针）。
class ToyMockBackend:
    # 元组 tuple（圆括号）：定义好后不可修改，常用来放合法选项表
    VALID_MODES = ("ok", "busy")

    def __init__(self, mode: str = "ok") -> None:
        if mode not in self.VALID_MODES:
            raise ValueError(f"不支持的模式: {mode}")
        self.mode = mode
        self._active_handle: int | None = None
        self._next_handle = 0x1001
        # 列表 list（方括号）：可以随时 .append() 追加记录
        self.closed_handles: list[int] = []

    def open_device(self, device_index: int) -> int:
        # 模拟“同一设备只能打开一次”
        if self.mode == "busy" or self._active_handle is not None or device_index != 0:
            return 0
        handle = self._next_handle
        self._next_handle += 1
        self._active_handle = handle
        return handle

    def close_device(self, handle: int) -> int:
        if handle != self._active_handle:
            return 0
        self._active_handle = None
        self.closed_handles.append(handle)
        return 1


# 3. 接收 SimpleBackend 的通用函数：只关心接口，不关心背后是 Mock 还是真机
def open_and_close_once(backend: SimpleBackend, index: int = 0) -> None:
    handle = backend.open_device(index)
    if handle == 0:
        print(f"index={index} -> 打开失败 (handle=0)")
        return
    status = backend.close_device(handle)
    print(f"index={index} -> 打开成功 handle=0x{handle:X}，关闭返回={status}")


mock = ToyMockBackend(mode="ok")
open_and_close_once(mock, index=0)  # 第一次打开：0x1001
open_and_close_once(mock, index=0)  # 关闭后再次打开：0x1002
open_and_close_once(mock, index=1)  # 错误索引：失败
print("历史上关闭过的句柄:", [hex(h) for h in mock.closed_handles])

# 4. 动手改一处（验证理解）：
#    (1) 把 ToyMockBackend(mode="ok") 改成 mode="busy"，看前两次调用变成什么。
#    (2) 故意把 mode 改成 "wrong"，看 __init__ 里的 raise ValueError 如何拦住非法参数。
#    (3) 连续调用两次 mock.open_device(0) 而不调用 close_device，验证第二次是不是返回 0。
