# 第零讲（文件惯例）：`#!/usr/bin/env python3` 与常见文件头背后的底层规则

打开现实项目里的 `.py` 文件，常会在最顶部看到几行看似“墨守陈规”的固定语句：

```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""模块功能简介。"""

from __future__ import annotations
```

它们不是玄学，也不是 Python 凭空发明的仪式，而是**操作系统接口（POSIX / Windows 启动器）、编辑器生态与语言演进标准（PEP）**叠加留下的契约。弄懂每一行控制什么，以后读任何开源仓库都能一眼看出哪些是必须遵守的硬规则、哪些是历史遗留。

---

## 1. `#!/usr/bin/env python3`（Shebang / 释伴行）

### 1.1 它是什么？控制什么？

文件**第 1 行、第 1 列**出现 `#!`（两个字节 `0x23 0x21`，读作 shebang / hash-bang）时，它**不是给 Python 解释器看的**，而是给**类 Unix 操作系统内核（Linux / macOS）**看的。

在 Linux / macOS 终端里，给脚本加上可执行权限（`chmod +x tool.py`）后，直接输入 `./tool.py`：
1. 操作系统内核调用 `execve()` 读取文件前两个字节，认出魔数 `#!`；
2. 内核读取这一行剩下的路径与参数，实际改去执行：
   ```bash
   /usr/bin/env python3 ./tool.py
   ```
3. 启动的 `python3` 解释器再从头读 `tool.py`——因为这一行以 `#` 开头，Python 直接把它当普通注释忽略掉。

**它控制的是：“当用户不显式敲 `python3`，而是把脚本本身当作独立命令直接运行时，由哪个解释器来接管执行。”**

### 1.2 为什么写 `#!/usr/bin/env python3`，而不是 `#!/usr/bin/python3`？

| 写法 | 含义 | 优点 | 缺点 |
|---|---|---|---|
| `#!/usr/bin/python3` | 写死绝对路径，强制调用系统自带的 Python | 不受 `$PATH` 影响，适合只依赖系统环境的运维脚本 | 换到 macOS（Homebrew 在 `/opt/homebrew/bin/python3`）或激活了项目虚拟环境 `.venv` 时，会找不到或选错 Python |
| `#!/usr/bin/env python3` | 先调用几乎所有 Unix 系统都位于 `/usr/bin/env` 的 `env` 程序，由它沿当前环境变量 `$PATH` 查找排在最前面的 `python3` | **自动跟随当前激活的虚拟环境（`.venv` / conda）**，跨 Linux / macOS 可移植性最好 | 如果某个极简容器里没有 `python3`（只有 `python`）会报错 |

### 1.3 Windows 上这行有用吗？

- 如果你在 Windows 终端敲 `python tool.py`，Python 同样只把它当作一行普通 `#` 注释，**完全不影响运行**。
- Windows 内核本身不识别 `#!`，**但 Python 官方在 Windows 上附带的启动器 `py.exe`（规范见 PEP 397）会专门解析第 1 行的 shebang**！例如写 `#!/usr/bin/env python3` 或 `#!/usr/bin/python3.12`，在 Windows 上用 `py tool.py` 运行时，`py.exe` 会据此自动挑出对应的 Python 版本或当前激活的虚拟环境。

### 1.4 背后更大的规则：POSIX 统一可执行文本协议

`#!` 根本不是 Python 专属语法，而是整个 Unix / POSIX 世界的通用约定：
- Shell 脚本写 `#!/bin/bash` 或 `#!/usr/bin/env sh`；
- Node.js 脚本写 `#!/usr/bin/env node`；
- awk / Perl / Ruby 脚本同理。

对操作系统来说，“二进制可执行文件（ELF / Mach-O）”和“带 `#!` 的纯文本脚本”在调用者眼里享有**完全一致的启动方式**——调用方只需执行 `./cmd`，不必关心它底层是用 C 编译的还是用 Python/Bash 写的。

---

## 2. `# -*- coding: utf-8 -*-`（文件编码声明，PEP 263）

在老项目或教材里常看到第 1 行或第 2 行写着：

```python
# -*- coding: utf-8 -*-
```

- **它控制什么？** 告诉 Python 词法分析器：这个 `.py` 源文件本身是用什么字符编码保存的（例如 UTF-8、GBK）。如果文件里有中文注释或中文字符串，解析器必须知道编码才能正确解码。
- **为什么长着怪异的 `-*- ... -*-`？** 这是借用了经典编辑器 **Emacs** 的文件局部变量标记格式（同样还有 Vim 的 `# vim: set fileencoding=utf-8 :`）。Python 通过 **PEP 263** 把正则 `coding[:=]\s*([-\w.]+)` 标准化，让编辑器和 Python 解释器共用同一行注释。
- **现代 Python 3 还需要写吗？** **不需要。** Python 2 时代默认源码编码是 ASCII，文件里只要出现一个汉字不写这行就会直接报 `SyntaxError`；而 **Python 3 从 3.0 起默认源码编码就是 UTF-8**。除非你的源文件刻意保存为非 UTF-8 编码，现代 Python 3 项目通常不再写这一行。

---

## 3. `from __future__ import annotations`（未来特性开关，PEP 563）

打开 [src/jc/cli.py](../../src/jc/cli.py) 或 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)，你会发现第 3 行都写着：

```python
from __future__ import annotations
```

- **它不是普通模块导入，而是编译器指令**：Python 用特殊的 `__future__` 机制，允许旧版本提前启用未来版本的语法或编译行为。
- **为什么必须写在文件最顶部**（前面只允许有注释和模块文档字符串）？因为它会改变解释器**编译整个文件**的方式，放晚了会直接报 `SyntaxError`。
- **它具体控制什么？** 让函数与类的类型标注（如 `def f(x: DeviceSummary | None) -> OpenResult:`）在定义时**先当作字符串延后求值**，而不是立刻执行。带来的直接好处有两个：
  1. 类内部可以引用还没定义完的类型（前向引用）；
  2. 降低不同 Python 3.x 次版本对新类型标注语法的运行期兼容风险。

---

## 4. 模块文档字符串（Docstring）与许可证头（SPDX）

```python
# SPDX-License-Identifier: MIT
"""驱动层通用接口、脱敏格式化与最小开/读/关流程。"""
```

- **模块文档字符串（PEP 257）**：文件顶部（在注释之后、所有 `import` 和代码之前）的第一段裸三引号字符串，会被 Python 自动挂到模块的 `__doc__` 属性上。VS Code 悬停提示、内置 `help(模块)` 和自动化文档工具都会直接读取它。
- **SPDX 许可证头**：开源与工业代码库广泛采用的机器可读版权标识（如 `SPDX-License-Identifier: MIT` 或 `Apache-2.0`），用一行统一格式替代过去贴在每个文件开头二三十行的大段法律声明，方便合规扫描工具自动识别。

---

## 5. 底部惯例与现代工程替代：`pyproject.toml`

顶部 `#!` 往往和文件底部这两行成对出现：

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

这同样对应一套**跨语言的操作系统契约**：
- 任何命令行进程退出时都要向父进程（Shell / 批处理 / CI）交回一个整数**退出码**：`0` 代表成功，非 `0` 代表失败；
- 正常输出走标准输出（`stdout`），错误诊断可走标准错误（`stderr`）。

### 为什么 `src/jc/` 里的 `.py` 文件顶部没有写 `#!/usr/bin/env python3`？

因为现代可打包 Python 工程有更规范的做法：
1. **库模块（如 `src/jc/core/driver/base.py`、`mock.py`、`zlgcan.py`）**本来就不是用来直接当命令执行的，给它们加 `#!` 反而会误导读者；
2. **命令行入口（`jc`）**写在 [pyproject.toml](../../pyproject.toml) 的 `[project.scripts]` 里：
   ```toml
   [project.scripts]
   jc = "jc.cli:main"
   ```
   执行 `pip install -e .` 时，打包工具会**按当前操作系统自动生成原生入口**——在 Windows 上生成 `jc.exe`，在 Linux / macOS 上生成带正确虚拟环境路径 `#!` 的可执行脚本，比手工维护每份文件的 shebang 更可靠。

---

## 6. 总览速查：`jc` 项目的取舍清单

| 文件头/尾写法 | 背后的标准 | `jc` 工程文件 (`src/jc/`) | 独立单文件小脚本（Linux/macOS 直接 `./run.py`） |
|---|---|---|---|
| `#!/usr/bin/env python3` | POSIX `execve` / PEP 397 | **不写**（由 `pyproject.toml` 生成入口） | **需要时写在第 1 行**并配合 `chmod +x` |
| `# -*- coding: utf-8 -*-` | PEP 263 / Emacs 约定 | **不写**（Python 3 默认 UTF-8） | **不写**（除非特殊非 UTF-8 文件） |
| `"""模块说明"""` | PEP 257 | **必写**（放在顶部第一条语句） | **建议写**（一行说明用途与运行命令） |
| `from __future__ import annotations` | PEP 563 | **统一写**（保持类型标注兼容稳健） | 按需写 |
| `if __name__ == "__main__": raise SystemExit(main())` | POSIX 退出码 / PEP 338 | **仅入口文件写**（`cli.py`、`__main__.py`） | **建议写**（防止被 `import` 时误启动） |
