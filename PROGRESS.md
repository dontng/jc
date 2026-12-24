# jc 进展记录

## 前情提要

截至 2026-12-24，实验 01-A 已记录 Windows 识别 USBCANFD-100U。实验 01-B 已有能执行打开、读取设备信息、关闭的 Python 程序，8 项离线测试通过，官方 x64 SDK 的结构体布局和 DLL 导出已核对；同时已补齐一套 6 阶直达 `exp01` 的可运行 Python 教学脚本。当前待办：按能力看板过完 01–06 阶看懂 `exp01`，并在空闲 Windows 台架取得真机输出。[实验过程和证据](experiments/01-device-open.md#形成过程)

## 能力看板（Python → `exp01` 直达）

每阶跑通脚本、完成底部「动手改一处」并能读懂对应 `exp01` 行段后，将 `[ ]` 改为 `[x]`。详见 [快速抵达地图](python-learning/README.md)。

| 状态 | 阶梯 | 主题 | 解锁 `exp01_device_open.py` |
|---|---|---|---|
| `[ ]` | 01 | `print`、变量/十六进制、`f-string`（`!r` / `02X`） | L26–32, L322, L338–346 |
| `[ ]` | 02 | `def`、`if`、位运算、`bytes` 解码与脱敏切片 | L89–109 |
| `[ ]` | 03 | `@dataclass(frozen=True)`、`None` 可选值 | L54–77, L111–121 |
| `[ ]` | 04 | `class` / `self`、`tuple` / `list`、`Protocol` 解耦 | L79–87, L124–180 |
| `[ ]` | 05 | `raise`、`try/except`、`try/finally` 释放句柄 | L221–281, L324–333 |
| `[ ]` | 06 | `ctypes.Structure` 对齐、`argparse`、`__main__` | L35–51, L182–219, L284–351 |
| `[ ]` | 验收 | 独立读懂并小改 `exp01`，在 Windows 空闲台架跑通 `--mode zlg` | 全文件 + 真机闭环 |

## 建议与待决定

- **当前主线**：沿上方 6 阶看板逐个运行并改代码，遇到哪一行发虚随时提问拆解；6 阶过完即可无缝进入实验 01-B 真机验收与后续实验 02。
- **待决定**：实验 01-B 真机实测窗口安排；以及 01-B 完成后何时在 `exp/cpp` 分支开启 C++ 对照实现。完整验收条件见 [当前任务](ROADMAP.md#当前任务)。

## 按日记录

历史条目的日期依据仓库记录和提交日期（UTC+8）。现场操作的具体日期如果缺少证据，以记录日期为准。

### 2026-12-24

- **SDK 核对**：对照官方 x64 包，确认设备信息结构体为 80 字节且字段偏移一致，静态确认 DLL 导出打开、读取和关闭三个接口。补强布局断言后，8 项离线测试通过。Windows 上的 DLL 加载和设备调用仍待验。[提交 `ae402e9`](https://github.com/dontng/jc/commit/ae402e9)
- **整理交接**：在实验页补齐从设备识别到 SDK 离线核对的过程，加入代码走读示例，并区分当前验收与后续候选。[提交 `070893a`](https://github.com/dontng/jc/commit/070893a)
- **进展入口**：建立本页，补录有证据的里程碑，写明对话开场与仓库记录的维护方式。[项目协作约定](AGENTS.md)
- **Python 入门起步**：建立 `python-learning/` 目录与一行 `hello.py` 热身。[提交 `e56045a`](https://github.com/dontng/jc/commit/e56045a)
- **Python 6 阶直达路线与能力看板**：按 `exp01_device_open.py` 实际语法反推出 6 个可运行教学脚本（`01` 到 `06`），并在本页建立轻量能力看板，替代单行 `hello.py` 断层。全部 6 个脚本及 8 项单测已在 Linux Python 3.12 跑通；维护者本地逐阶练习待勾选。[快速抵达地图](python-learning/README.md)

### 2026-12-23

- **设备识别**：记录 Windows 设备管理器出现 `USBCANFD-100U`，明确 COM3 属于另一个串口设备。此时证据覆盖系统识别，SDK 调用待验。[提交 `79f2f61`](https://github.com/dontng/jc/commit/79f2f61)
- **SDK 与首版程序**：整理类型号、调用顺序和依赖，交付 Python 的 Mock 与 DLL 两条路径。首版记录 7 项离线测试通过，设备打开、读取、关闭待真机运行。[SDK 笔记](https://github.com/dontng/jc/commit/ac95812) · [首版实现](https://github.com/dontng/jc/commit/771ab16)

### 2026-12-21

- **起步**：把关节控制链路拆成可验证的实验，先用现有 100U 验证设备识别与 SDK 打开，写出实验 01 的操作方案和验收目标。[初始讨论](notes/2026-12-21.md) · [实验方案提交](https://github.com/dontng/jc/commit/ad4946f)
