# Python 学习目录（直达 `src/jc/` 工程代码）

本目录服务于逐行读懂并掌握 [src/jc/](../src/jc/)、[pyproject.toml](../pyproject.toml) 与 [tests/](../tests/)，按用途拆分为两个子目录：

- **`lessons/`（主线推荐）**：`00` 前缀为前置通识（编辑器工作流、工程设计、语法糖与版本选型）；`01–08` 为按主题拆细的教科书式讲义（`.md`）+ 独立完整可执行实验代码（`.py`），突出 Java ↔ Python 对照与「朴素写法 ↔ 简洁写法」。
- **`compact-v1/`（归档保留）**：早期的 6 个紧凑单文件速通脚本，供需要速查时对照。

---

## 主线讲义：`lessons/`

### `00` 系列 · 前置工作流与工程通识

| 编号 | 主题 | 涵盖内容 |
|---|---|---|
| 00 | [VS Code + Python 通用快捷键与调试工作流](lessons/00_vscode_workflow.md) | IDEA vs VS Code 哲学差异、零自定义通用快捷键、`Ctrl+.`/`F12`/`F5` 与 Testing 面板调试 |
| 00 | [项目结构、RESTful 思维与核心开发习惯](lessons/00_engineering_mindset.md) | 变化频率隔离、依赖倒置、RESTful 幂等与状态码、失败优先与延迟抽象 |
| 00 | [语法糖的本质与克制](lessons/00_syntax_sugar.md) | 语法糖的本质、何时降低出错、何时成为负资产、工程取舍红线 |
| 00 | [语言版本持续更新与 `jc` 的选型策略](lessons/00_version_strategy.md) | Java/Python 发布列车与 LTS/甜点区、`jc` 的 `>=3.10` / 3.12 选型依据 |

### `01–08` · Python 核心讲义与配套可执行代码（Java 对照 · 知全而用简）

| 讲次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 01 | [变量模型、动态绑定、`None` 与类型契约](lessons/01_variables_and_types.md) | [01_variables_and_types.py](lessons/01_variables_and_types.py) | 名称绑定 vs 类型格、可变/不可变、`Final`、`is None`、`f-string` | `zlgcan.py`、`base.py`、`mock.py` |
| 02 | [函数与方法的多种写法与压制啰嗦感](lessons/02_functions_and_methods.md) | [02_functions_and_methods.py](lessons/02_functions_and_methods.py) | 模块函数、实例方法、`@classmethod`、`@staticmethod`、`lambda`、`*` 仅关键字、`*args`/`**kwargs`、早返回 | `base.py`、`mock.py` |
| 03 | [类、对象构造与 `@dataclass`](lessons/03_classes_and_dataclasses.md) | [03_classes_and_dataclasses.py](lessons/03_classes_and_dataclasses.py) | 无 `new` 构造、`__init__`/`self`、朴素手写类 ↔ `@dataclass(frozen=True)`、`@property` | `base.py`、`mock.py` |
| 04 | [继承、抽象基类与接口实现](lessons/04_inheritance_and_interfaces.md) | [04_inheritance_and_interfaces.py](lessons/04_inheritance_and_interfaces.py) | Java `extends`/`implements` ↔ 单继承 `super()`、MRO、`ABC`、`Protocol`、鸭子类型 | `base.py`、`mock.py`、`zlgcan.py` |
| 05 | [异常处理、资源生命周期与上下文管理](lessons/05_errors_and_lifecycle.md) | [05_errors_and_lifecycle.py](lessons/05_errors_and_lifecycle.py) | 无受检异常、`raise`、`try/except/else/finally`、`with` 与 `@contextmanager` | `base.py`、`cli.py` |
| 06 | [多文件模块组织与工程管理](lessons/06_modules_and_packages.md) | [06_modules_and_packages.py](lessons/06_modules_and_packages.py) | 同文件类+`main` vs 多文件拆分、Maven `pom.xml` ↔ `pyproject.toml`/`venv`/`pip`/`src/`、`__init__.py` | `pyproject.toml`、`src/jc/` |
| 07 | [位运算、字节串与 `ctypes` 内存布局](lessons/07_bytes_bits_and_ctypes.md) | [07_bytes_bits_and_ctypes.py](lessons/07_bytes_bits_and_ctypes.py) | `>>`/`&`/`02X`、`bytes` 与 NUL 截断、脱敏、`ctypes.Structure` 对齐与 `byref` | `base.py`、`zlgcan.py` |
| 08 | [程序入口、命令行解析与单元测试](lessons/08_cli_and_unittest.md) | [08_cli_and_unittest.py](lessons/08_cli_and_unittest.py) | `__main__`、`SystemExit`、`argparse` 子命令、`Path`、`unittest` 与 `subTest` | `__main__.py`、`cli.py`、`tests/test_driver_open.py` |

每完成一讲的阅读、运行与「三关自检」（讲清 / 改参 / 排错）后，在 [PROGRESS.md](../PROGRESS.md#能力看板python--srcjc-直达) 将对应项勾为 `[x]`。

---

## 归档速通：`compact-v1/`

保留早期 6 阶紧凑脚本（[01](compact-v1/01_print_vars_fstring.py) · [02](compact-v1/02_functions_if_bytes.py) · [03](compact-v1/03_dataclass_and_types.py) · [04](compact-v1/04_class_protocol_state.py) · [05](compact-v1/05_try_finally_errors.py) · [06](compact-v1/06_ctypes_and_cli.py)），适合已读完讲义后快速回顾单个语法点。
