# jc 进展记录

## 前情提要

截至 2026-12-24，实验 01-A 已记录 Windows 识别 USBCANFD-100U。实验 01-B 已有能执行打开、读取设备信息、关闭的 Python 程序，8 项离线测试通过，官方 x64 SDK 的结构体布局和 DLL 导出已核对。当前卡在 Windows 真机调用，待确认空闲台架并取得实际输出。[实验过程和证据](experiments/01-device-open.md#形成过程)

## 建议与待决定

本轮选定的是 [Python 入门](python-learning/README.md)，先亲手输入一行 `print`、运行并改文字，观察输出。维护者的本地练习结果待记录。

实验 01-B 的实测安排留待维护者决定。完整验收条件见[当前任务](ROADMAP.md#当前任务)。

## 按日记录

历史条目的日期依据仓库记录和提交日期（UTC+8）。现场操作的具体日期如果缺少证据，以记录日期为准。

### 2026-12-24

- **SDK 核对**：对照官方 x64 包，确认设备信息结构体为 80 字节且字段偏移一致，静态确认 DLL 导出打开、读取和关闭三个接口。补强布局断言后，8 项离线测试通过。Windows 上的 DLL 加载和设备调用仍待验。[提交 `ae402e9`](https://github.com/dontng/jc/commit/ae402e9)
- **整理交接**：在实验页补齐从设备识别到 SDK 离线核对的过程，加入代码走读示例，并区分当前验收与后续候选。[提交 `070893a`](https://github.com/dontng/jc/commit/070893a)
- **进展入口**：建立本页，补录有证据的里程碑，写明对话开场与仓库记录的维护方式。[项目协作约定](AGENTS.md)
- **Python 入门**：建立独立学习目录，准备一行打印练习和观察记录。示例已在 Cloud 运行，学习者的本地练习待做。[第一课](python-learning/README.md)

### 2026-12-23

- **设备识别**：记录 Windows 设备管理器出现 `USBCANFD-100U`，明确 COM3 属于另一个串口设备。此时证据覆盖系统识别，SDK 调用待验。[提交 `79f2f61`](https://github.com/dontng/jc/commit/79f2f61)
- **SDK 与首版程序**：整理类型号、调用顺序和依赖，交付 Python 的 Mock 与 DLL 两条路径。首版记录 7 项离线测试通过，设备打开、读取、关闭待真机运行。[SDK 笔记](https://github.com/dontng/jc/commit/ac95812) · [首版实现](https://github.com/dontng/jc/commit/771ab16)

### 2026-12-21

- **起步**：把关节控制链路拆成可验证的实验，先用现有 100U 验证设备识别与 SDK 打开，写出实验 01 的操作方案和验收目标。[初始讨论](notes/2026-12-21.md) · [实验方案提交](https://github.com/dontng/jc/commit/ad4946f)
