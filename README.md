# joint control

关节模组控制与上位机开发。先跑通设备连接、CAN 报文收发和参数读取，再验证运动控制与状态反馈，最后接入上位机界面。

```text
[控制程序] ──> [SDK / DLL] ──> [USB-CANFD 盒] ──> [CAN/CAN FD 总线] ──> [驱动器] ──> [关节模组]
    ▲                                                                                      │
    └────────────────────────────── 状态反馈（位置 / 速度 / 扭矩）──────────────────────────┘
```

## 当前实验

[实验 01 · 识别并打开 CAN 盒](experiments/01-device-open.md)

Windows 已识别 USBCANFD-100U，Python Mock 测试已通过；下一步验证 SDK 在真机上的打开、读取与关闭。后续适配 200U 和 100U-mini。

## 开发记录

- [架构与隔离边界](docs/architecture.md)
- [上位机设计目标 · 状态机与避坑清单](docs/host-design.md)
- [Python 从零练习](python-learning/README.md)
- [关节模组、台架与数据验真（`joint-learning/`）](joint-learning/README.md)
- [进展记录 · 前情提要、建议和按日回顾](PROGRESS.md)
- [实验路线](ROADMAP.md)
- [CAN 盒适配](docs/can-adapters.md)
- [初始讨论](notes/2026-12-21.md)
- [开发约定](AGENTS.md)
