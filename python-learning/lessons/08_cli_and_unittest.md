# 第八讲：程序入口、命令行解析（`argparse`）与单元测试（`unittest`）

- **对应工程源码**：[src/jc/__main__.py](../../src/jc/__main__.py)、[src/jc/cli.py](../../src/jc/cli.py)、[tests/test_driver_open.py](../../tests/test_driver_open.py)
- **配套可执行代码**：[08_cli_and_unittest.py](08_cli_and_unittest.py)

```bash
python python-learning/lessons/08_cli_and_unittest.py
```

---

## 1. 模块执行模型与 `__main__` 入口

Java 强制从 `public static void main(String[] args)` 启动；Python 任何 `.py` 文件从头到尾都是可执行语句，因此用内置变量 `__name__` 区分“直接运行”与“被 `import` 加载”：

- 直接运行（`python -m jc`）时，`__name__ == "__main__"`；
- 被单元测试 `import` 时，`__name__` 为模块名（如 `"jc.cli"`）。

入口统一写作：

```python
if __name__ == "__main__":
    raise SystemExit(main())
```

`main()` 返回整型退出码（`0` 成功，非 `0` 失败），`raise SystemExit(...)` 将其交还给操作系统或 PowerShell（`$LASTEXITCODE`）。

---

## 2. `argparse` 子命令与可测试设计

[src/jc/cli.py](../../src/jc/cli.py) 使用标准库 `argparse` 完成三件事：

1. **子命令路由**：`parser.add_subparsers(dest="command", required=True)`，当前提供 `jc open`，后续可扩展 `jc listen` 等；
2. **输入校验与类型转换**：`choices=("mock", "zlg")` 拦住非法参数，`type=int` 自动转型，`type=Path` 直接构造跨平台路径对象；
3. **注入 `argv` 列表提升可测性**：`def main(argv: list[str] | None = None) -> int:` 在命令行运行时不传 `argv`（自动读系统参数），在单元测试中直接传入 `["open", "--mode", "mock"]`，无需启动子进程即可完整测试 CLI 分支。

---

## 3. 零依赖单元测试（`unittest`）与 `subTest`

[tests/test_driver_open.py](../../tests/test_driver_open.py) 使用标准库 `unittest`（对标 Java 的 JUnit），重点验证两类事实：

1. **静态 ABI 契约**：配合 `with self.subTest(field=field):` 逐字段断言 `ZcanDeviceInfo` 的偏移与总大小（80 字节）。即使某一字段出错，其余字段仍会继续校验并一次性汇报全部差异；
2. **失败与清理路径**：不仅测成功路径，更明确断言“打开失败不误关”、“读取失败时 `finally` 仍关闭句柄”、“CLI 失败退出码为 `1`”。

---

## 三关自检

1. **讲清**：解释为什么 `main(argv: list[str] | None = None)` 能同时服务终端运行与单元测试。
2. **改参**：在 [08_cli_and_unittest.py](08_cli_and_unittest.py) 中给 `open` 子命令增加 `--device-index`（默认 `0`）并补一条断言验证。
3. **排错**：将测试 `cases` 中的 `("200U", "41", 41)` 临时改为期望 `42` 后运行，观察 `subTest` 如何精确报出失败子项而不影响其他子项；随后回到仓库根目录执行：
   ```bash
   python -m unittest discover -s tests -v
   ```
