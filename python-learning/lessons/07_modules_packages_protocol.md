# 第 07 章：模块、包、多文件工程与接口解耦

- **本章目标**：理解 Python 如何把代码拆到多个文件和目录、`if __name__ == "__main__":` 的意义、`pyproject.toml` 如何管理整个工程，以及 `Protocol` 如何让模拟与真机共用同一套主流程。
- **对应工程源码**：[pyproject.toml](../../pyproject.toml)、[src/jc/](../../src/jc/)
- **配套可执行代码**：[07_modules_packages_protocol.py](07_modules_packages_protocol.py)

```bash
python python-learning/lessons/07_modules_packages_protocol.py
```

---

## 1. 模块（Module）与 `import`

在 Python 中，**每一个 `.py` 文件就是一个模块**。一个文件里可以同时放常量、函数、多个类以及底部的运行入口；当程序变大时，按职责拆成多个 `.py` 文件，再用 `import` 互相调用：

```python
import math                     # 导入整个标准库模块，使用时写 math.sqrt(9)
from pathlib import Path        # 只从 pathlib 模块导入 Path，直接使用 Path
```

拆文件的原则很简单：**变化原因不同的代码分开放**。所以在 [src/jc/](../../src/jc/) 里：
- `zlgcan.py` 只管致远 DLL 与结构体；
- `mock.py` 只管无硬件模拟；
- `base.py` 管两者共用的数据结构与打开-读取-关闭流程；
- `cli.py` 只管命令行参数和终端打印。

---

## 2. 为什么脚本底部常写 `if __name__ == "__main__":`

Python 从第 1 行到最后一行顺序执行文件。如果一个文件既想自己直接运行（`python demo.py`），又想被别的文件 `import` 复用里面的函数，就必须区分这两种情况。

解释器会自动设置内置变量 `__name__`：
- **直接运行**该文件时，`__name__` 的值是 `"__main__"`；
- **被其他文件 `import`** 时，`__name__` 是模块名（例如 `"jc.cli"`）。

因此把启动代码放进 `if __name__ == "__main__":` 中，就能做到“被 `import` 时静悄悄只提供函数，直接运行时才启动主程序”；配合 `raise SystemExit(main())`，还能把退出码（`0` 成功、非 `0` 失败）交还给操作系统。

---

## 3. 包（Package）、`pyproject.toml` 与虚拟环境

- **包（Package）**：包含 `__init__.py` 的文件夹就是一个包，允许用点号分层导入（如 `from jc.core.driver import MockZlgBackend`）。`__init__.py` 可以用 `__all__` 列出对外公开的名字。
- **`pyproject.toml`**：Python 工程的“身份证与打包清单”（类似于其他语言里的项目配置文件），声明项目名称、版本、最低 Python 版本（`requires-python = ">=3.10"`）以及安装后的命令行入口（`jc = "jc.cli:main"`）。
- **虚拟环境（`venv`）**：给每个项目建一个独立的 Python 环境（例如 `.venv/`），避免不同项目安装的第三方库版本打架。在仓库根目录运行 `pip install -e .` 后，就能在终端直接输入 `jc open --mode mock` 运行，且修改源码立刻生效。

---

## 4. 惯用写法（Idiom）：用 `Protocol` 解耦主流程与硬件实现

在 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 中，主流程 `open_inspect_close(backend, ...)` 需要同时支持模拟后端 `MockZlgBackend` 和真机后端 `ZlgDllBackend`。

Python 标准库 `typing.Protocol` 允许只写一份**方法清单（接口契约）**：

```python
from typing import Protocol

class CanDeviceBackend(Protocol):
    def open_device(self, device_type: int, device_index: int, reserved: int = 0) -> int: ...
    def close_device(self, handle: int) -> int: ...
```

任何类只要实现了同名、同参数的方法，**不需要显式继承任何父类**，就可以直接传给主流程函数。这样既省去了僵硬的继承层级，又让无硬件测试与真机驱动可以随时互换。

---

## 问与答（Q&A）

**问：为什么 `jc` 要把代码放在 `src/jc/` 而不是直接放在根目录 `jc/`？**  
答：如果直接放在根目录，在根目录运行测试时 Python 会优先导入当前目录的源码，可能掩盖“打包安装后漏文件或导入路径错误”的问题。`src/` 布局是 Python 官方推荐的工程做法。

**问：为什么不装包直接跑 `python -m jc` 会报 `ModuleNotFoundError`？**  
答：因为 Python 默认按 `sys.path` 列表找包，而 `src/` 默认不在其中。要么先执行一次 `pip install -e .`，要么临时指定 `PYTHONPATH=src`（PowerShell 为 `$env:PYTHONPATH="src"`）。

---

## 动手练习

1. 运行 [07_modules_packages_protocol.py](07_modules_packages_protocol.py)，观察脚本如何读取仓库的 `pyproject.toml`、导入 `src/jc/` 包，并用同一个函数驱动两个不同的后端对象。
2. 在脚本里再写一个极简类 `AlwaysFailBackend`（`open_device` 返回 `0`，`close_device` 返回 `False`），直接传给 `run_once(AlwaysFailBackend())` 验证无需继承即可接入。
3. 在仓库根目录执行 `PYTHONPATH=src python -m jc open --mode mock --scenario ok`（PowerShell 先设 `$env:PYTHONPATH="src"`），确认你能沿着 `__main__.py -> cli.py -> base.py` 说清整条调用链。
