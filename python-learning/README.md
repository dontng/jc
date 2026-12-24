# Python 快速抵达地图（目标：逐行看懂 `exp01_device_open.py`）

不从厚书学起，也不停在单行 `print`。这里的 **6 个独立脚本**按 [python/exp01_device_open.py](../python/exp01_device_open.py) 真实用到的语法反推，每阶只讲一组概念，全部跑通并动手改过一遍后，就能看懂并修改 `exp01` 的任意一行。

> 10 秒热身：如果还没在本机运行过 Python，可以先执行 `python python-learning/hello.py`（对应 [hello.py](hello.py)）确认解释器可用。

## 6 阶通关表

| 阶梯 | 教学脚本 | 核心概念 | 对应 `exp01_device_open.py` |
|---|---|---|---|
| 01 | [01_print_vars_fstring.py](01_print_vars_fstring.py) | `print`、常量与进制、`f-string`（`!r` / `02X`） | L26–32, L322, L338–346 |
| 02 | [02_functions_if_bytes.py](02_functions_if_bytes.py) | `def` 函数与类型标注、`if`、位运算、`bytes` 解码与切片 | L89–109 |
| 03 | [03_dataclass_and_types.py](03_dataclass_and_types.py) | `@dataclass(frozen=True)`、`None` 与 `X \| None` | L54–77, L111–121 |
| 04 | [04_class_protocol_state.py](04_class_protocol_state.py) | `class` / `self`、`tuple` / `list`、`Protocol` 接口解耦 | L79–87, L124–180 |
| 05 | [05_try_finally_errors.py](05_try_finally_errors.py) | `raise`、`try/except`、`try/finally` 保证硬件句柄必释放 | L221–281, L324–333 |
| 06 | [06_ctypes_and_cli.py](06_ctypes_and_cli.py) | `ctypes.Structure` 内存对齐、`byref`、`argparse`、`__main__` | L35–51, L182–219, L284–351 |

## 怎么用（每阶 5–10 分钟）

1. 先直接运行脚本看输出（例如 `python python-learning/01_print_vars_fstring.py`）；
2. 对照脚本里的注释读一遍，再按文件底部的「动手改一处」亲手改一次（含故意改坏看报错）；
3. 打开对应的 `python/exp01_device_open.py` 行段，确认自己能看懂每一行在做什么；
4. 在 [PROGRESS.md](../PROGRESS.md#能力看板python--exp01-直达) 里把这一阶从 `[ ]` 改成 `[x]`。
