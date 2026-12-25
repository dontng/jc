# Python 学习目录（直达 `src/jc/` 工程代码）

本目录服务于逐行读懂并掌握 [src/jc/](../src/jc/)、[pyproject.toml](../pyproject.toml) 与 [tests/](../tests/)，按用途拆分为两个子目录：

- **`lessons/`（主线推荐）**：`00` 前缀为前置通识（编辑器工作流、工程设计、语法糖与版本选型）；`01–09` 参照《C 语言程序设计：现代方法》的教材组织方式编写，不预设其他语言前置知识，每章固定四段结构（**正文朴素写法 → 惯用写法 → 问与答 → 动手练习**），并配套独立完整的可执行 `.py` 实验文件。其中 `01–06` 打牢 Python 读写基本功，`07–09` 平滑衔接 [src/jc/](../src/jc/) 工程代码。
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
| 00 | [Python 常用符号完全上手手册（`:`、`.` 与全套标点）](lessons/00_python_symbols.md) | `:` 5 种用法、`.` 6 种用法、`()`/`[]`/`{}`、引号/前缀/转义、`*`/`@`/`->`/`_` 等速查与报错对照 |

### `01–06` · Python 语言基础（先写出来，再写简洁）

| 章次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 01 | [Python 程序的基本形式](lessons/01_basic_program.md) | [01_basic_program.py](lessons/01_basic_program.py) | 顺序执行、变量、`type()`/`repr()`、五种输出/格式化对比（含 `f-string`）、IEEE 754 `binary64` 与四种精确小数方案 | 全部脚本基础 |
| 02 | [表达式、选择与循环](lessons/02_expressions_and_flow.md) | [02_expressions_and_flow.py](lessons/02_expressions_and_flow.py) | `/` 与 `//`、`is` vs `==`、真值与短路、`if/elif/else`、`range()`/`for`/`while`、链式比较与早结束 | `cli.py`、`mock.py` |
| 03 | [容器与字符串（`list`、`tuple`、`dict` 与 `str`）](lessons/03_containers_and_strings.md) | [03_containers_and_strings.py](lessons/03_containers_and_strings.py) | `len`/`in`/`hex`/`enumerate`、列表别名 vs 浅拷贝、元组语义、字典选型、字符串不可变、推导式取舍 | `base.py`、`mock.py` |
| 04 | [函数——把代码组织成可复用的块](lessons/04_functions.md) | [04_functions.py](lessons/04_functions.py) | `def` 与 `return`、位置/默认/关键字参数、仅关键字 `*`、作用域、早返回、`lambda` | `base.py`、`cli.py` |
| 05 | [类与对象——把数据与动作打包](lessons/05_classes_and_objects.md) | [05_classes_and_objects.py](lessons/05_classes_and_objects.py) | `class`/`__init__`/`self`、实例状态与方法、不可变数据与 `@dataclass(frozen=True)`、`@property` | `base.py`、`mock.py` |
| 06 | [错误处理与资源清理](lessons/06_errors_and_cleanup.md) | [06_errors_and_cleanup.py](lessons/06_errors_and_cleanup.py) | 异常抛出与捕获、`try/except/else/finally`、自定义异常、幂等关闭与 `with` 上下文 | `base.py`、`cli.py` |

### `07–09` · 衔接 `src/jc/` 工程代码

| 章次 | 讲义 | 配套可执行代码 | 覆盖核心概念 | 对应工程文件 |
|---|---|---|---|---|
| 07 | [模块、包、多文件工程与接口解耦](lessons/07_modules_packages_protocol.md) | [07_modules_packages_protocol.py](lessons/07_modules_packages_protocol.py) | `import`、`__init__.py`、`pyproject.toml` 与 `src/`、继承、`ABC` 与 `Protocol` | `pyproject.toml`、`src/jc/` |
| 08 | [字节、位运算与调用 C 动态库（`ctypes`）](lessons/08_bytes_bits_and_ctypes.md) | [08_bytes_bits_and_ctypes.py](lessons/08_bytes_bits_and_ctypes.py) | `bytes` 与 NUL 截断、位运算解版本号、脱敏、`ctypes.Structure` 布局与 `byref` | `base.py`、`zlgcan.py` |
| 09 | [命令行程序与自动化单元测试](lessons/09_cli_and_unittest.md) | [09_cli_and_unittest.py](lessons/09_cli_and_unittest.py) | `__main__`、`argparse` 子命令、退出码、`Path`、`unittest` 与 `subTest` | `__main__.py`、`cli.py`、`tests/test_driver_open.py` |

每完成一章的阅读、运行与「三关自检」（讲清 / 改参 / 排错）后，在 [PROGRESS.md](../PROGRESS.md#能力看板python--srcjc-直达) 将对应项勾为 `[x]`。

---

## 归档速通：`compact-v1/`

保留早期 6 阶紧凑脚本（[01](compact-v1/01_print_vars_fstring.py) · [02](compact-v1/02_functions_if_bytes.py) · [03](compact-v1/03_dataclass_and_types.py) · [04](compact-v1/04_class_protocol_state.py) · [05](compact-v1/05_try_finally_errors.py) · [06](compact-v1/06_ctypes_and_cli.py)），适合已读完讲义后快速回顾单个语法点。
