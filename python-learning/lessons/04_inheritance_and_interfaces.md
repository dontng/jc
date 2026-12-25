# 第四讲：继承、抽象基类与接口实现（Java `extends` / `implements` 对照）

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)（`CanDeviceBackend`）、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)
- **配套可执行代码**：[04_inheritance_and_interfaces.py](04_inheritance_and_interfaces.py)

```bash
python python-learning/lessons/04_inheritance_and_interfaces.py
```

---

## 1. Java `extends` / `implements` vs Python 的三种等价机制

Java 严格区分单继承（`extends`）与多接口实现（`implements`）；Python 没有独立的 `interface` 关键字，而是按约束强度提供 **3 种机制**：

| 需求 | Java 写法 | Python 对应 | 绑定方式 | 何时使用 |
|---|---|---|---|---|
| **共享代码与父类状态** | `class B extends A` | `class B(A):`（调用 `super().__init__(...)`） | 显式继承 | 子类确实是父类的特化（is-a）且需复用父类实现 |
| **强制子类实现抽象契约** | `abstract class` / `interface` + `implements` | `class Base(ABC):` + `@abstractmethod` | 名义子类型（须显式继承） | 希望实例化时**立即报错**拦住漏写方法的子类 |
| **只约定方法签名、零耦合** | `interface` + `implements` | `class CanDeviceBackend(Protocol):` | 结构化子类型（**无需显式继承**） | 解耦主流程与具体硬件/第三方库（如 `jc` 驱动契约） |

---

## 2. 为什么 `jc` 选择 `Protocol` 而不是 `ABC`？

观察 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)：

- `MockZlgBackend` 与 `ZlgDllBackend` **并没有**共享公共的底层句柄代码（一个操作内存状态，一个调 Windows DLL）；
- 如果强制使用继承，只会多出一层毫无复用价值的父类依赖；
- 使用 `Protocol`，**任何**实现了 `open_device`、`get_device_info`、`close_device` 三个方法的类（包括将来单元测试里的极简假对象）都能直接传入 `open_inspect_close()`，实现“零继承耦合”。

> 补充：**鸭子类型（Duck Typing）** 是 Python 运行期的默认哲学——“只要它有这个方法，就能调用”。`Protocol` 可以理解为**带静态类型标注的鸭子类型**，既保留灵活性，又让 IDE / 类型检查器能提前查错。

---

## 3. 继承注意点：`super()` 与组合优先于继承

- **调用父类构造器**：Python 不会像 Java 一样自动调用无参 `super()`；子类如果重写了 `__init__`，**必须显式调用 `super().__init__(...)`**。
- **工程铁律（组合优先于继承）**：Python 虽然支持多继承 `class C(A, B):`，但多继承极易把方法解析顺序（MRO）和初始化流程搞复杂。在上位机代码中，**优先通过“把对象作为属性传进来（组合）”**（例如把 `backend` 传给流程函数），仅在真正明确的父子特化关系中才使用单继承。

---

## 三关自检

1. **讲清**：分别说明 `class B(A)`、`ABC`、`Protocol` 的区别，以及为什么 `MockZlgBackend` 没有写 `class MockZlgBackend(CanDeviceBackend):`。
2. **改参**：在 [04_inheritance_and_interfaces.py](04_inheritance_and_interfaces.py) 中，为 `AlwaysBusy` 改掉 `close_device` 方法名（例如改成 `close`），观察调用 `run_once(AlwaysBusy())` 时在哪个阶段报 `AttributeError`。
3. **排错**：运行脚本第 2 段观察 `IncompleteDriver()` 在实例化时立即报 `TypeError`，再对比 `Protocol`（仅在调用缺失方法时才报错）的差异。
