# 第零讲（工具工作流）：VS Code + Python 通用快捷键与调试工作流

本讲用于补齐编写与阅读 [src/jc/](../../src/jc/) 时的编辑器手感：讲清 **为什么 VS Code 与 IntelliJ IDEA 的快捷输入哲学不同**，并整理一套 **零自定义规则、全行业通用、开箱即用** 的 VS Code + Python/Pylance 标准快捷键与调试流程。

前置要求：在 VS Code 中安装官方 **Python** 与 **Pylance** 扩展。

---

## 0. 为什么 IDEA 有连贯的 `new` / `.var` 快捷方式，而 VS Code 默认没有？

在 IntelliJ IDEA 中写 Java，敲 `new User().var` + `Tab` 即可展开 `User user = new User();`，敲 `.nn` / `.for` 可直接生成判空与循环（即 **Postfix Completion 后缀补全** 与 **Smart Type Completion**）。VS Code 默认不内置这类连贯快捷方式，原因有二：

1. **工具架构哲学不同（深度语义 IDE vs 轻内核协议编辑器）**：
   - **IntelliJ IDEA（JetBrains 体系）** 启动即构建整套项目语义树（PSI），在内存中精确掌握每个表达式的类型与继承关系，因此敢把语言专属的连贯补全做进内核，顺着从左到右的思维一次敲完。
   - **VS Code** 采用“极简通用内核 + LSP（语言服务器协议）外包”架构：本体不绑定单一语言，把语义分析交给 Pylance、clangd 等独立插件。为保持轻快与跨语言一致，它只提供最小公约数（补全、跳转、通用编辑），把重度快捷方式留给插件生态。
2. **语言样板密度不同（Java 逼出了 IDEA，Python 摩擦更小）**：
   - Java 左侧类型、右侧 `new`、修饰符与分号仪式感极强，没有 `.var` / `psvm` 写起来很痛；
   - Python 实例化本身就是 `dev = MockZlgBackend()`（无 `new`、无左侧强制类型、无分号），社区对后缀补全的刚需天然低于 Java。

**实际选择建议**：
- 若偏爱 IDEA 的开箱即用连贯手感，**PyCharm Community（免费）** 与将来写 C++ 时的 **CLion** 与 IDEA 同源，快捷键与 `.var` / `.if` / `.return` 后缀补全完全一致；
- 若主力用 **VS Code**（轻快、多语言统一、方便同时维护 Markdown / Python / C++），不建议编写私人 `python.json` 代码片段（换机/换 IDE 即失效），直接练熟下方的**行业通用标准操作**即可。若 IDEA 键位肌肉记忆较深，也可安装主流的 *IntelliJ IDEA Keybindings* 扩展沿用原有键位。

---

## 1. 零自定义、跨语言通用的高频快捷键（Windows）

### 1.1 光标与行操作（最减少碰鼠标）
| 快捷键 | 作用 | 说明 |
|---|---|---|
| `Ctrl + Enter` | 在当前行下方新开一行 | 无需先按 `End` 再回车 |
| `Ctrl + Shift + Enter` | 在当前行上方新开一行 | 补写变量定义或 `import` |
| `Shift + Alt + ↓`（或 `↑`） | 复制当前行到下方（或上方） | 连续声明相似字段（如 `hw_Version` / `fw_Version`） |
| `Alt + ↑ / ↓` | 整行或选中代码块上下移动 | 快速调整语句位置（如移入 `try:` 块） |
| `Ctrl + Shift + K` | 删除整行 | 无需先选中整行 |
| `Ctrl + D` | 选中当前词，再按一次多选下一个相同词 | 局部多光标同步修改 |
| `Ctrl + /` | 切换单行 / 多行注释 | 临时屏蔽某行验证行为 |

### 1.2 Pylance 开箱即用的智能补全与重构
| 操作 / 快捷键 | 作用 | 对照 IDEA 习惯 |
|---|---|---|
| 直接键入未导入类名并选 `Auto-import` | 在文件顶部自动补全 `from ... import ...`（如 `Path`、`dataclass`、`Protocol`） | 自动导包 |
| `Ctrl + .` | **Quick Fix**：一键补全缺失导入、将选中代码抽为函数/变量（Extract） | `Alt + Enter` |
| `Ctrl + Space` | 触发智能补全与类型提示 | 代码补全 |
| `Ctrl + Shift + Space` | 弹出当前函数调用的参数签名提示 | `Ctrl + P`（IDEA 参数提示） |
| `F2` | 语义重命名（全项目安全同步更新引用） | `Shift + F6` |

### 1.3 源码穿梭（阅读 `src/jc/` 核心）
| 快捷键 | 作用 |
|---|---|
| `Ctrl + P` | 按文件名片段快速切换文件（如输入 `zlg` 打开 `zlgcan.py`） |
| `Ctrl + Shift + O` | 列出并跳转到当前文件内的所有类 / 函数 |
| `Ctrl + T` | 全项目搜索类 / 函数符号（跨文件直达） |
| `F12`（或 `Ctrl + 左键`） | 跳转到定义处 |
| `Alt + ←` / `Alt + →` | 返回上一浏览位置 / 前进（配合 `F12` 使用） |
| `Shift + F12` | 查看符号在全项目中的所有引用 |

---

## 2. 断点调试与单元测试（开箱即用优先）

### 调试常用键
| 快捷键 | 作用 |
|---|---|
| `F9` | 在当前行设置 / 取消断点 |
| `F5` | 启动调试（在左侧 Variables 面板实时观察变量与句柄） |
| `F10` / `F11` | `F10` 单步跳过；`F11` 步入当前调用函数内部 |
| `` Ctrl + ` `` | 打开 / 收起集成终端（报错栈中的 `文件:行号` 可 `Ctrl + 点击` 跳转） |

### 方式一：内置 Testing 面板（零配置，推荐优先使用）
1. 点击左侧边栏**烧瓶图标（Testing）** → `Configure Python Tests` → 选择 **`unittest`** → 目录选 **`tests`** → 文件匹配选 `test_*.py`；
2. 打开 [tests/test_driver_open.py](../../tests/test_driver_open.py)，每个测试函数左侧会出现运行图标：
   - 左键点击：单独运行该测试；
   - 右键点击 → **Debug Test**：直接带断点单步调试（无需手写 `launch.json`）。

### 方式二（可选）：配置 `.vscode/launch.json` 调试 CLI 命令
需要直接调试 `python -m jc open ...` 命令行入口时，可在本地仓库根目录创建 `.vscode/launch.json`（`.vscode/` 已被 `.gitignore` 忽略，不会进入公开仓库）：

```json
{
  "version": "0.2.0",
  "configurations": [
    {
      "name": "jc: open (mock ok)",
      "type": "debugpy",
      "request": "launch",
      "module": "jc",
      "args": ["open", "--mode", "mock", "--scenario", "ok"],
      "env": { "PYTHONPATH": "${workspaceFolder}/src" },
      "console": "integratedTerminal"
    },
    {
      "name": "jc: open (mock info_fail)",
      "type": "debugpy",
      "request": "launch",
      "module": "jc",
      "args": ["open", "--mode", "mock", "--scenario", "info_fail"],
      "env": { "PYTHONPATH": "${workspaceFolder}/src" },
      "console": "integratedTerminal"
    }
  ]
}
```

---

## 动手验证

1. 打开 [src/jc/cli.py](../../src/jc/cli.py)，用 `Ctrl + P` 输入 `base` 切到 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)，再把光标放在 `open_inspect_close` 上按 `Shift + F12` 查看全项目调用点。
2. 在左侧 Testing 面板配好 `unittest` 后，在 `open_inspect_close` 的首行按 `F9` 打断点，右键 `test_info_fail_still_closes_handle` 选择 **Debug Test**，连续按 `F10` 观察控制流穿过 `try` 并进入 `finally` 完成句柄关闭。
