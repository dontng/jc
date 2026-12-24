# Python 学习目录（直达 `src/jc/` 工程代码）

本目录服务于逐行读懂并掌握 [src/jc/](../src/jc/)、[pyproject.toml](../pyproject.toml) 与 [tests/](../tests/)，按风格拆分为两个子目录：

- **`lessons/`（主线推荐）**：教科书式凝练讲义（`.md`）+ 独立完整可执行实验代码（`.py`），共 4 讲覆盖当前上位机工程的全部语法与机制。
- **`compact-v1/`（归档保留）**：早期的 6 个紧凑单文件速通脚本，供需要速查时对照。

---

## 主线讲义：`lessons/`（00–05 讲）

| 讲次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 00 | [VS Code 快捷输入、核心快捷键与调试配置](lessons/00_vscode_workflow.md) | 本地 `python.json` / `launch.json` 配置 | `jmain`/`fdc`/`tryf`/`pv` 片段、`Ctrl+.`/`F12`/`F5` 调试 | 本地编辑器与 `src/jc/` 调试入口 |
| 01 | [入口约定、类型契约与不可变数据载体](lessons/01_entry_types_dataclass.md) | [01_entry_types_dataclass.py](lessons/01_entry_types_dataclass.py) | `__main__`、`SystemExit`、`X \| None`、无 `new` 实例化、`@dataclass(frozen=True)` | `src/jc/__main__.py`、`cli.py`、`base.py` |
| 02 | [实例状态、接口契约与资源释放](lessons/02_class_protocol_finally.md) | [02_class_protocol_finally.py](lessons/02_class_protocol_finally.py) | `class` / `__init__` / `self`、`tuple` / `list`、`Protocol`、`try / finally` | `src/jc/core/driver/base.py`、`mock.py` |
| 03 | [位运算、字节串与 `ctypes` 内存布局](lessons/03_bytes_bits_ctypes.md) | [03_bytes_bits_ctypes.py](lessons/03_bytes_bits_ctypes.py) | `>>` / `&` / `02X`、`bytes` 与 `NUL` 截断、切片脱敏、`ctypes.Structure` 对齐与 `byref` | `src/jc/core/driver/base.py`、`zlgcan.py` |
| 04 | [命令行解析、包边界与单元测试](lessons/04_cli_packaging_testing.md) | [04_cli_packaging_testing.py](lessons/04_cli_packaging_testing.py) | `argparse` 子命令、`Path`、`src/` 包布局、`unittest` 与 `subTest` | `pyproject.toml`、`cli.py`、`tests/test_driver_open.py` |
| 05 | [工程结构设计、RESTful 思维与核心开发习惯](lessons/05_engineering_mindset.md) | 架构设计复盘（无新增语法） | 变化频率隔离、依赖倒置、RESTful 幂等与状态码、失败优先与延迟抽象 | [docs/architecture.md](../docs/architecture.md) 与全局设计 |

每完成一讲的阅读、运行与「动手验证」后，在 [PROGRESS.md](../PROGRESS.md#能力看板python--srcjc-直达) 将对应项勾为 `[x]`。

---

## 归档速通：`compact-v1/`

保留早期 6 阶紧凑脚本（[01](compact-v1/01_print_vars_fstring.py) · [02](compact-v1/02_functions_if_bytes.py) · [03](compact-v1/03_dataclass_and_types.py) · [04](compact-v1/04_class_protocol_state.py) · [05](compact-v1/05_try_finally_errors.py) · [06](compact-v1/06_ctypes_and_cli.py)），适合已读完讲义后快速回顾单个语法点。
