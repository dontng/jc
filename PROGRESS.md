# jc 进展记录

## 前情提要

截至 2026-12-25，实验 01-A 已记录 Windows 识别 USBCANFD-100U。实验 01-B 已升级为标准可打包工程结构（`pyproject.toml` + `src/jc/core/driver/` + `src/jc/cli.py`），通过 8 项离线测试，并已通过 `.gitignore` 锁定 `private_adapters/` 私有隔离边界；门外已整理完成 4 讲讲义与 `00` 系列通识。**已明确「知全而用简」原则与三阶段总路线**（Python 版 `jc` → 覆盖工作需求 → 重构成 C++ 版 `jc` 衔接 2027 下半年目标）。当前待办：先建立对现有代码的亲手掌控感（讲清/改参/排错三关），并在空闲 Windows 台架取得实验 01-B 真机输出。[架构与隔离边界](docs/architecture.md) · [三阶段路线](ROADMAP.md#三阶段总路线2026-12-起) · [实验过程和证据](experiments/01-device-open.md#形成过程)

## 能力看板（Python → `src/jc/` 直达）

每讲读完讲义、跑通配套代码并完成「动手验证」后，将 `[ ]` 改为 `[x]`。详见 [学习目录](python-learning/README.md)。

| 状态 | 编号 | 讲义与配套代码 | 覆盖 `src/jc/` 与工程范围 |
|---|---|---|---|
| `[ ]` | 00 | [VS Code + Python 通用快捷键与调试工作流](python-learning/lessons/00_vscode_workflow.md) | 零自定义通用快捷键、`F5` 与 Testing 面板调试 |
| `[ ]` | 00 | [项目结构、RESTful 思维与核心开发习惯](python-learning/lessons/00_engineering_mindset.md) | [docs/architecture.md](docs/architecture.md) 与工程设计原则 |
| `[ ]` | 00 | [语法糖的本质与克制](python-learning/lessons/00_syntax_sugar.md) | 语法糖红线与可读性取舍 |
| `[ ]` | 00 | [语言版本持续更新与 `jc` 的选型策略](python-learning/lessons/00_version_strategy.md) | `pyproject.toml` `>=3.10` / Python 3.12 选型 |
| `[ ]` | 01 | [入口约定、类型契约与不可变数据载体](python-learning/lessons/01_entry_types_dataclass.md) | `src/jc/__main__.py`、`cli.py`、`base.py`（数据载体） |
| `[ ]` | 02 | [实例状态、接口契约与资源释放](python-learning/lessons/02_class_protocol_finally.md) | `src/jc/core/driver/base.py`、`mock.py` |
| `[ ]` | 03 | [位运算、字节串与 `ctypes` 内存布局](python-learning/lessons/03_bytes_bits_ctypes.md) | `src/jc/core/driver/base.py`、`zlgcan.py` |
| `[ ]` | 04 | [命令行解析、包边界与单元测试](python-learning/lessons/04_cli_packaging_testing.md) | `pyproject.toml`、`cli.py`、`tests/test_driver_open.py` |
| `[ ]` | 验收 | 独立读懂并小改 `src/jc/`，在 Windows 空闲台架跑通 `jc open --mode zlg` | 驱动层全量 + 真机闭环 |

## 建议与待决定

- **当前主线**：遵循「知全而用简」原则，推进**阶段 1（Python 版 `jc`）**：先补足对现有 `src/jc/` 每一层的亲手掌控感（朴素写法 ↔ 高级特性对照 + 讲清/改参/排错三关），同时安排 Windows 空闲台架完成 01-B 真机验收。
- **后续阶段**：阶段 2 用 Python 版 `jc` 覆盖真实工作刚需（防呆、诊断、统一序列、流式 CSV → XLSX、可选传感器），阶段 3 再在 `exp/cpp` 分支重构为 C++ 版 `jc`（不再提前并行开 C++ 分支）。详见 [三阶段路线](ROADMAP.md#三阶段总路线2026-12-起)。
- **待决定**：实验 01-B 真机实测窗口安排。

## 按日记录

历史条目的日期依据仓库记录和提交日期（UTC+8）。现场操作的具体日期如果缺少证据，以记录日期为准。

### 2026-12-25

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
