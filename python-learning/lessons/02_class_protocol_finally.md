# 第二讲：实例状态（`self`）、接口契约（`Protocol`）与资源释放（`try / finally`）

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)
- **配套可执行代码**：[02_class_protocol_finally.py](02_class_protocol_finally.py)

```bash
python python-learning/lessons/02_class_protocol_finally.py
```

---

## 1. 类、构造方法与显式 `self`

在面向对象的设备封装中，驱动对象需要持续维护内部状态（例如当前是否已打开、已分配的句柄值、历史关闭记录）。

与 Java 的对应关系：

- **构造方法**：Java 使用与类同名的构造器；Python 统一使用 `__init__(self, ...)`。
- **当前实例引用**：Java 在实例方法内部隐式提供 `this`；Python 要求将其作为**第一个形参显式写出**，惯例命名为 `self`。调用 `backend.open_device(0)` 时，解释器自动将 `backend` 传入 `self`。
- **类属性 vs 实例属性**：直接写在 `class` 体内的 `VALID_MODES = (...)` 属于所有实例共享的只读常量（使用不可变元组 `tuple`）；写在 `__init__` 中通过 `self.xxx = ...` 赋值的属于单个实例独有的状态（如 `self.closed_handles: list[int] = []`）。

---

## 2. 接口契约（`Protocol`）与依赖解耦

上位机开发的核心工程约束之一是：**主流程不应绑定具体的硬件实现**。否则没有真机时无法测试，换型号时还要重写主流程。

Java 通常通过 `interface` + `implements` 实现这种解耦；Python 的 `typing.Protocol` 采用**结构化子类型（Structural Subtyping）**：

- `Protocol` 只声明“必须具备哪些方法签名”（方法体用省略号 `...` 占位）；
- 任何类只要实现了同名、同签名的方法，**无需显式继承该 `Protocol`**，即可满足契约。

因此，`src/jc/core/driver/base.py` 中的 `open_inspect_close(backend: CanDeviceBackend, ...)` 既可接收 `MockZlgBackend`，也可在 Windows 上无缝接收 `ZlgDllBackend`，流程代码本身保持不变。

---

## 3. 资源生命周期与 `try / finally`

设备句柄属于外部稀缺资源（致远手册明确规定：同一台 CAN 盒只能被打开一次）。如果打开成功后，在后续读取信息的步骤中出现返回失败、提前 `return` 或抛出异常，而程序跳过了 `close_device`，句柄就会泄漏，导致下一次打开持续失败。

`try / finally` 提供了语言级的确定性清理语义：

- 只要控制流进入 `try` 块，**无论 `try` 块是正常结束、中途 `return`，还是抛出未捕获异常，`finally` 块都会在离开前必定执行**；
- 与之配套，`try / except` 用于捕获并处理可预期的异常（如 DLL 路径不存在），将底层异常转化为清晰的错误阶段与非零退出码。

---

## 动手验证

1. **验证 `finally` 的必要性**：在 [02_class_protocol_finally.py](02_class_protocol_finally.py) 的 `run_lifecycle` 中临时移除 `try / finally`，将 `closed = backend.close_device(handle)` 移至 `model = backend.read_model(handle)` 之后，重新运行观察第 4 组输出——`crash_read.closed_handles` 将变为空列表 `[]`（句柄泄漏）。
2. **验证 `Protocol` 解耦**：仿照 `MockBackend` 新增一个极简类 `AlwaysBusyBackend`（三个方法分别返回 `0`、`None`、`False`），不继承任何父类，直接传入 `run_lifecycle(AlwaysBusyBackend())`，确认主流程无需任何修改即可运行。
