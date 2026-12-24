# 架构与隔离边界

`jc` 将**通用上位机软件主体**、**本地私有业务配置**与**实验/学习记录**分为三层，确保可公开、可组装、可打包。

```text
jc/
├── pyproject.toml              # 工程与打包入口（定义包 jc 与 CLI 命令）
├── src/jc/                     # 【门内】通用上位机软件（100% 公开、可复用、可打包）
│   ├── core/                   # 无界面内核：不依赖 UI 框架
│   │   └── driver/             # CAN 盒驱动层（base / mock / zlgcan）
│   │                           # 后续按实验长出：codec / sched / export
│   └── cli.py                  # 命令行入口（后续旁边再长出 ui/）
├── private_adapters/           # 【隔离区】私有业务协议/配置/hooks/DLL（.gitignore 永久忽略）
├── tests/                      # 无硬件自动化单元测试
└── (门外) docs/ experiments/ notes/ python-learning/ PROGRESS.md ROADMAP.md
```

## 三条核心约束

1. **单向依赖**：外层（`cli.py` 与未来的 `ui/`）依赖 `core/`；`core/` 不依赖界面框架，也不硬编码任何具体厂商的私有控制报文。
2. **业务隔离**：真实设备的私有报文表、缩放系数、错误码字典和厂商 DLL 仅放在本地 `private_adapters/`（已被 `.gitignore` 忽略），运行时通过外部路径挂载，永不进入公开仓库。
3. **按实验演进**：不提前创建未验证的空壳目录；每跑通一个实验切片，再把对应模块长进 `src/jc/`。
