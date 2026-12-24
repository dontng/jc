# 第四讲：命令行解析（`argparse`）、包边界与单元测试（`unittest`）

- **对应工程源码**：[pyproject.toml](../../pyproject.toml)、[src/jc/cli.py](../../src/jc/cli.py)、[tests/test_driver_open.py](../../tests/test_driver_open.py)
- **配套可执行代码**：[04_cli_packaging_testing.py](04_cli_packaging_testing.py)

```bash
python python-learning/lessons/04_cli_packaging_testing.py
```

---

## 1. 子命令解析（`argparse`）与路径对象（`pathlib.Path`）

一个可扩展的上位机命令行工具不会把所有参数平铺在顶层，而是按子命令组织（当前为 `jc open`，后续可自然扩展 `jc listen`、`jc replay` 等）。

[src/jc/cli.py](../../src/jc/cli.py) 使用标准库 `argparse` 完成三件事：

1. **子命令路由**：`parser.add_subparsers(dest="command", required=True)` 强制要求明确子命令名称；
2. **类型与合法值校验**：`choices=("mock", "zlg")` 拦截非法模式，`type=int` 自动将字符串参数转为整数，`type=Path` 直接构造成跨平台路径对象（免去手工拼接 `\` 与 `/`）；
3. **可测试性**：`parse_args(argv)` 在 `argv=None` 时读取真实终端参数，传入列表时直接解析列表，便于自动化测试覆盖所有命令行分支。

---

## 2. `src/` 包布局与模块导入边界

本仓库采用 Python 官方推荐的 `src/` 布局（见 [pyproject.toml](../../pyproject.toml)）：

- `src/jc/` 是可安装、可打包的软件本体；
- 每个子目录内的 `__init__.py` 将该目录标记为 Python 包，并在 `src/jc/core/driver/__init__.py` 中集中导出公开符号（`__all__`），外层只需 `from jc.core.driver import ...`；
- 与平铺脚本相比，`src/` 布局有一个重要工程价值：**强迫测试与外层代码按“已安装包”的方式导入 `jc`**，不会因为当前工作目录恰好有同名 `.py` 文件而掩盖打包后的导入错误。

---

## 3. 零依赖单元测试（`unittest`）与 `subTest`

软件工程中，“自己跑一遍看着对”不等于“改完不回退”。[tests/test_driver_open.py](../../tests/test_driver_open.py) 使用标准库 `unittest`（零第三方依赖）验证两类关键事实：

1. **静态 ABI 契约**：用 `self.subTest(field=field)` 逐一断言 `ZcanDeviceInfo` 的 9 个字段偏移与总大小（80 字节）。使用 `subTest` 的好处是：即使某个字段偏移出错，其余字段仍会继续检查并一次报告所有差异；
2. **行为与清理路径**：不仅断言成功路径返回 `ok=True`，更明确断言“打开失败不误关”、“读取失败时 `finally` 仍关闭句柄”、“CLI 失败场景返回退出码 `1`”。

---

## 动手验证

1. 运行 [04_cli_packaging_testing.py](04_cli_packaging_testing.py)，观察脚本如何先演示子命令解析，再直接运行内置的 4 项 `unittest` 断言。
2. 在脚本的 `test_field_offsets` 中，故意将 `expected` 字典里的 `"reserved": 72` 改为 `71` 并重新运行，观察 `subTest` 如何精确指出失败字段而不中断其他子项。
3. 回到仓库根目录，运行整套工程测试确认已全部看懂：
   ```bash
   python -m unittest discover -s tests -v
   ```
