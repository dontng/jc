# 第 09 章：命令行程序与自动化单元测试

- **本章目标**：掌握 `pathlib.Path` 跨平台路径操作、`argparse` 子命令解析、`unittest` 自动化测试写法，以及“可注入 `argv`”和 `subTest` 两项实用工程惯用法——学完即可完全读懂并小改 `src/jc/` 与 `tests/`。
- **对应工程源码**：[src/jc/cli.py](../../src/jc/cli.py)、[tests/test_driver_open.py](../../tests/test_driver_open.py)
- **配套可执行代码**：[09_cli_and_unittest.py](09_cli_and_unittest.py)

```bash
python python-learning/lessons/09_cli_and_unittest.py
```

---

## 1. 用 `pathlib.Path` 替代手拼路径字符串

老代码常用字符串拼接路径（例如 `dir_path + "\\" + "zlgcan.dll"`），不仅在 Windows / Linux 之间斜杠容易写错，还要自己处理末尾有没有多余斜杠。标准库 `pathlib.Path` 把路径抽象成对象，用 **`/` 运算符**统一拼接，自动适配当前操作系统：

```python
from pathlib import Path

dll_path = Path("zlgcan_x64") / "zlgcan.dll"
print(dll_path.parent)      # 所在目录：zlgcan_x64（用来找同级 kerneldlls/）
print(dll_path.name)        # 文件名：zlgcan.dll
print(dll_path.suffix)      # 后缀：.dll
print(dll_path.is_file())   # 是否存在且是一个普通文件
print(dll_path.exists())    # 是否存在（文件或目录均可）
```

> 常见陷阱：`Path("a/b.dll").resolve()` 会把相对路径转成绝对路径；注意不要在路径上直接用 `+` 拼接字符串（`dll_path + ".bak"` 会报 `TypeError`），要改后缀请用 `dll_path.with_suffix(".bak")`。

---

## 2. 用 `argparse` 解析命令行参数

手写判断 `sys.argv[1]`、`sys.argv[2]` 不仅繁琐，还极易在缺参数、拼错选项名、类型不对时直接崩出一堆 Traceback。标准库 `argparse` 自动帮你完成四件事：
1. **定义子命令**：如 `jc open`（未来可平滑扩展 `jc listen`、`jc replay`）；
2. **区分位置参数与选项参数**：以 `--` 开头的（如 `--mode`）是命名选项，顺序自由；
3. **自动类型转换与范围校验**：`type=int` 自动转整数，`type=Path` 直接产出 `Path` 对象，`choices=("mock", "zlg")` 自动拦住拼错值；
4. **自动生成 `--help`**：运行 `jc open --help` 即可看到完整用法说明。

```python
import argparse

parser = argparse.ArgumentParser(prog="jc")
subparsers = parser.add_subparsers(dest="command", required=True)

open_cmd = subparsers.add_parser("open", help="打开设备、读取信息并关闭")
open_cmd.add_argument("--mode", choices=("mock", "zlg"), default="mock")
open_cmd.add_argument("--device-type", type=int, default=42)

args = parser.parse_args(["open", "--mode", "mock"])
print(args.command, args.mode, args.device_type)   # open mock 42
```

- `parser.parse_args(...)` 返回一个 `Namespace` 对象：命令行里的 `--device-type` 会自动把连字符 `-` 转成下划线 `_`，变成属性 `args.device_type`。
- 校验失败（比如传了 `--mode xyz`）时，`argparse` 会自动把错误原因打印到标准错误流 `stderr`，并以退出码 `2` 终止。

### 2.1 退出码与输出流约定
- **`0`**：执行成功；
- **非 `0`**（如 `1` 业务/运行失败、`2` 参数用法错误）：失败，便于批处理脚本或 CI 自动判断结果。
- 正常业务输出走 `stdout`（`print(...)`）；报错诊断信息可走 `stderr`（`print(..., file=sys.stderr)`），这样重定向结果到文件时不会被报错文字搅混。

---

## 3. 用 `unittest` 编写自动化测试

手工运行一遍“看着没问题”只能证明刚才没坏；每当修改了驱动代码、结构体字段或命令行参数，自动化测试能用一行命令在几十毫秒内帮你确认**所有旧功能都没有被改坏**。

```python
import unittest

class TestDemo(unittest.TestCase):
    def test_example(self):
        self.assertEqual(1 + 1, 2)
```

- **发现规则**：测试类继承 `unittest.TestCase`，测试方法名必须以 **`test_`** 开头（不以 `test_` 开头的方法会被忽略，不会执行）。
- **常用断言速查**：

| 断言方法 | 检查内容 |
|---|---|
| `self.assertEqual(a, b)` | `a == b`（失败时清楚打印实际值与期望值） |
| `self.assertTrue(x)` / `self.assertFalse(x)` | `bool(x)` 为真 / 假 |
| `self.assertIn(sub, container)` | `sub in container` |
| `self.assertIsNone(x)` / `self.assertIsNotNone(x)` | `x is None` / `x is not None` |
| `with self.assertRaises(ValueError): ...` | 验证“非法输入确实会抛预期异常” |

- **运行全套测试**：在仓库根目录执行：
  ```bash
  python -m unittest discover -s tests -v
  ```
  其中 `-s tests` 指定去 `tests/` 目录扫描，`test_*.py` 自动被发现；`-v`（verbose）表示逐条打印每个用例的名字和 `ok/FAIL`。

---

## 4. 惯用写法（Idiom）：可注入 `argv` 与 `subTest`

### 4.1 可注入 `argv`

```python
# 不易测试的写法：函数内部写死直接读 sys.argv，测试时必须修改全局 sys.argv 或起子进程
def main() -> int:
    args = parser.parse_args()
    ...

# 工程惯用写法：支持显式传入 argv，默认 None 时才读真实命令行
def main(argv: list[str] | None = None) -> int:
    args = parser.parse_args(argv)
    ...
```

（类型标注里的竖线 `|` 读作“或者”，`list[str] | None` 表示“既可以传字符串列表，也可以传 `None`”，Python 3.10 起支持。）

好处非常直接：在单元测试里只需写 `code = main(["open", "--mode", "mock"])`，既快又干净，完全不污染全局状态。

### 4.2 批量校验用 `with self.subTest(...):`

如果在 `for` 循环里直接写 `self.assertEqual(...)`，**第 1 个用例一旦失败，整个测试方法就立刻中止**，你看不到后面几组数据是好是坏。包一层 `with self.subTest(...)` 后，哪怕第 2 组失败，测试也会继续把剩下的全部跑完并逐条列出所有失败项（[tests/test_driver_open.py](../../tests/test_driver_open.py) 校验结构体 9 个字段偏移时正是这么写的）。

---

## 问与答（Q&A）

**问：为什么 `jc` 目前用标准库 `unittest`，而不是社区流行的 `pytest`？**  
答：`unittest` 随 Python **自带、零外部安装依赖**——在任何刚装好 Python 的离线或现场 Windows 电脑上都能直接跑起来。`pytest` 虽然写起来更简洁、插件更丰富，但它完全兼容直接运行现有的 `unittest` 用例；等项目规模大到需要 `pytest` 特性时，可以零成本平滑切换。

**问：为什么 [09_cli_and_unittest.py](09_cli_and_unittest.py) 里的 `TextTestRunner` 传了 `stream=sys.stdout`？**  
答：`unittest` 默认把测试报告打印到 `stderr`，而 `print()` 默认输出到 `stdout`。两条流在部分终端里刷新时机不同，容易导致输出顺序错乱；显式传 `stream=sys.stdout` 并 `flush=True`，可以让演示脚本的输出严格按代码顺序显示。

**问：学完 01–09 章后，怎么检验自己是不是真的掌握了 `src/jc/`？**  
答：对着 [src/jc/cli.py](../../src/jc/cli.py) 和 [src/jc/core/driver/](../../src/jc/core/driver/) 过三关：
1. **讲清**：顺着 `main()` 口头说清输入、处理、资源释放和输出；
2. **改参**：亲手改一个参数（例如 `MockZlgBackend` 的返回型号或默认 `scenario`）并提前预判输出；
3. **排错**：故意制造一个错（如传 `--device-index 1` 或传一个不存在的 `--dll` 路径），看懂报错并修回。

---

## 动手练习

1. 运行 [09_cli_and_unittest.py](09_cli_and_unittest.py)，观察 `Path`、`argparse` 解析结果和内嵌的 4 项 `unittest` 全部通过。
2. 在 `test_subtest_models` 中故意把 `("200U", "41", 41)` 的期望值改成 `42`，运行看 `subTest` 如何精确报出失败子项且不中断其余用例，然后改回。
3. 回到仓库根目录，运行整套工程测试，并在 [PROGRESS.md](../../PROGRESS.md) 勾选已完成的能力项：
   ```bash
   python -m unittest discover -s tests -v
   ```
