# Python 快速抵达地图（目标：逐行看懂 `src/jc/` 驱动层与 CLI）

不从厚书学起，也不停在单行 `print`。这里的 **6 个独立脚本**按 [src/jc/core/driver/](../src/jc/core/driver/) 与 [src/jc/cli.py](../src/jc/cli.py) 真实用到的语法反推，每阶只讲一组概念，全部跑通并动手改过一遍后，就能看懂并修改当前上位机核心代码。

> 10 秒热身：如果还没在本机运行过 Python，可以先执行 `python python-learning/hello.py`（对应 [hello.py](hello.py)）确认解释器可用。

## 6 阶通关表

| 阶梯 | 教学脚本 | 核心概念 | 对应 `src/jc/` 模块 |
|---|---|---|---|
| 01 | [01_print_vars_fstring.py](01_print_vars_fstring.py) | `print`、常量与进制、`f-string`（`!r` / `02X`） | `core/driver/zlgcan.py`（常量）、`cli.py`（终端输出） |
| 02 | [02_functions_if_bytes.py](02_functions_if_bytes.py) | `def` 函数与类型标注、`if`、位运算、`bytes` 解码与切片 | `core/driver/base.py`（版本格式化、解码与脱敏） |
| 03 | [03_dataclass_and_types.py](03_dataclass_and_types.py) | `@dataclass(frozen=True)`、`None` 与 `X \| None` | `core/driver/base.py`（`DeviceSummary`、`OpenResult`） |
| 04 | [04_class_protocol_state.py](04_class_protocol_state.py) | `class` / `self`、`tuple` / `list`、`Protocol` 接口解耦 | `core/driver/base.py`（`CanDeviceBackend`）、`mock.py` |
| 05 | [05_try_finally_errors.py](05_try_finally_errors.py) | `raise`、`try/except`、`try/finally` 保证硬件句柄必释放 | `core/driver/base.py`（`open_inspect_close`）、`cli.py` |
| 06 | [06_ctypes_and_cli.py](06_ctypes_and_cli.py) | `ctypes.Structure` 内存对齐、`byref`、`argparse`、`__main__` | `core/driver/zlgcan.py`、`cli.py`、`__main__.py` |

## 怎么用（每阶 5–10 分钟）

1. 先直接运行脚本看输出（例如 `python python-learning/01_print_vars_fstring.py`）；
2. 对照脚本里的注释读一遍，再按文件底部的「动手改一处」亲手改一次（含故意改坏看报错）；
3. 打开对应的 `src/jc/` 模块文件，确认自己能看懂每一行在做什么；
4. 在 [PROGRESS.md](../PROGRESS.md#能力看板python--srcjc-直达) 里把这一阶从 `[ ]` 改成 `[x]`。
