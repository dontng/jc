# 第 09 章：命令行程序与自动化单元测试

- **本章目标**：学会用标准库 `argparse` 编写带子命令的命令行工具、用 `pathlib.Path` 处理文件路径、用 `unittest` 编写可重复运行的自动化测试——学完本章即可完整读懂 `jc` 当前全部工程代码。
- **对应工程源码**：[src/jc/cli.py](../../src/jc/cli.py)、[tests/test_driver_open.py](../../tests/test_driver_open.py)
- **配套可执行代码**：[09_cli_and_unittest.py](09_cli_and_unittest.py)

```bash
python python-learning/lessons/09_cli_and_unittest.py
```

---

## 1. 用 `pathlib.Path` 替代手拼路径字符串

Windows 用反斜杠 `\`，Linux/macOS 用正斜杠 `/`。标准库 `pathlib.Path` 用 `/` 运算符统一拼接路径，并提供直观的方法检查文件是否存在：

```python
from pathlib import Path

dll_path = Path("zlgcan_x64") / "zlgcan.dll"
print(dll_path.is_file())       # 是否存在且是文件
print(dll_path.parent)          # 所在目录（用于定位同级 kerneldlls/）
```

---

## 2. 用 `argparse` 解析命令行参数

手写解析 `sys.argv` 既繁琐又容易漏校验。标准库 `argparse` 自动完成三件事：
1. **定义子命令**：例如 `jc open`（未来可平滑增加 `jc listen`、`jc replay`）；
2. **类型与范围校验**：`choices=("mock", "zlg")` 自动拦住拼错的模式，`type=int` 自动转整数，`type=Path` 直接生成路径对象；
3. **自动生成 `--help` 帮助文档**。

```python
parser = argparse.ArgumentParser(prog="jc")
subparsers = parser.add_subparsers(dest="command", required=True)
open_cmd = subparsers.add_parser("open")
open_cmd.add_argument("--mode", choices=("mock", "zlg"), default="mock")
open_cmd.add_argument("--device-type", type=int, default=42)
```

---

## 3. 用 `unittest` 写自动化测试

手工运行一遍“看着没问题”只能证明刚才没坏；把检查写成自动化测试，以后每次改代码只要跑一行命令就能在 0.01 秒内确认没有改坏旧功能：

```python
import unittest

class TestDemo(unittest.TestCase):
    def test_example(self):
        self.assertEqual(1 + 1, 2)
```

- 每个测试类继承 `unittest.TestCase`，每个测试方法名以 `test_` 开头；
- 常用断言：`assertEqual(a, b)`、`assertTrue(x)`、`assertFalse(x)`、`assertIn(sub, text)`、`assertIsNotNone(x)`；
- 在仓库根目录运行 `python -m unittest discover -s tests -v`，Python 会自动发现并运行 `tests/` 下所有 `test_*.py`。

---

## 4. 惯用写法（Idiom）：可注入 `argv` 与 `subTest`

1. **可注入 `argv`**：把主函数写成 `def main(argv: list[str] | None = None) -> int:`。终端直接运行时 `argv` 为 `None`（读取真实命令行）；测试时传入 `["open", "--mode", "mock"]`，无需另起进程就能测试全部命令行分支。
2. **批量断言用 `with self.subTest(...):`**：在 [tests/test_driver_open.py](../../tests/test_driver_open.py) 校验 9 个结构体字段偏移时，即使第 3 个字段出错，`subTest` 也会继续跑完剩余 6 个字段并一次性列出全部错误。

---

## 问与答（Q&A）

**问：为什么 `jc` 的测试先用 `unittest` 而不是 `pytest`？**  
答：`unittest` 是 Python 标准库自带的，**零外部依赖**，拿到任何一台刚装好 Python 的 Windows 电脑都能直接跑。未来项目引入 `pytest` 时，`pytest` 也完全兼容直接运行现有的 `unittest` 用例。

**问：我把 01–09 章都过完后，怎么确认自己真的掌握了 `src/jc/`？**  
答：对着 [src/jc/cli.py](../../src/jc/cli.py) 和 [src/jc/core/driver/](../../src/jc/core/driver/) 过三关：① 顺着 `main()` 口头讲清输入/处理/输出；② 试着给 `MockZlgBackend` 或 CLI 改一个小参数并预判结果；③ 故意填错 `--device-index 1` 或拔掉设备，看懂报错并修回。

---

## 动手练习

1. 运行 [09_cli_and_unittest.py](09_cli_and_unittest.py)，观察 CLI 解析演示和内嵌的 4 项 `unittest` 全部通过。
2. 在 `test_subtest_models` 中故意把 `("200U", "41", 41)` 的期望值改成 `42`，运行看 `subTest` 如何精确报出失败项，然后改回。
3. 回到仓库根目录，运行整套工程测试，并在 [PROGRESS.md](../../PROGRESS.md) 勾选你已完成的能力项：
   ```bash
   python -m unittest discover -s tests -v
   ```
