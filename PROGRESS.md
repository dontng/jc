# jc 进展记录

## 前情提要

截至 2026-12-25，实验 01-A 已记录 Windows 识别 USBCANFD-100U。实验 01-B 已升级为标准可打包工程结构（`pyproject.toml` + `src/jc/core/driver/` + `src/jc/cli.py`），通过 8 项离线测试，并已通过 `.gitignore` 锁定 `private_adapters/` 私有隔离边界；门外讲义已按《C 语言程序设计：现代方法》教材风格重写为 **01–09 共 9 章**（零前置语言假设、去除强制 Java 对照；`01–06` 聚焦独立写代码的基本功，`07–09` 衔接 `src/jc/` 工程代码，每章固定「正文朴素写法 → 惯用写法 → 问与答 → 动手练习」并配独立可运行 `.py`）+ 保留 4 篇 `00` 系列通识。**已明确「知全而用简」原则与三阶段总路线**（Python 版 `jc` → 覆盖工作需求 → 重构成 C++ 版 `jc` 衔接 2027 下半年目标）。当前待办：先建立对现有代码的亲手掌控感（讲清/改参/排错三关），并在空闲 Windows 台架取得实验 01-B 真机输出。[架构与隔离边界](docs/architecture.md) · [三阶段路线](ROADMAP.md#三阶段总路线2026-12-起) · [实验过程和证据](experiments/01-device-open.md#形成过程)

## 能力看板（Python → `src/jc/` 直达）

每章读完讲义、跑通配套代码并完成「三关自检」（讲清 / 改参 / 排错）后，将 `[ ]` 改为 `[x]`。详见 [学习目录](python-learning/README.md)。

| 状态 | 编号 | 讲义与配套代码 | 覆盖 `src/jc/` 与工程范围 |
|---|---|---|---|
| `[ ]` | 00 | [VS Code + Python 通用快捷键与调试工作流](python-learning/lessons/00_vscode_workflow.md) | 零自定义通用快捷键、`F5` 与 Testing 面板调试 |
| `[ ]` | 00 | [项目结构、RESTful 思维与核心开发习惯](python-learning/lessons/00_engineering_mindset.md) | [docs/architecture.md](docs/architecture.md) 与工程设计原则 |
| `[ ]` | 00 | [语法糖的本质与克制](python-learning/lessons/00_syntax_sugar.md) | 语法糖红线与可读性取舍 |
| `[ ]` | 00 | [语言版本持续更新与 `jc` 的选型策略](python-learning/lessons/00_version_strategy.md) | `pyproject.toml` `>=3.10` / Python 3.12 选型 |
| `[ ]` | 00 | [Python 常用符号完全上手手册（`:`、`.` 与全套标点）](python-learning/lessons/00_python_symbols.md) | `:`、`.`、`()`/`[]`/`{}`、前缀/转义等全套符号速查 |
| `[ ]` | 00 | [`#!/usr/bin/env python3` 与常见文件头背后的底层规则](python-learning/lessons/00_file_headers_and_conventions.md) | POSIX shebang、Windows `py.exe`、`__future__`、PEP 规范与 `pyproject.toml` 入口 |
| `[ ]` | 01 | [Python 程序的基本形式](python-learning/lessons/01_basic_program.md) | 变量、基本类型、`type()`/`repr()`、IEEE 754、`f-string` |
| `[ ]` | 02 | [表达式、选择与循环](python-learning/lessons/02_expressions_and_flow.md) | 表达式、`is None`、`if/elif/else`、`for`/`while` |
| `[ ]` | 03 | [容器与字符串（`list`、`tuple`、`dict` 与 `str`）](python-learning/lessons/03_containers_and_strings.md) | `list`/`tuple`/`dict`/`str`、可变引用、推导式 |
| `[ ]` | 04 | [函数——把代码组织成可复用的块](python-learning/lessons/04_functions.md) | `def`/`return`、参数、仅关键字 `*`、作用域、早返回 |
| `[ ]` | 05 | [类与对象——把数据与动作打包](python-learning/lessons/05_classes_and_objects.md) | `class`/`__init__`/`self`、`@dataclass(frozen=True)`、`@property` |
| `[ ]` | 06 | [错误处理与资源清理](python-learning/lessons/06_errors_and_cleanup.md) | `try/except/else/finally`、自定义异常、`with` 清理 |
| `[ ]` | 07 | [模块、包、多文件工程与接口解耦](python-learning/lessons/07_modules_packages_protocol.md) | `import`、`pyproject.toml`、`src/jc/`、`ABC`/`Protocol` |
| `[ ]` | 08 | [字节、位运算与调用 C 动态库（`ctypes`）](python-learning/lessons/08_bytes_bits_and_ctypes.md) | `base.py`、`zlgcan.py`（字节、位运算、`ctypes.Structure`） |
| `[ ]` | 09 | [命令行程序与自动化单元测试](python-learning/lessons/09_cli_and_unittest.md) | `__main__.py`、`cli.py`、`tests/test_driver_open.py` |
| `[ ]` | 验收 | 独立读懂并小改 `src/jc/`，在 Windows 空闲台架跑通 `jc open --mode zlg` | 驱动层全量 + 真机闭环 |

## 建议与待决定

- **当前主线**：遵循「知全而用简」与「按需查字典、不顺序死背」原则，直接回到**阶段 1（Python 版 `jc` 上位机）**——按 [学习目录的上位机源码阅读路径](python-learning/README.md#理解当前-jc-上位机源码的最小阅读路径) 逐文件过「讲清 / 改参 / 排错」三关，撞到卡点再精准查对应章节；同时安排 Windows 空闲台架完成实验 01-B 真机验收。
- **并行领域线**：与 `python-learning/` 双线并行推进 [joint-learning/](joint-learning/README.md)（五支柱：研发概念/损耗 → 台架场景 → 数据验真与交付排错 → 上位机与 AI 赋能 → R1–R7 测开能力迁移），不因编码习惯培养节奏慢而停滞对上位机与被测对象的系统认知。
- **后续阶段**：阶段 2 用 Python 版 `jc` 覆盖真实工作刚需（防呆、诊断、统一序列、流式 CSV → XLSX、可选传感器），阶段 3 再在 `exp/cpp` 分支重构为 C++ 版 `jc`（不再提前并行开 C++ 分支）。详见 [三阶段路线](ROADMAP.md#三阶段总路线2026-12-起)。
- **待决定**：实验 01-B 真机实测窗口安排，以及是否立刻进入 `src/jc/` 逐文件三关走读或下一个最小切片。

## 按日记录

历史条目的日期依据仓库记录和提交日期（UTC+8）。现场操作的具体日期如果缺少证据，以记录日期为准。

### 2026-12-26

- **建立并重构五支柱领域与测开认知体系 `joint-learning/`（与 `python-learning/` 双线并行）**：新增 [joint-learning/README.md](joint-learning/README.md) 并将 4 张通用 SVG 图统一归口至根目录 [assets/](assets/)（[五支柱路线图](assets/jl-learning-map.svg)、[能量流与三大损耗及热滞后图](assets/jl-losses-and-anatomy.svg)、[通用台架三条链路图](assets/jl-bench-devices-map.svg)、[交付验真 4 层排错树](assets/jl-delivery-triage-4layers.svg)）；按“零基础可读、因果清晰、不注水不压缩”教材标准落地全部 8 篇核心章节：
  - `01-joint-concepts/`：[01 扭矩、转速、功率与减速机](joint-learning/01-joint-concepts/01-torque-speed-power.md)、[02 能量流与三大损耗（铜损/铁损/风摩）](joint-learning/01-joint-concepts/02-copper-iron-windage-losses.md)、[03 热滞后、电角度、背隙与反电动势](joint-learning/01-joint-concepts/03-thermal-lag-backlash-and-emf.md)；
  - `02-bench-and-setup/`：[01 台架实物精准对应](joint-learning/02-bench-and-setup/01-bench-devices-map.md)、[02 上游测试前提与关键变量](joint-learning/02-bench-and-setup/02-upstream-conditions-and-variables.md)；
  - `03-data-and-delivery/`：[00 交付验真总闸门与 8 条假数据识别](joint-learning/03-data-and-delivery/00-delivery-triage-checklist.md)；
  - `04-host-and-ai/`：[01 上位机固化与 AI 数据挖掘 4 步闭环](joint-learning/04-host-and-ai/01-host-and-ai-leverage.md)；
  - `05-sdet-and-transfer/`：[01 70/20/≤10 精力配比与 R1–R7 测开迁移路线](joint-learning/05-sdet-and-transfer/01-sdet-capability-map.md)。
  同步脱敏承接原技术归档中的通用假数据验真规律、安全红线与 R1–R7 能力标尺，消除拆仓后的真空地带，并在 [README.md](README.md) 与 [AGENTS.md](AGENTS.md) 补齐入口与公开/私有隔离约定。

### 2026-12-25

- **统一 `lessons/` 整体体例、补齐文件头惯例专题与上位机源码阅读路径**：重排 [01_basic_program.md](python-learning/lessons/01_basic_program.md)（消除零散补丁感，压缩至均衡篇幅并恢复「正文 → 惯用写法 → Q&A → 练习」统一四段结构），统一 `00_` 系列标题格式与 `01–09` 三行元信息头及 `X.Y` 小节编号；新增 [00_file_headers_and_conventions.md](python-learning/lessons/00_file_headers_and_conventions.md) 讲清 `#!/usr/bin/env python3`（POSIX `execve` / Windows `py.exe`）、`coding: utf-8`（PEP 263）、`from __future__ import annotations`（PEP 563）、docstring/SPDX 与 `pyproject.toml` `[project.scripts]` 背后的跨语言规范；在 [python-learning/README.md](python-learning/README.md) 顶部增补「按需查字典」原则与 `src/jc/` 逐文件最小阅读路径。
- **改为“就地解释、零前后跳转”编写方式**：清理 `01–09` 章中所有“见第 XX 章 / 详见某文件 / 提前预告未来章用法”的跳转表述；每章只拆解本章实际出现的符号与概念（如第 01 章只讲 `f-string` 的 `:`，第 02 章讲行尾 `:`，第 03 章讲字典 `:`、切片 `:` 与 `f"{n:04X}"`，第 04 章讲类型标注 `:` 与 `->`，第 08 章讲 `c_char * 20`，第 09 章讲 `|` 联合类型），确保单章顺序阅读即可立刻看懂。`00_python_symbols.md` 仅作为可选桌面字典保留，不再强制跳转。
- **补齐 Python 常用符号手册与第 01 章符号拆解**：新增独立速查手册 [00_python_symbols.md](python-learning/lessons/00_python_symbols.md)（详拆 `:` 5 种用法与格式说明符、`.` 6 种用法与 `42.hex()` 坑、`()`/`[]`/`{}`、引号/`f`/`b`/`r` 前缀与 `\` 转义、`,`/`=`/`!`/`_`/`*`/`**`/`->`/`@`/`|`/`&` 及综合自测与报错对照）；同时在 [01_basic_program.md](python-learning/lessons/01_basic_program.md) 新增第 6 节就地讲解本章符号，并在 [01_basic_program.py](python-learning/lessons/01_basic_program.py) 补齐可运行符号实测段。
- **补全 `lessons/01–09` 教材细节、替代对比与底层原理**：逐章消除“只提名字不写用法、只给惯用写法不给原因与取舍”的跳转感。第 01 章补齐 `type()`/`repr()` 实操、五种字符串输出/格式化完整对比，以及 IEEE 754 `binary64` 专题（`0.1`/`0.2`/`0.3`/`0.1+0.2` 精确十六进制与十进制值、1 ULP 差异、`math.isclose` / 定点整数缩放 / `Decimal("...")` / `Fraction` 四种用法，并同步更新 [01_basic_program.py](python-learning/lessons/01_basic_program.py)）；第 02–09 章补齐 `is` vs `==`、真值与短路、别名 vs 浅拷贝、默认可变参数陷阱、`return` vs `print`、`self` 底层去糖、`@dataclass` 手写展开、`try/except/else/finally`、`__enter__`/`__exit__`、`import`/`sys.path`/`pip install -e .`、继承/`ABC`/`Protocol` 三选一对比、位运算表与小端序、`argtypes`/`restype` 漏写后果、`Path`/`argparse`/`unittest` 断言速查与 `pytest` 对比。
- **按《C 语言程序设计：现代方法》风格重写 `lessons/` 为 01–09 章**：去除强制 Java 对照，不预设其他语言前置知识，先通过 `01–06` 章（基本程序形式、表达式与流程控制、容器与字符串、函数、类与对象、错误处理与清理）打牢独立写代码的基本功，再通过 `07–09` 章（模块/包/`Protocol`、字节/位运算/`ctypes`、CLI 与 `unittest`）衔接 `src/jc/` 工程代码；每章统一四段结构（正文朴素写法 → 惯用写法 → 问与答 → 动手练习）并配独立可运行 `.py` 文件，4 篇 `00_` 前置通识保持不动。全部 9 个脚本与 8 项单元测试已在 Linux Python 3.12 通过，同步更新 [python-learning/README.md](python-learning/README.md) 与本页看板。
- **扩拆 `lessons/` 为 01–08 讲（Java 对照 · 知全而用简）**：将原偏紧凑的 `01–04` 讲扩拆为 8 个独立主题（变量绑定与类型、5 种函数/方法写法与压制啰嗦感、类与 `@dataclass` 对照、继承/`ABC`/`Protocol`、异常与 `with` 生命周期、多文件与 Maven `pom.xml` vs `pyproject.toml`、位运算与 `ctypes`、CLI 与 `unittest`），每讲含 `.md` 讲义、可独立运行 `.py` 代码（已补 Python 3.10 `tomllib` 回退）与三关自检。全部 8 个脚本与 8 项单元测试已在 Linux Python 3.12 通过。同步更新 [python-learning/README.md](python-learning/README.md) 与本页看板。
- **沉淀脱敏设计目标、现实节奏与落盘推送规则**：新增 [docs/host-design.md](docs/host-design.md)（显式状态机内核、事件队列、WAL 只追加日志、确定性回放、统一 `SequenceRunner`、CANFD 通用避坑清单与工程判尺，不含任何公司私有信息）；在 [ROADMAP.md](ROADMAP.md) 补齐 2026-12 ~ 2027-06 现实节奏与砍功能顺序；在 [AGENTS.md](AGENTS.md) 明确重要结论不留上下文、确认后及时 commit 并 push；在 [README.md](README.md) 补入口链接。
- **确立「知全而用简」与三阶段总路线**：明确区分「识读力/视野」与「实现复杂度」——讲透语法糖与高级特性（给朴素 ↔ 高级对照），但 `jc` 落地代码保持紧凑、教科书式、干练，并以「讲清 / 改参 / 排错」三关验收；将后续主线收敛为「阶段 1 Python 版 `jc` → 阶段 2 覆盖真实工作需求 → 阶段 3 重构为 C++ 版 `jc`（`exp/cpp`）」。同步更新 [AGENTS.md](AGENTS.md)、[ROADMAP.md](ROADMAP.md) 与本页。
- **同步远端**：快进拉取 `cc07cf0`（`00_vscode_workflow.md` 改为通用快捷键与 Testing 面板调试）。

### 2026-12-24

- **SDK 核对**：对照官方 x64 包，确认设备信息结构体为 80 字节且字段偏移一致，静态确认 DLL 导出打开、读取和关闭三个接口。补强布局断言后，8 项离线测试通过。Windows 上的 DLL 加载和设备调用仍待验。[提交 `ae402e9`](https://github.com/dontng/jc/commit/ae402e9)
- **整理交接**：在实验页补齐从设备识别到 SDK 离线核对的过程，加入代码走读示例，并区分当前验收与后续候选。[提交 `070893a`](https://github.com/dontng/jc/commit/070893a)
- **进展入口**：建立本页，补录有证据的里程碑，写明对话开场与仓库记录的维护方式。[项目协作约定](AGENTS.md)
- **Python 入门起步**：建立 `python-learning/` 目录与一行 `hello.py` 热身。[提交 `e56045a`](https://github.com/dontng/jc/commit/e56045a)
- **Python 6 阶直达路线与能力看板**：反推出 6 个可运行教学脚本（`01` 到 `06`）并在本页建立能力看板。[提交 `b911ec6`](https://github.com/dontng/jc/commit/b911ec6)
- **结构化工程升级与隔离边界**：用 `pyproject.toml` + `src/jc/core/driver/` + `src/jc/cli.py` 取代平铺的 `python/` 脚本，新增 [docs/architecture.md](docs/architecture.md)，并在 `.gitignore` 锁定 `private_adapters/` 私有业务隔离区。[提交 `28b63f4`](https://github.com/dontng/jc/commit/28b63f4)
- **学习目录分层与全套讲义落盘**：归档 `compact-v1/`、移除 `hello.py`，在 `python-learning/lessons/` 交付 `01–04` 讲教材与可执行代码（[提交 `34e87b3`](https://github.com/dontng/jc/commit/34e87b3)），并将 4 篇前置通识独立归入 `00_` 系列（[00_vscode_workflow.md](python-learning/lessons/00_vscode_workflow.md)、[00_engineering_mindset.md](python-learning/lessons/00_engineering_mindset.md)、[00_syntax_sugar.md](python-learning/lessons/00_syntax_sugar.md)、[00_version_strategy.md](python-learning/lessons/00_version_strategy.md)），同时充实 IDEA vs VS Code 架构哲学对比、非 Web 场景下的 RESTful 落地与 FastAPI 薄壳代码对照；随后移除 `00_vscode_workflow.md` 中的自定义片段 `python.json`，改为零自定义通用快捷键与内置 Testing 面板调试。

### 2026-12-23

- **设备识别**：记录 Windows 设备管理器出现 `USBCANFD-100U`，明确 COM3 属于另一个串口设备。此时证据覆盖系统识别，SDK 调用待验。[提交 `79f2f61`](https://github.com/dontng/jc/commit/79f2f61)
- **SDK 与首版程序**：整理类型号、调用顺序和依赖，交付 Python 的 Mock 与 DLL 两条路径。首版记录 7 项离线测试通过，设备打开、读取、关闭待真机运行。[SDK 笔记](https://github.com/dontng/jc/commit/ac95812) · [首版实现](https://github.com/dontng/jc/commit/771ab16)

### 2026-12-21

- **起步**：把关节控制链路拆成可验证的实验，先用现有 100U 验证设备识别与 SDK 打开，写出实验 01 的操作方案和验收目标。[初始讨论](notes/2026-12-21.md) · [实验方案提交](https://github.com/dontng/jc/commit/ad4946f)
