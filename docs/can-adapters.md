# CAN 盒及接口适配

![适配关系](../assets/can-adapters.svg)

| 型号 | CAN/CAN FD 通道 | 实物状态 |
|---|---:|---|
| USBCANFD-100U | 1 | 优先验证，完整型号待现场核对 |
| USBCANFD-200U | 2 | 计划适配，未验证 |
| USBCANFD-100U-mini | 1 | 计划适配，未验证 |

三个型号属于致远电子的 USBCANFD 系列。官方页面提供二次开发资料；具体 SDK 版本、设备类型常量、库兼容性、初始化及通道差异需要在实验 01 核对，不凭猜测写死。

建议的统一通信能力：打开、初始化、发送、接收、关闭，配置设备类型、索引、通道、通信模式、波特率。上层关节协议独立于适配器；换盒时原则上只修改适配层，但实际兼容需测试。

CAN 盒负责总线收发；模组协议决定什么数据代表读参数或控制动作。二者不可混淆。

官方资料：
- [系列产品与开发入口](https://www.zlg.cn/can/can/product/id/223.html)
- [100U/200U 用户手册](https://www.zlg.cn/data/upload/software/Can/USBCANFD-100U_200U_um_V.pdf)
- [100U-mini 用户手册](https://www.zlg.cn/data/upload/software/Can/USBCANFD-100U_mini.pdf)

图为自制概念示意，不是产品实拍。
