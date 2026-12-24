# 第一讲：入口约定、类型契约与不可变数据载体

- **对应工程源码**：[src/jc/__main__.py](../../src/jc/__main__.py)、[src/jc/cli.py](../../src/jc/cli.py)、[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)
- **配套可执行代码**：[01_entry_types_dataclass.py](01_entry_types_dataclass.py)

```bash
python python-learning/lessons/01_entry_types_dataclass.py
python python-learning/lessons/01_entry_types_dataclass.py --simulate-fail
```

---

## 1. 模块执行模型与程序入口

Java 要求程序必须从某个类的 `public static void main(String[] args)` 启动；Python 没有强制的主函数语法，**任何 `.py` 文件从第一行到最后一行都是可执行代码**。

同一个文件既可能被用户直接运行（`python -m jc`），也可能被单元测试通过 `import` 加载。Python 用内置变量 `__name__` 区分这两种场景：

- 当文件作为主程序直接运行时，解释器将其 `__name__` 设为 `"__main__"`；
- 当文件被其他模块 `import` 时，`__name__` 为其模块名（如 `"jc.cli"`）。

因此在入口文件中使用：

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

其中 `main()` 返回整型退出码（`0` 表示成功，非 `0` 表示失败），`raise SystemExit(...)` 将该状态码交还给操作系统或外层脚本（例如 PowerShell 的 `$LASTEXITCODE`）。

---

## 2. 类型标注、联合类型与 `None`

Python 是动态类型语言，运行期不强制检查变量类型。但当代码规模超过数十行，缺乏类型契约会显著增加阅读与重构成本。

观察 `src/jc/cli.py` 中的函数签名：

```python
def main(argv: list[str] | None = None) -> int:
```

- `def`（define）：定义函数。
- `argv: list[str] | None`：联合类型（Union）——要么是字符串列表 `list[str]`，要么是空值 `None`（语义等价于 Java 中的 `null`）。
- `= None`：默认参数值。直接运行命令行时不传 `argv`，参数解析器自动读取系统命令行参数；单元测试时则显式传入参数列表，从而无需启动子进程即可测试 CLI。
- `-> int`：声明返回值为整型退出码。
- 文件顶部的 `from __future__ import annotations` 使解释器延迟求值类型标注，保证较旧的 Python 版本也能稳定解析 `X | None`。

---

## 3. 对象构造与不可变值对象（`@dataclass(frozen=True)`）

在 Python 中，**实例化对象不使用 `new` 关键字**，直接调用类名即可（如 `DeviceSummary(...)`）。

在 `src/jc/core/driver/base.py` 中，设备摘要与执行结果被定义为：

```python
@dataclass(frozen=True)
class DeviceSummary:
    hw_version: str
    can_channels: int
    hw_type: str
    serial_masked: str
```

其设计意图包含三点：

1. **`@dataclass`**：自动根据字段声明生成构造方法 `__init__`、相等性比较 `__eq__` 和可读字符串表示 `__repr__`，省去样板代码。
2. **`frozen=True`**：实例一旦构造，任何对字段的重新赋值都会抛出 `FrozenInstanceError`。对于“从硬件读出的设备摘要”和“一次实验的执行结果”，它们本质上是只读事实记录，不可变约束可以从语言层面防止下游意外篡改。
3. **`summary: DeviceSummary | None = None`**：打开失败时不存在有效摘要，用显式 `None` 表达缺失，迫使调用方在使用前检查 `if result.summary is not None:`。

---

## 动手验证

1. 分别运行无参数与 `--simulate-fail` 两种命令，并在 PowerShell 中紧接执行 `echo $LASTEXITCODE`（Linux/bash 用 `echo $?`），确认退出码分别为 `0` 与 `1`。
2. 打开 [01_entry_types_dataclass.py](01_entry_types_dataclass.py)，取消底部 `frozen=True` 验证行的注释并运行，观察 `FrozenInstanceError` 的完整报错信息。
3. 对照 [tests/test_driver_open.py](../../tests/test_driver_open.py)，查看 `cli_main(["open", "--mode", "mock", "--scenario", "ok"])` 是如何通过 `argv` 参数直接复测 `main()` 的。
