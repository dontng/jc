# 实验 01 · 识别并打开 CAN 盒

状态：待现场验证。实验对象：USBCANFD-100U（完整型号待核对）。

## 到底验证什么

1. Windows 设备识别：读取设备名称、状态及 InstanceId。此时只知道硬件存在。
2. SDK 打开：自己的程序成功打开设备，获得有效设备句柄，读取设备信息并关闭。这才是本实验的验收目标。
3. CAN 通道初始化、启动：下一阶段。
4. 真实报文收发、协议解析、运动控制：后续阶段。

设备句柄是 SDK 为这次打开操作提供的引用，不是 USB 设备标识、CAN 报文 ID 或电机节点 ID，也不是长期固定的值。

## 01-A：Windows 识别（只接 CAN 盒 USB，先与模组总线隔离）

打开 Windows PowerShell：

```powershell
Get-PnpDevice -PresentOnly |
    Where-Object { $_.FriendlyName -match 'USBCAN|ZLG|CANFD' } |
    Format-Table Status, Class, FriendlyName, InstanceId -AutoSize
```

若无匹配，且 CAN 盒未在工作中，隔离后用插拔前后比较：

```powershell
$before = @(Get-PnpDevice -PresentOnly | Select-Object -ExpandProperty InstanceId)
# 插上 CAN 盒 USB 后执行以下一行
Get-PnpDevice -PresentOnly | Where-Object { $_.InstanceId -notin $before }
```

注意：名称过滤无结果不等于无设备；插拔可能出现多个设备节点。记录状态、名称；实例 ID 中的设备序列等信息不提交公开仓库。

## 01-B：SDK 打开

从致远官方产品页取得和实物对应的 SDK、头文件、Python 示例及文档。已安装的 ZCANPRO 驱动可优先检查；并不保证安装目录自带完整 SDK。先关闭可能正在占用设备的 ZCANPRO/其他工具。

核对 Python 位数：
```powershell
python -c "import struct; print(struct.calcsize('P') * 8)"
```

如果 SDK 提供相应 API，按头文件和示例实现下列流程（概念伪代码，不可直接运行）：

```text
device_handle = OpenDevice(100U 对应设备类型, 设备索引, 保留参数)
检查是否为无效句柄
如果成功：
    读取 GetDeviceInf(device_handle) 并输出可公开的设备信息
    在 finally 中 CloseDevice(device_handle)
```

常见 ZCAN 接口名称为 ZCAN_OpenDevice、ZCAN_GetDeviceInf、ZCAN_CloseDevice。函数签名、设备常量、返回值、调用约定必须以本机所用 SDK 为准。不初始化 CAN 通道、不发送报文、不控制模组。

## 验收

- 插入：识别 → SDK 打开成功 → 读取信息 → 关闭成功。
- 未插入：程序明确报错，不把失败当成成功。
- 再次插入：能够重新打开。
- 用户能够区分设备标识和设备句柄，并解释每一步失败的含义。

## 当前缺失

设备铭牌、Windows 架构、SDK 版本及官方示例尚未现场确认。暂不生成猜测接口的可执行控制代码。

## 参考
- [ZLG 官方产品与开发资料](https://www.zlg.cn/can/can/product/id/223.html)
- [Microsoft Get-PnpDevice](https://learn.microsoft.com/powershell/module/pnpdevice/get-pnpdevice)
