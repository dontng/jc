# JC · Joint Control

关节模组控制与上位机开发的独立实践项目。

## 当前目标

从零建立软件到真实关节模组的控制链路，最终能够独立理解、调试和修改它。首个验收点：通过自编程序，让真实关节模组在经过确认的试验条件下运动、停止并读取状态。

![控制链路](assets/control-chain.svg)

## 项目入口

- [当前任务与阶段路线](ROADMAP.md)
- [项目约定与 AI 协作方式](AGENTS.md)
- [2026-12-21 初始讨论整理](notes/2026-12-21.md)
- [CAN 盒适配](docs/can-adapters.md)

## 当前状态

Windows 设备管理器已识别 ZLG USBCANFD-100U，下一步验证自编程序能否通过 SDK 打开、读取设备信息并关闭。见[实验 01](experiments/01-device-open.md)。200U 与 100U-mini 为计划适配对象。

