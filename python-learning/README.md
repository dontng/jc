# Python 学习目录（直达 `src/jc/` 工程代码）

本目录服务于逐行读懂并掌握 [src/jc/](../src/jc/)、[pyproject.toml](../pyproject.toml) 与 [tests/](../tests/)，按用途分为两块：

- **`lessons/`（主线推荐）**：`00` 前缀为专题速查与工程通识；`01–09` 按统一教材体例编写（**正文朴素写法 → 惯用写法 → 问与答 → 动手练习**），单章自洽不强制前后跳转，并配独立可运行 `.py` 实验文件。
- **`compact-v1/`（归档保留）**：早期 6 个紧凑单文件速通脚本，供快速回顾单个语法点。

> **使用方式（避免走马观花）**：不必先啃完全部讲义再回去写上位机。把它当作**案头字典**——直接打开 `src/jc/` 推进上位机，**撞到哪行卡壳，再按下面映射表精准翻对应那一节**，每轮只吃透 1 个概念并通过「讲清 / 改参 / 排错」三关。

---

## 理解当前 `jc` 上位机源码的最小阅读路径

如果你现在就想回到 [src/jc/](../src/jc/) 逐行看懂现有上位机代码，**不必按 `01→09` 顺序通读**，按目标源码直接查对应章节即可：

| 你正在看的上位机文件 | 必读章节（核心概念） | 按需查阅（撞到再翻） |
|---|---|---|
| [src/jc/\_\_main\_\_.py](../src/jc/__main__.py) + [pyproject.toml](../pyproject.toml) | [第 07 章](lessons/07_modules_packages_protocol.md)（`__main__`、`SystemExit`、`pyproject.toml`、`src/`） | [文件惯例](lessons/00_file_headers_and_conventions.md)（为什么不写 `#!/usr/bin/env python3`、`from __future__`） |
| [src/jc/cli.py](../src/jc/cli.py) | [第 09 章](lessons/09_cli_and_unittest.md)（`argparse`、`Path`、退出码、`main(argv)`） | [第 01 章](lessons/01_basic_program.md)（`f-string`）、[第 02 章](lessons/02_expressions_and_flow.md)（`is None`/`if`）、[第 06 章](lessons/06_errors_and_cleanup.md)（`try/except`） |
| [src/jc/core/driver/base.py](../src/jc/core/driver/base.py) | [第 05 章](lessons/05_classes_and_objects.md)（`@dataclass(frozen=True)`）· [第 06 章](lessons/06_errors_and_cleanup.md)（`try/finally` 防漏关）· [第 07 章](lessons/07_modules_packages_protocol.md)（`Protocol`） | [第 03 章](lessons/03_containers_and_strings.md)（切片脱敏）、[第 04 章](lessons/04_functions.md)（类型标注与早返回）、[第 08 章](lessons/08_bytes_bits_and_ctypes.md)（位运算与 NUL 截断） |
| [src/jc/core/driver/mock.py](../src/jc/core/driver/mock.py) | [第 05 章](lessons/05_classes_and_objects.md)（`class`/`__init__`/`self`/单下划线状态）· [第 03 章](lessons/03_containers_and_strings.md)（`tuple`/`list`） | [第 02 章](lessons/02_expressions_and_flow.md)（`is not None`）、[第 06 章](lessons/06_errors_and_cleanup.md)（`raise`） |
| [src/jc/core/driver/zlgcan.py](../src/jc/core/driver/zlgcan.py) | [第 08 章](lessons/08_bytes_bits_and_ctypes.md)（`ctypes.Structure` 对齐、`argtypes`/`restype`、`byref`） | [第 09 章](lessons/09_cli_and_unittest.md)（`Path.resolve()`）、[第 06 章](lessons/06_errors_and_cleanup.md)（`FileNotFoundError`） |
| [tests/test_driver_open.py](../tests/test_driver_open.py) | [第 09 章](lessons/09_cli_and_unittest.md)（`unittest`、常用断言、`subTest`） | [第 08 章](lessons/08_bytes_bits_and_ctypes.md)（结构体偏移核对） |

> **最省时间的三章直通车**：如果你已经能看懂基础的变量/`if`/`for`，想最快读透整套 `src/jc/`，优先翻 **[05 类与 `@dataclass`](lessons/05_classes_and_objects.md) → [06 `try/finally`](lessons/06_errors_and_cleanup.md) → [08 `ctypes`](lessons/08_bytes_bits_and_ctypes.md)**，再顺手看 **[07 `Protocol`](lessons/07_modules_packages_protocol.md) 与 [09 `argparse`/`unittest`](lessons/09_cli_and_unittest.md)**；`01–04` 和 `00` 系列随时卡壳随时查。

---

## 主线讲义：`lessons/`

### `00` 系列 · 专题速查与工程通识（按需查阅）

| 编号 | 主题 | 涵盖内容 |
|---|---|---|
| 00 | [VS Code + Python 通用快捷键与调试工作流](lessons/00_vscode_workflow.md) | IDEA vs VS Code 哲学差异、零自定义通用快捷键、`Ctrl+.`/`F12`/`F5` 与 Testing 面板调试 |
| 00 | [项目结构、RESTful 思维与核心开发习惯](lessons/00_engineering_mindset.md) | 变化频率隔离、依赖倒置、RESTful 幂等与状态码、失败优先与延迟抽象 |
| 00 | [语法糖的本质与克制](lessons/00_syntax_sugar.md) | 语法糖的本质、何时降低出错、何时成为负资产、工程取舍红线 |
| 00 | [语言版本持续更新与 `jc` 的选型策略](lessons/00_version_strategy.md) | Java/Python 发布列车与 LTS/甜点区、`jc` 的 `>=3.10` / 3.12 选型依据 |
| 00 | [Python 常用符号完全上手手册（`:`、`.` 与全套标点）](lessons/00_python_symbols.md) | `:` 5 种用法、`.` 6 种用法、`()`/`[]`/`{}`、引号/前缀/转义、`*`/`@`/`->`/`_` 与报错对照 |
| 00 | [`#!/usr/bin/env python3` 与常见文件头背后的底层规则](lessons/00_file_headers_and_conventions.md) | POSIX shebang 与 Windows `py.exe`、PEP 263 编码、`__future__`、docstring/SPDX 与 `pyproject.toml` 入口 |

### `01–06` · Python 语言基础（先写出来，再写简洁）

| 章次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 01 | [Python 程序的基本形式](lessons/01_basic_program.md) | [01_basic_program.py](lessons/01_basic_program.py) | 顺序执行、变量、`type()`/`repr()`、`.` 访问、IEEE 754 与四种精确小数方案、`f-string` 与五种格式化对比 | `cli.py`、`zlgcan.py` |
| 02 | [表达式、选择与循环](lessons/02_expressions_and_flow.md) | [02_expressions_and_flow.py](lessons/02_expressions_and_flow.py) | `/` 与 `//`、`is` vs `==`、真值与短路、`if/elif/else`、`range()`/`for`/`while`、链式比较与早结束 | `cli.py`、`base.py`、`mock.py` |
| 03 | [容器与字符串（`list`、`tuple`、`dict` 与 `str`）](lessons/03_containers_and_strings.md) | [03_containers_and_strings.py](lessons/03_containers_and_strings.py) | `len`/`in`/`hex`/`enumerate`、列表别名 vs 浅拷贝、元组语义、字典选型、字符串不可变、推导式取舍 | `base.py`、`mock.py` |
| 04 | [函数——把代码组织成可复用的块](lessons/04_functions.md) | [04_functions.py](lessons/04_functions.py) | `def` 与 `return`、位置/默认/关键字参数、默认可变参数陷阱、类型标注、仅关键字 `*`、`lambda` | `base.py`、`cli.py` |
| 05 | [类与对象——把数据与动作打包](lessons/05_classes_and_objects.md) | [05_classes_and_objects.py](lessons/05_classes_and_objects.py) | `class`/`__init__`/`self`、单下划线状态、`@property`、手写类 vs `@dataclass(frozen=True)` | `base.py`、`mock.py` |
| 06 | [错误处理与资源清理](lessons/06_errors_and_cleanup.md) | [06_errors_and_cleanup.py](lessons/06_errors_and_cleanup.py) | Traceback 读法、`try/except/else/finally`、`raise` 与自定义异常、防句柄泄漏与 `with` 协议 | `base.py`、`cli.py`、`zlgcan.py` |

### `07–09` · 衔接 `src/jc/` 工程代码

| 章次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 07 | [模块、包、多文件工程与接口解耦](lessons/07_modules_packages_protocol.md) | [07_modules_packages_protocol.py](lessons/07_modules_packages_protocol.py) | `import`、`__main__` 与 `SystemExit`、`__init__.py`、`pyproject.toml` 与 `venv`、继承/`ABC`/`Protocol` 对比 | `pyproject.toml`、`src/jc/` |
| 08 | [字节、位运算与调用 C 动态库（`ctypes`）](lessons/08_bytes_bits_and_ctypes.md) | [08_bytes_bits_and_ctypes.py](lessons/08_bytes_bits_and_ctypes.py) | 位运算速查、`bytes` 与 NUL 截断、小端序、`ctypes.Structure` 布局对齐、`argtypes`/`restype`/`byref` | `base.py`、`zlgcan.py` |
| 09 | [命令行程序与自动化单元测试](lessons/09_cli_and_unittest.md) | [09_cli_and_unittest.py](lessons/09_cli_and_unittest.py) | `pathlib.Path`、`argparse` 子命令、退出码与输出流、`unittest` 断言、可注入 `argv` 与 `subTest` | `__main__.py`、`cli.py`、`tests/test_driver_open.py` |

每完成一章的阅读、运行与「三关自检」（讲清 / 改参 / 排错）后，在 [PROGRESS.md](../PROGRESS.md#能力看板python--srcjc-直达) 将对应项勾为 `[x]`。

---

## 归档速通：`compact-v1/`

保留早期 6 阶紧凑脚本（[01](compact-v1/01_print_vars_fstring.py) · [02](compact-v1/02_functions_if_bytes.py) · [03](compact-v1/03_dataclass_and_types.py) · [04](compact-v1/04_class_protocol_state.py) · [05](compact-v1/05_try_finally_errors.py) · [06](compact-v1/06_ctypes_and_cli.py)），适合已读完讲义后快速回顾单个语法点。
