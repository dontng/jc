# 第三讲：类、对象构造与 `@dataclass`（Java POJO / `record` 对照）

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)
- **配套可执行代码**：[03_classes_and_dataclasses.py](03_classes_and_dataclasses.py)

```bash
python python-learning/lessons/03_classes_and_dataclasses.py
```

---

## 1. 类与对象：Java ↔ Python 关键差异

| 概念 | Java | Python |
|---|---|---|
| 构造对象 | `new MockZlgBackend("ok")` | `MockZlgBackend("ok")`（**没有 `new` 关键字**） |
| 构造器 | 与类同名的方法 | 固定命名 `__init__(self, ...)` |
| 当前实例引用 | 隐式 `this` | 显式首参数 `self`（调用时解释器自动传入） |
| 私有字段 | `private int activeHandle;`（编译期强制） | 单下划线约定 `_active_handle`（提示“内部实现，勿从外部直接改”） |
| 值相等与打印 | 手写 `equals()` / `hashCode()` / `toString()` 或用 `record` | 魔术方法 `__eq__` / `__repr__` 或 `@dataclass(frozen=True)` |
| 类属性 vs 实例属性 | `static` 字段 vs 实例字段 | `class` 体内直接赋值 vs `__init__` 内 `self.xxx = ...` |

---

## 2. 朴素手写类 ↔ `@dataclass(frozen=True)` 等价对照

在工程中，“硬件读出的设备摘要”和“一次运行的结果”本质上只是**只读数据载体**。对比两种写法：

- **朴素手写类**：需要手工编写 `__init__`、`__repr__`、`__eq__` 三个方法；每次新增一个字段（如 `fw_version`），必须同步改动 **4 处**，漏改任意一处就会导致打印缺失或比较错误。
- **`@dataclass(frozen=True)`**：直接声明字段与类型，解释器自动生成上述方法，并阻止字段在构造后被修改（尝试赋值会抛出 `FrozenInstanceError`）。

> 适用边界（与「知全而用简」一致）：**纯数据载体**用 `@dataclass(frozen=True)` 消除样板；**有内部可变状态与业务生命周期的驱动类**（如 `MockZlgBackend`、`ZlgDllBackend`）使用普通 `class`。

---

## 3. 属性保护：`@property` 替代 Java 的 `getXxx()`

Java 习惯为每个字段配 `getName()` / `setName()`；Python **默认直接访问属性**（如 `dev.scenario`）。只有当读取需要计算、或需要做只读保护/校验时，才使用 `@property`——调用方依然写 `dev.is_open`，无需改为 `dev.is_open()`。

---

## 三关自检

1. **讲清**：说明为什么 [base.py](../../src/jc/core/driver/base.py) 中的 `DeviceSummary` 适合 `@dataclass(frozen=True)`，而 `MockZlgBackend` 适合普通 `class`。
2. **改参**：在 [03_classes_and_dataclasses.py](03_classes_and_dataclasses.py) 中，为 `DeviceSummaryDC` 新增一个带默认值的字段 `notes: str = ""`，确认无需修改任何手写构造器或比较方法。
3. **排错**：将脚本中 `demonstrate_frozen` 的异常捕获去掉并直接修改 `dc.can_channels = 2`，观察 `FrozenInstanceError` 的触发位置。
