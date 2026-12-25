# 第 05 章：类与对象——把数据与动作打包

- **本章目标**：理解什么时候该用 `class`、什么时候普通函数就够；彻底弄懂 `__init__`、`self`、属性访问控制与 `@property`；对比手写类与 `@dataclass(frozen=True)` 的差异和取舍。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)
- **配套可执行代码**：[05_classes_and_objects.py](05_classes_and_objects.py)

```bash
python python-learning/lessons/05_classes_and_objects.py
```

---

## 1. 为什么需要类（`class`）？

如果只用零散变量管理一台设备，要写 `name_1`、`handle_1`、`opened_1`；管理两台就要复制出 `name_2`、`handle_2`、`opened_2`；而且每个函数都要传一堆散装参数，很容易把 `handle_1` 传给 `name_2`。

**类（Class）**是一份蓝图，把“**这份实体拥有哪些数据（属性）**”和“**可以对它做哪些动作（方法）**”绑在一起；按这份蓝图创建出来的具体实体叫**对象（实例 Instance）**。

```python
class SimpleDevice:
    def __init__(self, name):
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

Python 创建对象**不需要 `new` 关键字**，直接像调用函数一样调用类名即可：

```python
dev_a = SimpleDevice("100U-A")
dev_b = SimpleDevice("100U-B")

dev_a.open()
print(dev_a.handle)   # 4097 (0x1001)
print(dev_b.handle)   # 0 —— 两个对象各自保存独立状态，互不干扰
```

---

## 2. 拆解三个最容易让人发晕的细节

### 2.1 `__init__`（构造方法）
名字前后各有两个下划线（双下划线方法，常称 dunder method，意为“Python 解释器会在特定时机自动调用它”）。每次执行 `SimpleDevice("100U-A")` 时：
1. Python 先在内存里造出一个空白对象；
2. 立刻自动调用 `__init__(那个空白对象, "100U-A")`，把初始属性（`name`、`handle`）挂上去；
3. 返回这个初始化好的对象交给变量 `dev_a`。

### 2.2 `self` 到底是什么？
`self` **不是 Python 的保留关键字**，只是全行业统一约定用来指代“**当前正在被操作的这个对象自己**”的参数名。

当你写下：
```python
dev_a.open()
```
Python 底层实际执行的等价调用是：
```python
SimpleDevice.open(dev_a)   # 自动把点号左边的 dev_a 塞给第一个参数 self！
```
这就是为什么定义方法时第一个参数**必须写 `self`**，而调用 `dev_a.open()` 时括号里**不用自己传 `dev_a`**。少了 `self`，方法里就不知道要读写哪一台设备的 `handle`。

### 2.3 访问控制约定：单下划线 `_name`
Python 没有严格禁止外部读取的 `private` 关键字。社区用**单下划线前缀**（如 `self._active_handle`）向使用者发出明确约定：“这是类内部维护的状态，请通过 `open()` / `close()` 方法操作，不要从外部直接改它。”

---

## 3. `@property`：像读字段一样调用只读计算

假设你想从外面方便地查询设备当前“是不是打开着”，却又不想让调用者直接改一个独立的布尔变量 `is_open`（否则可能出现 `handle == 0` 但 `is_open == True` 的状态矛盾）。这时可以用 `@property` 装饰器：

```python
class SimpleDevice:
    def __init__(self, name):
        self.name = name
        self.handle = 0

    @property
    def is_open(self) -> bool:
        return self.handle != 0
```

使用时的区别：
- 不加 `@property`：调用方要写 `dev_a.is_open()`（带括号的方法调用）；
- 加了 `@property`：调用方直接写 `dev_a.is_open`（像读普通属性一样），且默认**只读**（写 `dev_a.is_open = True` 会直接报 `AttributeError`）。

**什么时候用 `@property`？** 只有计算很轻、没有副作用（不会发串口/CAN 报文、不会写文件）、逻辑上确实代表对象“某个当前特征”时才用。如果操作耗时或可能失败（例如真正读取硬件信息），务必写成普通方法 `get_device_info()`，让括号提醒调用者“这里在执行动作”。

---

## 4. 惯用写法（Idiom）：用 `@dataclass(frozen=True)` 表达数据载体

有一类类并没有“打开/关闭”等行为，纯粹用来**打包一组固定字段**（例如 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 里的 `DeviceSummary` 和 `OpenResult`）。

先看**朴素手写写法**：为了能正常创建、打印清晰内容、以及按内容判断两个对象是否相等，你必须自己写出三个样板方法：

```python
class DeviceSummaryManual:
    def __init__(self, hw_type: str, channels: int):
        self.hw_type = hw_type
        self.channels = channels

    def __repr__(self) -> str:
        return f"DeviceSummaryManual(hw_type={self.hw_type!r}, channels={self.channels!r})"

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, DeviceSummaryManual):
            return NotImplemented
        return (self.hw_type, self.channels) == (other.hw_type, other.channels)
```

每增加一个字段（比如 `hw_version`），上面 `__init__`、`__repr__`、`__eq__` 三个地方都得同步改，极易漏掉。

再看标准库 **`@dataclass(frozen=True)`** 写法：

```python
from dataclasses import dataclass

@dataclass(frozen=True)
class DeviceSummary:
    hw_type: str
    channels: int
```

它**自动生成**了与上面完全等价的 `__init__`、`__repr__`、`__eq__`，并且对比手写类多出两层保护：
1. **字段清单集中在一处**：读类定义就能一眼看全数据结构，不会漏改；
2. **`frozen=True`（冻结为只读）**：对象一旦创建，下游如果误写 `summary.channels = 2`，立刻抛出 `FrozenInstanceError` 阻止数据被静默改脏（同时让该对象可作为字典键使用）。

**取舍与代价**：
- 如果一个类**确实需要持续变更内部状态**（例如设备句柄管理器 `MockZlgBackend`，打开后要把 `_active_handle` 从 `0` 改为 `0x1001`），不要加 `frozen=True`——直接写普通 `class` 更自然。
- 如果类里要放默认值是列表的字段（很少见），不能直接写 `tags: list[str] = []`，否则所有对象会共用同一个默认列表；要改用 `field(default_factory=list)`，让每个新对象创建时现造一个独立空列表。

---

## 问与答（Q&A）

**问：是不是所有代码都要装进 `class` 里？**  
答：不需要。像 `mask_serial()`、`format_version()` 这种没有内部状态、每次只靠输入算输出的纯转换，写成模块级普通函数最清爽。只有当你需要“长期记住一份状态”（如句柄与关闭历史）或“打包一组相关字段”（如 `DeviceSummary`）时，才写 `class` 或 `@dataclass`。

**问：不加 `@dataclass` 时，`print(obj)` 为什么输出 `<__main__.Foo object at 0x7f...>` 这种看不懂的地址？**  
答：因为默认的 `__repr__` 只会打印类名和内存地址。要么自己手写 `def __repr__(self): ...`，要么用 `@dataclass` 自动生成。

**问：把属性直接写在 `class` 下面（不在 `__init__` 里）会出什么问题？**  
答：写在 `class` 体顶层的叫**类属性**，被**所有实例共享**。如果是常量（如 `DEFAULT_TIMEOUT = 1.0`）没问题；但如果误把可变列表 `history = []` 写在类顶层，那么 `dev_a` 和 `dev_b` 会往同一个列表里写历史！凡是“每个对象各自一份”的可变状态，一律写在 `__init__` 里的 `self.xxx` 上。

---

## 动手练习

1. 运行 [05_classes_and_objects.py](05_classes_and_objects.py)，确认 `dev_a` 与 `dev_b` 的状态互不影响，且 `DeviceSummary` 能直接打印并按内容比较相等。
2. 给 `05_classes_and_objects.py` 中的 `SimpleDevice` 增加一个 `@property def is_open(self) -> bool:`，分别在打开前、打开后、关闭后打印 `dev_a.is_open`（注意不加括号）。
3. 尝试在脚本末尾执行 `summary.channels = 2`，观察 `FrozenInstanceError` 报错后再删去。
