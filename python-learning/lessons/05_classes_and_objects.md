# 第 05 章：类与对象——把数据与动作打包

- **本章目标**：理解为什么需要类，能亲手写出包含 `__init__`、属性和方法的类，并看懂 `@dataclass(frozen=True)`。
- **配套可执行代码**：[05_classes_and_objects.py](05_classes_and_objects.py)

```bash
python python-learning/lessons/05_classes_and_objects.py
```

---

## 1. 为什么需要类（`class`）？

只用零散变量时，如果你要管理两台设备，就得写 `handle_1`、`opened_1`、`handle_2`、`opened_2`，很快就会乱成一团。

**类**把“一份状态数据”和“操作这份数据的函数（称为**方法**）”打包成一个整体模板；根据模板造出来的具体实体叫**对象（实例）**。

```python
class CounterDevice:
    def __init__(self, name):
        # self 代表“当前正在操作的这个对象自己”
        self.name = name
        self.handle = 0

    def open(self):
        if self.handle != 0:
            return False
        self.handle = 0x1001
        return True

    def close(self):
        self.handle = 0
```

使用方式非常直接（**不需要 `new` 关键字**，直接像函数一样调用类名）：

```python
dev_a = CounterDevice("100U-A")
dev_b = CounterDevice("100U-B")

dev_a.open()
print(dev_a.handle)   # 4097 (0x1001)
print(dev_b.handle)   # 0（两个对象各自保存自己的状态，互不干扰）
```

---

## 2. 拆解三个核心要素

1. **`__init__(self, ...)`**：构造方法。每次执行 `CounterDevice("100U-A")` 创建对象时，Python 自动调用它来给对象初始化属性。
2. **`self`**：每个实例方法的第一个参数都写 `self`。当你写 `dev_a.open()` 时，Python 自动把 `dev_a` 传给 `self`，这样方法才知道要改 `dev_a.handle` 而不是 `dev_b.handle`。
3. **单下划线命名约定（如 `self._active_handle`）**：提醒使用者“这是类内部维护的状态，请通过 `open()` / `close()` 方法操作，不要从外部直接改它”。

---

## 3. 惯用写法（Idiom）：用 `@dataclass(frozen=True)` 表达只读数据载体

有些类并不是“有开关状态的设备”，而仅仅是**用来打包一组只读字段的记录**（例如 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 中的 `DeviceSummary` 和 `OpenResult`）。

先看朴素手写版本：

```python
# 朴素写法：要手写 __init__ 和 __repr__，每加一个字段都要改多处
class DeviceSummaryManual:
    def __init__(self, hw_type, channels):
        self.hw_type = hw_type
        self.channels = channels
```

再用标准库 `@dataclass(frozen=True)`：

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class DeviceSummary:
    hw_type: str
    channels: int
```

`@dataclass` 自动帮你生成构造方法、相等性比较（`==`）和清晰的 `print()` 输出；`frozen=True` 则让字段在创建后变为只读（试图修改会立刻报错，防止下游代码意外改脏数据）。

---

## 问与答（Q&A）

**问：是不是所有代码都要写进 `class` 里？**  
答：不需要。像第 04 章里的 `mask_serial` 这种不需要记住状态的纯计算，直接写成普通函数更清爽；只有当需要“持续记住内部状态”（例如设备句柄、关闭历史）或“打包一组相关字段”时，才用 `class` 或 `@dataclass`。

**问：为什么书里常说“组合优先于继承”？**  
答：继承（`class B(A):`）容易把两个类绑死在一起。如果一个类只是“需要用到另一个对象的功能”，直接把它作为属性保存（例如 `self.backend = backend`）通常更简单、更好换。

---

## 动手练习

1. 运行 [05_classes_and_objects.py](05_classes_and_objects.py)，确认 `dev_a` 与 `dev_b` 状态互不影响，且 `DeviceSummary` 能直接打印出清晰内容。
2. 给 `SimpleDevice` 类增加一个方法 `is_open(self) -> bool`，在 `self.handle != 0` 时返回 `True`，否则返回 `False`，并打印打开前后的结果。
3. 在脚本末尾尝试执行 `summary.channels = 2`，亲眼观察 `FrozenInstanceError` 报错后再删去。
