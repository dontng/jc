# 实验 01 · 识别并打开 CAN 盒

状态：Windows 设备识别已完成，SDK 打开、读取和关闭待真机验证。实验对象：ZLG USBCANFD-100U。

## 形成过程

| 步骤 | 当时解决的问题和操作 | 结果及证据 |
|---|---|---|
| 初始讨论 | 从现有 100U 开始，把整条关节控制链路拆成可验证的实验。 | [初始笔记](../notes/2026-12-21.md)留下设备、通信和界面的方向。 |
| 制定实验 01 | 把操作系统识别和程序通过 SDK 打开设备拆为两项，先建立验收标准。 | [最早的实验方案](https://github.com/dontng/jc/commit/ad4946f)。其中 PowerShell 查询和插拔比较是备选操作，现场记录见下一项。 |
| 01-A 现场识别 | 在 Win11 设备管理器查看设备列表及属性。 | 记录显示有独立的 `USBCANFD-100U` 条目，并厘清了 COM3 的用途。[现场记录提交](https://github.com/dontng/jc/commit/79f2f61)。 |
| 01-B 接口核对 | 查官方 SDK 目录、头文件和 V1.21 手册，确定类型号、函数及设备占用条件。 | 100U 类型号为 42，单台设备用索引 0，打开后需要关闭。[接口核对记录](https://github.com/dontng/jc/commit/79f2f61)和[补充笔记](https://github.com/dontng/jc/commit/ac95812)。 |
| Python 最小实现 | 用同一条开、读、关流程接入 Mock 和 DLL 后端，先演练成功和失败。 | 首版记录了 7 项离线测试通过。DLL 调用路径已写入，真机运行待验证。[实现提交](https://github.com/dontng/jc/commit/771ab16)。 |
| x64 SDK 离线核对 | 用官方头文件核对结构体布局，检查 DLL 导出，把布局测试从允许 79 或 80 字节收紧到逐字段核对。 | 8 项离线测试通过。静态检查覆盖结构体和导出符号，Windows 加载及 100U 调用仍待验收。[核对提交](https://github.com/dontng/jc/commit/ae402e9)。 |

## 到底验证什么

1. Windows 设备识别：观察设备管理器中的名称，确认系统识别出了 CAN 盒。
2. SDK 打开：自己的程序成功打开设备，获得有效设备句柄，读取设备信息并关闭。这才是本实验的验收目标。
3. CAN 通道初始化、启动：下一阶段。
4. 真实报文收发、协议解析、运动控制：后续阶段。

设备句柄是 SDK 为这次打开操作提供的引用，不是 USB 设备标识、CAN 报文 ID 或电机节点 ID，也不是长期固定的值。

## 01-A：Windows 设备识别（已完成）

路径：右键 Win11「开始」→「设备管理器」→ 展开「通用串行总线设备」。已看到 `USBCANFD-100U` 条目。期间只查看了设备列表和属性，没有打开设备或操作现有测试。

「端口（COM 和 LPT）」里看到的 `USB Serial Port (COM3)` 使用 FTDI 虚拟串口驱动。CAN 盒有独立的 `USBCANFD-100U` 条目，COM3 的 `9600` 串口设置与本实验无关。

## 01-B：SDK 打开（Python 模拟路径已验，真机待验）

- 已检查 [官方 CAN_lib.zip](https://www.zlg.cn/data/upload/software/Can/CAN_lib.zip) 中的两套 Windows DLL。使用 x64 进程时，对应 `zlgcan_x64` 里的 `zlgcan.dll` 和同套 `kerneldlls`。
- 核对官方 `zlgcan.h` 和 V1.21 手册第 37–38、132 页。类型 `42` 对应 100U。只有一台 100U 的实验环境用索引 `0`。第三个参数是保留值，示例传 `0`。索引不是设备序列号，也不是 CAN 通道号。
- 当前测试只查看既有输出。手册说明同一设备只能打开一次，真机实验安排在当前测试结束并释放设备后，或使用空闲的独立台架。
- 最小实现：[src/jc/core/driver/](../src/jc/core/driver/)（`zlgcan.py`、`base.py`、`mock.py`）与 [src/jc/cli.py](../src/jc/cli.py)，单元测试：[tests/test_driver_open.py](../tests/test_driver_open.py)。

### x64 SDK 离线核对

在 Linux x64 上用 C++ 编译官方包的 `zlgcan_x64/zlgcan.h`，读取 `ZCAN_DEVICE_INFO` 的大小、对齐和字段偏移，并与 Python `ctypes` 对照。两侧均为 80 字节，对齐为 2，字段偏移按声明顺序为 `0, 2, 4, 6, 8, 10, 11, 31, 72`。`str_hw_Type` 占用偏移 31–70，偏移 71 用于填充，`reserved` 从 72 开始。已静态确认官方 x64 DLL 导出下表的三个函数，Windows DLL 加载及设备调用待真机验证。

| 实验步骤 | 观察的返回值 | 如何定位 |
|---|---|---|
| 加载 SDK | DLL 和依赖成功加载 | 若失败，先确认进程架构、DLL 位数和依赖路径 |
| `ZCAN_OpenDevice(42, 0, 0)` | 返回有效句柄，`0` 表示失败 | 检查设备类型、索引、设备连接和占用情况 |
| `ZCAN_GetDeviceInf` | 返回 `STATUS_OK`（`1`），输出设备报告的型号、通道数 | 区分读取失败和打开失败。公开记录省略序列号 |
| `ZCAN_CloseDevice` | 返回 `STATUS_OK` | 打开成功以后，即使读取失败也要调用关闭 |

这一步到关闭设备为止，CAN 通道配置和报文收发留到后续实验。

### 沿程序走一遍

从入口 [src/jc/cli.py](../src/jc/cli.py) 的 `main()` 读起，它解析 `jc open` 子命令、选择后端并打印最终结果。两个后端共用 [src/jc/core/driver/base.py](../src/jc/core/driver/base.py) 里的 `open_inspect_close()`，由它打开设备、检查句柄、读取并整理信息，然后在 `finally` 里尝试关闭。使用 `--mode zlg` 时，[src/jc/core/driver/zlgcan.py](../src/jc/core/driver/zlgcan.py) 中的 `ZlgDllBackend` 负责加载 DLL 和声明三个函数的参数与返回类型。

- 用 `--mode mock --scenario ok` 看型号、通道数及最终的 `[OK][done]`。
- 把场景改成 `--scenario info_fail`，观察 `[FAIL][get_info]` 和关闭状态 `STATUS_OK`。这能看到读取失败时也会尝试关闭。
- 恢复 `--scenario ok`，加上 `--device-index 1`。Mock 只模拟索引 0 的一台设备，所以会停在 `[FAIL][open]`。回到代码确认，此时尚未获得句柄，流程直接返回。

### 运行与验证命令

无真机演练（已通过 8 项 `unittest` 校验；可先 `pip install -e .` 后直接用 `jc open`，或如下临时指定 `PYTHONPATH=src`）：

```bash
python -m unittest discover -s tests -v
PYTHONPATH=src python -m jc open --mode mock --scenario ok
PYTHONPATH=src python -m jc open --mode mock --scenario open_fail
PYTHONPATH=src python -m jc open --mode mock --scenario info_fail
```

Windows PowerShell 空闲真机验证（待现场执行，需确保 `zlgcan.dll` 与 `kerneldlls/` 同目录且位数与 Python 一致）：

先运行上述单元测试，再运行下面的命令并核对终端首行包含 `platform=win32 python_bits=64 struct_size=80`。

```powershell
$env:PYTHONPATH="src"
python -m jc open --mode zlg --dll "<path-to>\zlgcan_x64\zlgcan.dll" --device-type 42 --device-index 0
```

## 验收

- 插入：识别 → SDK 打开成功 → 读取信息 → 关闭成功。
- 未插入：程序明确报错，不把失败当成成功。
- 再次插入：能够重新打开。
- 用户能够区分设备标识和设备句柄，并解释每一步失败的含义。

## 当前缺失

待记录真机调用所用的 SDK 版本、`[env]` 行，以及插入、拔出、重新插入三次运行的最终状态和退出码（PowerShell 中紧接命令查看 `$LASTEXITCODE`）。公开记录保留设备型号和通道数，省略序列号。

## 参考
- [ZLG USB 接口 CAN 卡资料下载](https://www.zlg.cn/can/down/down/id/22.html)
- [ZLGCAN 上位机二次开发库与 Demo](https://manual.zlg.cn/web/#/152?page_id=5332)
