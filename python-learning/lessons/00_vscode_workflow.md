# 第零讲：VS Code + Python 快捷输入、核心快捷键与调试配置

本讲用于补齐编写与阅读 [src/jc/](../../src/jc/) 时的编辑器手感：通过自定义代码片段（Snippets）实现类似 Java IDEA 中 `psvm` / `soutv` 的快捷输入，并配置一键 `F5` 断点调试。

前置要求：在 VS Code 中安装官方 **Python** 与 **Pylance** 扩展。

---

## 1. 自定义 Python 代码片段（对标 `psvm` / `soutv`）

操作路径：在 VS Code 中按 `Ctrl + Shift + P` → 输入 `Snippets: Configure Snippets` → 选择 **`python.json`**，粘贴以下配置并保存：

```json
{
  "JC Main Entrypoint": {
    "prefix": "jmain",
    "body": [
      "def main() -> int:",
      "    $1",
      "    return 0",
      "",
      "",
      "if __name__ == \"__main__\":",
      "    raise SystemExit(main())",
      "$0"
    ],
    "description": "生成标准 main() 入口与 SystemExit 退出码（对标 Java psvm）"
  },
  "Frozen Dataclass": {
    "prefix": "fdc",
    "body": [
      "@dataclass(frozen=True)",
      "class ${1:ModelName}:",
      "    ${2:field}: ${3:str}",
      "$0"
    ],
    "description": "生成不可变 dataclass"
  },
  "Try Finally Cleanup": {
    "prefix": "tryf",
    "body": [
      "try:",
      "    $1",
      "finally:",
      "    $2",
      "$0"
    ],
    "description": "生成资源必释放 try/finally 结构"
  },
  "Protocol Interface": {
    "prefix": "proto",
    "body": [
      "class ${1:BackendName}(Protocol):",
      "    def ${2:method}(self, ${3:arg}: ${4:int}) -> ${5:int}: ...",
      "$0"
    ],
    "description": "生成 Protocol 接口契约"
  },
  "Print Debug Variable": {
    "prefix": "pv",
    "body": [
      "print(f\"${1:var}={${1:var}!r}\")$0"
    ],
    "description": "快速打印变量名与值（对标 Java soutv）"
  }
}
```

使用方法：在 `.py` 文件中键入前缀（`jmain`、`fdc`、`tryf`、`proto`、`pv`）并按 `Tab` 展开，随后连续按 `Tab` 在 `$1` → `$2` → `$0` 占位符间跳转填写。

---

## 2. 高频快捷键（Windows）

### 编写与自动修正
| 快捷键 | 作用 | 对照 IDEA 习惯 |
|---|---|---|
| `Ctrl + .` | **Quick Fix**：一键补全缺失 `import` 或修复提示 | `Alt + Enter` |
| `Ctrl + Space` | 触发智能补全与类型提示 | 代码补全 |
| `F2` | 语义重命名（全项目同步修改引用） | `Shift + F6` |
| `Alt + ↑ / ↓` | 整行或选中块上下移动 | 行移动 |
| `Ctrl + /` | 切换单行 / 多行注释 | 行注释 |

### 源码阅读与跳转
| 快捷键 | 作用 |
|---|---|
| `F12`（或 `Ctrl + 左键`） | 跳转到类 / 函数定义处 |
| `Alt + ←` / `Alt + →` | 返回上一浏览位置 / 前进 |
| `Shift + F12` | 查看符号在全项目中的所有引用 |
| `Ctrl + P` | 按文件名片段快速切换文件（如输入 `zlg` 打开 `zlgcan.py`） |
| `Ctrl + Shift + O` | 跳转到当前文件内的类 / 函数符号 |

### 断点调试与终端
| 快捷键 | 作用 |
|---|---|
| `F9` | 在当前行设置 / 取消断点 |
| `F5` | 启动调试运行（在左侧 Variables 面板观察变量与句柄状态） |
| `F10` / `F11` | `F10` 单步跳过；`F11` 步入当前调用函数内部 |
| `` Ctrl + ` `` | 打开 / 收起集成终端（报错中的 `文件:行号` 可 `Ctrl + 点击` 跳转） |

---

## 3. 为 `jc` 配置一键 `F5` 调试

在本地仓库根目录新建 `.vscode/launch.json`（`.vscode/` 已被 `.gitignore` 忽略，不会进入公开仓库）：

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

## 动手验证

1. 在本地配好 `python.json` 后，新建临时文件键入 `jmain` + `Tab`，确认能一键展开入口模板。
2. 配好 `.vscode/launch.json` 后，打开 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)，在 `open_inspect_close` 的首行按 `F9` 打断点，按 `F5` 选择 `jc: open (mock info_fail)`，连续按 `F10` 观察控制流穿过 `try` 并进入 `finally` 完成句柄关闭。
