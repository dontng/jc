# 第二讲：函数与方法的多种写法，以及如何压制 Python 的啰嗦感

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)
- **配套可执行代码**：[02_functions_and_methods.py](02_functions_and_methods.py)

```bash
python python-learning/lessons/02_functions_and_methods.py
```

---

## 1. Python 中写“函数 / 方法”的 5 种常见形式

在 Java 中，几乎所有逻辑都必须作为某个 `class` 的方法存在；Python 不做此限制，提供以下 5 种形式（各有明确职责，不可混用）：

| 形式 | 签名特征 | 何时使用 | Java 对照 |
|---|---|---|---|
| **模块级函数** | `def foo(x: int) -> str:`（无 `self`） | 不依赖对象状态的纯转换/工具逻辑（如 `format_bcd_version`、`mask_serial`） | `public static` 工具方法（但无需套空 `Utils` 类） |
| **实例方法** | `def open(self, index: int) -> int:` | 读写当前实例内部状态（如 `MockZlgBackend._active_handle`） | 普通实例方法（`self` 即显式 `this`） |
| **类方法 `@classmethod`** | `def from_name(cls, name: str) -> ...:` | 备选构造器（从配置/字符串创建实例），或读写类级别状态 | 静态工厂方法 `of()` / `from()` |
| **静态方法 `@staticmethod`** | `def is_valid_id(val: int) -> bool:`（无 `self`/`cls`） | 逻辑上强归属该类命名空间、但无需访问实例或类状态 | 类内的 `static` 辅助方法 |
| **匿名函数 `lambda`** | `lambda item: item.index` | 仅限单表达式回调（如 `sorted(..., key=...)`）；复杂逻辑禁用 | 简短单行 lambda `x -> x.index` |

---

## 2. 参数传递的 4 种灵活机制

Python 函数签名比 Java 方法重载更灵活——不需要为不同参数组合写 4 个同名重载方法：

1. **默认参数**：`def open_device(self, device_type: int, device_index: int = 0, reserved: int = 0)` —— 调用方可省略带默认值的参数。
2. **关键字参数**：`open_inspect_close(backend, device_type=42, device_index=0)` —— 显式写出参数名，杜绝传反相邻的两个整数参数。
3. **仅关键字参数（`*` 分隔符）**：`def configure(*, abit_bps: int, dbit_bps: int)` —— 强制调用方必须写参数名，提高安全敏感接口（如波特率、限位）的可读性。
4. **可变参数 `*args` / `**kwargs`**：接收任意数量位置参数（打包为 `tuple`）或关键字参数（打包为 `dict`）；主要用于薄封装或透传参数，业务函数慎用以免掩盖参数契约。

> **陷阱提醒**：永远不要用可变对象（如 `list` / `dict`）作为默认参数（`def f(items=[]):`），否则多次调用会共享同一个列表。正确写法是 `items: list[int] | None = None`，在函数内初始化。

---

## 3. 客观讨论：如何压制 Python 的啰嗦感？

Python 在某些地方比 Java 简短（无 `new`、无分号、无 `{}`），但在工程代码中确实会在另一些地方显得啰嗦（显式 `self`、长类型注解、`if __name__ == "__main__"`、`try/finally` 嵌套、`argparse` 配置）。

遵循「知全而用简」原则，压制表达有 4 条有效手法（**不牺牲可读性**）：

1. **能写模块函数就不硬造类**：避免 Java 习惯下的“空壳 `Helper`/`Util` 类”。
2. **用早返回（Guard Clause）压平嵌套**：先拦错误并 `return`，把主流程留在最外层左对齐。
3. **用 `*` 与关键字参数替代多份重载方法**。
4. **简洁写法不炫技**：例如用 `sorted(items, key=lambda x: x[1])` 替代 5 行临时排序函数，但绝不把多层循环与条件揉进一行推导式。

```python
# 嵌套较深的朴素写法
def check_port(raw: int | None) -> str:
    if raw is not None:
        if raw > 0:
            return f"ok:{raw}"
        else:
            return "err:non_positive"
    else:
        return "err:missing"

# 早返回（更平直、更易读）
def check_port_flat(raw: int | None) -> str:
    if raw is None:
        return "err:missing"
    if raw <= 0:
        return "err:non_positive"
    return f"ok:{raw}"
```

---

## 三关自检

1. **讲清**：对比说明模块级函数、`@staticmethod`、`@classmethod` 和实例方法各自适用于什么场景。
2. **改参**：在 [02_functions_and_methods.py](02_functions_and_methods.py) 中，尝试以位置参数调用 `make_channel_config(1000000, 5000000)`，观察 `*` 强制关键字参数触发的 `TypeError`。
3. **排错**：运行脚本末尾演示的可变默认参数陷阱，解释为什么应改为 `None` 默认值后再初始化列表。
