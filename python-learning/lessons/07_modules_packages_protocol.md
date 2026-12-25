# 第 07 章：模块、包、多文件工程与接口解耦

- **本章目标**：弄清 Python 如何查找并导入多文件模块、为什么需要 `__name__ == "__main__"` 和 `src/` 布局、`pyproject.toml` 与虚拟环境各自管什么，以及继承、`ABC`、`Protocol` 三种解耦方式的真实区别与选型理由。
- **对应工程源码**：[pyproject.toml](../../pyproject.toml)、[src/jc/](../../src/jc/)
- **配套可执行代码**：[07_modules_packages_protocol.py](07_modules_packages_protocol.py)

```bash
python python-learning/lessons/07_modules_packages_protocol.py
```

---

## 1. 模块（Module）与 `import` 的几种写法

在 Python 里，**每一个 `.py` 文件就是一个模块**。一个单文件既可以放函数、常量、类，也可以在底部放运行入口；当功能变多时，按职责拆成多个 `.py` 文件，用 `import` 互相调用：

```python
import math                      # 写法 1：导入整个模块，调用时必须写 math.sqrt(9)
from pathlib import Path         # 写法 2：只导入单个名字，直接使用 Path
import ctypes as ct              # 写法 3：起短别名（只建议用于约定俗成的别名）
```

对比与避坑：
- **写法 1 vs 写法 2**：标准库模块较大或函数名容易撞名（如 `open`、`time`、`path`）时，写 `import mod` 保留前缀最不容易混淆；名字本身很清晰且高频出现（如 `Path`、`dataclass`）时，用 `from ... import ...` 更干练。
- **不要写 `from xxx import *`**：它会把对方文件里的所有名字一股脑倒进当前文件，读者根本分不清某个函数来自哪里，还可能悄悄覆盖掉同名变量。
- **拆文件原则（按“变化原因”拆）**：在 [src/jc/](../../src/jc/) 中：
  - `zlgcan.py` 只随致远 DLL 和头文件变化；
  - `mock.py` 只管无硬件模拟场景；
  - `base.py` 存放两者共用的数据结构和“打开 → 读取 → 关闭”主流程；
  - `cli.py` 只管命令行参数解析和终端输出。
- **避免循环导入**：如果 `a.py` 导入 `b.py`，而 `b.py` 又反过来在顶层导入 `a.py`，会直接报 `ImportError`。依赖方向应保持单向：`cli.py -> base.py <- mock.py / zlgcan.py`。

---

## 2. `__name__ == "__main__"` 与 `SystemExit`

Python 解释器加载一个 `.py` 文件时，会**从第 1 行到最后一行顺序执行顶层代码**。这就带来一个矛盾：如果 `demo.py` 的底部直接写了一句 `main()`，那么别的文件一旦 `import demo`，就会把它的主程序也误启动起来。

为了区分“直接运行”还是“被别人导入”，解释器自动给每个模块设置内置变量 `__name__`：
- **直接运行**（`python demo.py` 或 `python -m jc`）：`__name__` 的值是 **`"__main__"`**；
- **被其他文件 `import`**：`__name__` 的值是**模块全名**（例如 `"jc.cli"`）。

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

- 为什么还要包一层 `raise SystemExit(...)`？因为操作系统约定命令行程序结束时返回一个**退出码**：`0` 表示成功，非 `0`（如 `1`、`2`）表示失败。如果只写 `main()`，即便 `main()` 返回 `1`，脚本进程本身仍会按 `0`（成功）退出；写 `raise SystemExit(main())` 才会把 `main()` 的返回值真正交给终端或自动化脚本。

---

## 3. 包（Package）、`pyproject.toml` 与虚拟环境

### 3.1 包、`__init__.py` 与 `__all__`
- 包含 `__init__.py` 的目录是一个**包**，允许用点号分层导入（例如 `from jc.core.driver import MockZlgBackend`）。
- `__init__.py` 就像这个包的“对外门面”：它决定哪些名字直接暴露给外部。写 `__all__ = ["MockZlgBackend", "OpenResult", ...]` 明确声明公开清单（同时告诉编辑器和 `from ... import *` 哪些是对外 API，哪些只是内部辅助）。

### 3.2 `pyproject.toml`：工程的身份证与构建清单
它声明了项目的全部元信息（对应 [pyproject.toml](../../pyproject.toml)）：
- `[project]`：项目名（`name = "jc"`）、版本（`version = "0.1.0"`）、最低 Python 版本（`requires-python = ">=3.10"`）；
- `[project.scripts]`：`jc = "jc.cli:main"`——安装后，在终端敲 `jc` 就等价于调用 `jc/cli.py` 里的 `main()` 函数。

### 3.3 虚拟环境（`venv`）与可编辑安装（`pip install -e .`）
- **为什么需要 `venv`？** 不同项目可能依赖不同版本的第三方库，全装在系统 Python 里迟早互相冲突。`python -m venv .venv` 会创建一个仅属于当前项目的独立环境目录。
- **什么是 `pip install -e .`？** `-e` 代表 **editable（可编辑安装）**：它不会把源码死板地拷贝到安装目录，而是放一个“指向 `src/jc/` 的快捷引用”。好处是：注册好了 `jc` 命令和导入路径，同时你每次修改 `src/jc/` 里的代码**立刻生效，不必重新安装**。

### 3.4 Python 去哪里找模块？（`sys.path`）
执行 `import foo` 时，Python 按顺序扫描 `sys.path` 这个列表里的目录（包括当前脚本目录、已安装的 `site-packages` 等）。如果仓库采用 `src/jc/` 布局且还没执行 `pip install -e .`，`src/` 默认不在 `sys.path` 中，直接跑 `python -m jc` 就会报 `ModuleNotFoundError: No module named 'jc'`。临时解决方法是设置环境变量 `PYTHONPATH=src`（PowerShell 为 `$env:PYTHONPATH="src"`）。

---

## 4. 惯用写法（Idiom）：用 `Protocol` 解耦主流程与硬件实现

在 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 中，主流程 `open_inspect_close(backend, ...)` 既要能跑无硬件的 `MockZlgBackend`，也要能跑真机的 `ZlgDllBackend`。

Python 里实现“统一接口、可替换实现”有三种常见方式，对比如下：

| 方式 | 做法 | 优点 | 代价 / 缺点 |
|---|---|---|---|
| 普通父类继承 | 定义基类 `BaseDriver`，子类都写 `class Mock(BaseDriver):` | 直观，可共享部分默认实现 | 子类必须显式绑定父类，跨模块或复用现成类时耦合偏重 |
| `abc.ABC` 抽象基类 | 继承 `ABC` 并用 `@abstractmethod` 强制子类实现方法 | 创建漏实现方法的子类时，**运行时立刻报错** | 仍需显式继承，测试替身也得先 `import` 并继承基类 |
| **`typing.Protocol`（`jc` 选用）** | 只写一份方法签名清单，不要求任何类继承它 | **结构化匹配（鸭子类型 + 类型检查）**：任何类只要有同名同参方法就能直接接入，测试替身极其轻量，零继承耦合 | **运行时不会自动拦住**漏写方法的类，靠 VS Code / 类型检查器提前提示，或运行调用到缺失方法时报错 |

`Protocol` 写法示例：

```python
from typing import Protocol

class CanDeviceBackend(Protocol):
    def open_device(self, device_type: int, device_index: int, reserved: int = 0) -> int: ...
    def close_device(self, handle: int) -> int: ...
```

- 末尾的 `...`（三个点，Python 的 `Ellipsis` 字面量）是“**此处仅声明方法签名，不写方法体**”的占位符（比写 `pass` 更简洁，常用于 `Protocol` 和 `.pyi` 存根文件）。
- **为什么 `jc` 现阶段选 `Protocol`？** 后端目前只有 `Mock` 和 `ZlgDll` 两个实现，没有任何需要靠继承复用的公共状态；主流程 `open_inspect_close()` 只是按顺序调用 `open_device`、`get_device_info`、`close_device`。用 `Protocol` 既写清了契约，又让写临时假设备测试只需一个 10 行的小类。

---

## 问与答（Q&A）

**问：为什么工程要把代码放在 `src/jc/` 而不是直接放根目录 `jc/`？**  
答：如果直接放根目录，在根目录跑测试时 Python 会优先导入当前目录的源码，可能掩盖“忘记把某个文件打包进安装包”或“导入路径配置错误”的真实问题。`src/` 布局能强制验证你真正安装的是那个包，这是 Python 打包规范推荐的做法。

**问：为什么 [07_modules_packages_protocol.py](07_modules_packages_protocol.py) 读取 `pyproject.toml` 时写了 `try: import tomllib except ModuleNotFoundError:`？**  
答：`tomllib` 是 Python **3.11** 才加入标准库的，而 `jc` 的 `pyproject.toml` 声明兼容 `>=3.10`。保留一个轻量回退，就能确保教学脚本在 Python 3.10 环境上同样不会直接崩掉（详见 [00_version_strategy.md](00_version_strategy.md)）。

---

## 动手练习

1. 运行 [07_modules_packages_protocol.py](07_modules_packages_protocol.py)，观察脚本如何读取 `pyproject.toml`、导入 `src/jc/` 并驱动两个无需继承关系的后端对象。
2. 在脚本中新增一个极简类 `AlwaysFailBackend`（`open_device` 返回 `0`，`close_device` 返回 `False`），直接传给 `run_once(AlwaysFailBackend())` 验证“只要方法名对得上即可接入”。
3. 在仓库根目录执行 `PYTHONPATH=src python -m jc open --mode mock --scenario ok`（PowerShell 先设 `$env:PYTHONPATH="src"`），沿着 `__main__.py -> cli.py -> base.py` 走读一遍完整调用链。
