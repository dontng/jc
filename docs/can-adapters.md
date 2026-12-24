# CAN 盒及接口适配

<img src="../assets/can-adapters.svg" alt="适配关系" width="520" />

| 型号 | CAN/CAN FD 通道 | 类型号（手册 V1.21） | 实物状态 |
|---|---:|---:|---|
| USBCANFD-100U | 1 | 42 | Windows 已识别，SDK 真机待验 |
| USBCANFD-200U | 2 | 41 | 计划适配，未验证 |
| USBCANFD-100U-mini（USBCANFD-MINI） | 1 | 43 | 计划适配，未验证 |

三个型号同属致远电子 USBCANFD 系列（接口手册 V1.21 第 3.3.1 节），且均在合并接收支持列表（附录 2）中。上表类型号已对照 V1.21 手册附录 1，实际调用仍以本机 `zlgcan.h` 为准。

## ZLGCAN SDK 关键要点（手册 V1.21 核对，真机待验）

- **部署与运行库**：`zlgcan.dll` 与 `kerneldlls/` 须置于同级目录（缺失 `kerneldlls` 报 `0x2000`）；DLL 位数须与调用进程架构一致（x64 进程使用 `zlgcan_x64`）；依赖 Visual C++ 2008 运行库。
- **属性接口**：优先使用 `ZCAN_SetValue` / `ZCAN_GetValue`，不再使用旧式 `GetIProperty` / `ReleaseIProperty`。
- **调用顺序**（USBCANFD 系列顺序严格）：
  1. `ZCAN_OpenDevice(type, index, 0)`（同一设备只能打开一次）
  2. `ZCAN_InitCAN` **之前**：设置 `n/canfd_standard`（默认 `0` = ISO）、`n/canfd_abit_baud_rate`、`n/canfd_dbit_baud_rate`
  3. `ZCAN_InitCAN(dev, ch, &cfg)`（`can_type = 1`；只读验证可用 `canfd.mode = 1` 只听模式）
  4. `ZCAN_InitCAN` **之后**：按需设置内置 120Ω 终端电阻或滤波
  5. `ZCAN_StartCAN` **之前**：按需开启合并接收 `0/set_device_recv_merge = "1"` 或重试策略
  6. `ZCAN_StartCAN(ch_handle)` → 收发 → 退出时必调 `ZCAN_CloseDevice(dev)`
- **已知注意点**：
  - 内置终端电阻属性路径为官方原拼写 `n/initenal_resistance`（不要改写为 `internal_resistance`）。
  - USBCANFD 会忽略 `ZCAN_InitCAN` 中的 `acc_code`/`acc_mask`（默认全收）；需要滤波时在 `InitCAN` 后通过 `n/filter_mode`、`n/filter_start`、`n/filter_end` 配合 `n/filter_ack` 生效。
  - 开启合并接收后只能使用 `ZCAN_ReceiveData`，不可与 `ZCAN_Receive` / `ZCAN_ReceiveFD` 混用。
  - `ZCAN_CHANNEL_INIT_CONFIG` 为联合体，配置 CAN FD 时应操作 `canfd` 分支字段（而非手册个别示例中的 `can.mode`）。

## 通信层边界

建议的统一通信能力：打开、初始化、发送、接收、关闭，配置设备类型、索引、通道、通信模式、波特率。上层关节协议独立于适配器；换盒时原则上只修改适配层，但实际兼容需测试。

CAN 盒负责总线收发；模组协议决定什么数据代表读参数或控制动作。二者不可混淆。

官方资料：
- [系列产品与开发入口](https://www.zlg.cn/can/can/product/id/223.html)
- [100U/200U 用户手册](https://www.zlg.cn/data/upload/software/Can/USBCANFD-100U_200U_um_V.pdf)
- [100U-mini 用户手册](https://www.zlg.cn/data/upload/software/Can/USBCANFD-100U_mini.pdf)

图为自制概念示意，不是产品实拍。
