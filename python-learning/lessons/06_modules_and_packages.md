# 第六讲：多文件模块组织与工程管理（Java Maven ↔ Python `pyproject.toml`）

- **对应工程源码**：[pyproject.toml](../../pyproject.toml)、[src/jc/](../../src/jc/)、[docs/architecture.md](../../docs/architecture.md)
- **配套可执行代码**：[06_modules_and_packages.py](06_modules_and_packages.py)

```bash
python python-learning/lessons/06_modules_and_packages.py
```

---

## 1. 为什么 Python 可以把类与 `main` 放进同文件，而 Java 强制拆多文件？

- **Java 的强制规则**：一个 `.java` 源文件最多只能有一个 `public class`，且**文件名必须与该类名严格一致**；程序入口 `main()` 又必须位于某个类中。因此即便一个 40 行的小示例，往往也要拆成“数据类 / 实现类 / Main 类”多个文件。
- **Python 的模块规则**：**一个 `.py` 文件就是一个模块（Module）**。模块内可以自由混放常量、函数、多个类以及底部的 `if __name__ == "__main__":` 入口。

**工程实践中，Python 什么时候才拆成多个文件？**
不是为了迎合编译器规则，而是按**职责边界与变化频率**拆分：
- **单文件教学 / 一次性小脚本**（如本目录的 `01_*.py`–`08_*.py`）：类和 `main` 放一起最直观，便于独立运行；
- **正式交付软件**（如 [src/jc/](../../src/jc/)）：拆为 `zlgcan.py`（vendor DLL 与结构体）、`base.py`（通用接口与核心流程）、`mock.py`（离线模拟后端）、`cli.py`（命令行壳）、`__main__.py`（包入口），避免单文件膨胀并锁定隔离边界。

---

## 2. Java Maven（`pom.xml`）↔ Python 工程管理体系对照

| 职责 | Java / Maven 体系 | Python 标准体系 | `jc` 中的落点 |
|---|---|---|---|
| **工程元数据与构建声明** | `pom.xml`（`groupId`/`artifactId`/`version`/依赖） | **`pyproject.toml`**（PEP 621 标准） | [pyproject.toml](../../pyproject.toml) |
| **源码目录结构** | `src/main/java/` | **`src/<package>/`**（防本地同名目录遮蔽导入） | `src/jc/` |
| **测试目录结构** | `src/test/java/` | **`tests/`** | `tests/test_driver_open.py` |
| **依赖隔离** | Maven 本地仓库 `~/.m2` + 依赖版本锁定 | **虚拟环境 `venv`**（每项目独立解释器与第三方包） | `.venv/`（已加入 `.gitignore`） |
| **包管理与安装命令** | `mvn install` / `mvn test` | `pip install -e .`（可编辑安装）/ `python -m unittest` | 命令入口 `jc open` |
| **包导出与命名空间** | `package com.example.jc;` + `public` | `__init__.py` + `__all__` | `src/jc/core/driver/__init__.py` |

> **关键概念：`pip install -e .`（Editable Install）**  
> 在仓库根目录运行一次 `pip install -e .`，Python 会将 `src/jc/` 以“快捷方式”注册到当前虚拟环境并生成 `jc` 命令。此后你在终端里任意位置都能直接运行 `jc open --mode mock`，且修改 `src/jc/` 代码立即生效，无需每次手动设置 `PYTHONPATH=src`。

---

## 3. `__init__.py` 与 `import` 查找路径

- 当目录包含 `__init__.py` 时，它成为一个 **Package（包）**；
- 在 [src/jc/core/driver/__init__.py](../../src/jc/core/driver/__init__.py) 中显式写出 `__all__ = [...]`，既作为该层的“公共门面”，也让外层只需写：
  ```python
  from jc.core.driver import MockZlgBackend, open_inspect_close
  ```
- 运行 `python -m jc` 时，Python 按 `sys.path` 顺序查找 `jc` 包，并执行包内的 `__main__.py`。

---

## 三关自检

1. **讲清**：分别说明 `module`（单 `.py` 文件）与 `package`（含 `__init__.py` 的目录）的区别，以及 `pyproject.toml` 在 Python 生态中对应 Maven 的哪个文件。
2. **改参**：在 [06_modules_and_packages.py](06_modules_and_packages.py) 中，打印出 `sys.path` 的前几项并确认 `src` 目录加入前后的变化。
3. **排错**：在仓库根目录不设 `PYTHONPATH` 直接执行 `python -m jc open --mode mock`（若尚未 `pip install -e .`），观察 `ModuleNotFoundError: No module named 'jc'`，理解为何 `src/` 布局能防止误导入。
