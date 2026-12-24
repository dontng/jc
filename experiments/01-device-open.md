# 实验 01 · 识别并打开 CAN 盒

状态：Windows 设备识别已完成，SDK 打开、读取和关闭待真机验证。实验对象：ZLG USBCANFD-100U。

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
- 最小实现：[python/exp01_device_open.py](../python/exp01_device_open.py)，单元测试：[tests/test_exp01_device_open.py](../tests/test_exp01_device_open.py)。

### x64 SDK 离线核对

在 Linux x64 上用 C++ 编译官方包的 `zlgcan_x64/zlgcan.h`，读取 `ZCAN_DEVICE_INFO` 的大小、对齐和字段偏移，并与 Python `ctypes` 对照。两侧均为 80 字节，对齐为 2，字段偏移按声明顺序为 `0, 2, 4, 6, 8, 10, 11, 31, 72`。`str_hw_Type` 占用偏移 31–70，偏移 71 用于填充，`reserved` 从 72 开始。已静态确认官方 x64 DLL 导出下表的三个函数，Windows DLL 加载及设备调用待真机验证。

| 实验步骤 | 观察的返回值 | 如何定位 |
|---|---|---|
| 加载 SDK | DLL 和依赖成功加载 | 若失败，先确认进程架构、DLL 位数和依赖路径 |
| `ZCAN_OpenDevice(42, 0, 0)` | 返回有效句柄，`0` 表示失败 | 检查设备类型、索引、设备连接和占用情况 |
| `ZCAN_GetDeviceInf` | 返回 `STATUS_OK`（`1`），输出设备报告的型号、通道数 | 区分读取失败和打开失败。公开记录省略序列号 |
| `ZCAN_CloseDevice` | 返回 `STATUS_OK` | 打开成功以后，即使读取失败也要调用关闭 |

这一步到关闭设备为止，CAN 通道配置和报文收发留到后续实验。

### 运行与验证命令

无真机演练（已通过 8 项 `unittest` 校验）：

```bash
python -m unittest discover -s tests -v
python python/exp01_device_open.py --mode mock --scenario ok
python python/exp01_device_open.py --mode mock --scenario open_fail
python python/exp01_device_open.py --mode mock --scenario info_fail
```

Windows 空闲真机验证（待现场执行，需确保 `zlgcan.dll` 与 `kerneldlls/` 同目录且位数与 Python 一致）：

先运行上述单元测试，再运行下面的命令并核对终端首行包含 `platform=win32 python_bits=64 struct_size=80`。

```powershell
python python/exp01_device_open.py --mode zlg --dll "<path-to>\zlgcan_x64\zlgcan.dll" --device-type 42 --device-index 0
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
