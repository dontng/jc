# 第五讲：异常处理、资源生命周期与上下文管理（`try / finally` 与 `with`）

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)（`open_inspect_close`）、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)、[src/jc/cli.py](../../src/jc/cli.py)
- **配套可执行代码**：[05_errors_and_lifecycle.py](05_errors_and_lifecycle.py)

```bash
python python-learning/lessons/05_errors_and_lifecycle.py
```

---

## 1. 异常处理：Java ↔ Python 关键差异

| 维度 | Java | Python |
|---|---|---|
| 异常分类 | 严格区分受检异常（Checked，必须 `throws` 或捕获）与非受检异常 | **无受检异常**，所有异常均无需在函数签名声明 |
| 语法关键字 | `throw` / `try` / `catch` / `finally` | `raise` / `try` / `except` / `else` / `finally` |
| 自动资源释放 | `try (var x = open()) { ... }`（`AutoCloseable`） | `with open(...) as x:`（`__enter__` / `__exit__`） |

`try / except / else / finally` 各自语义：
- `try`：可能失败或需要保护的代码；
- `except SomeError as exc`：仅在发生指定异常时执行（**不要裸写 `except:` 吞掉一切错误**）；
- `else`：仅在 `try` **未抛异常**时执行（避免把正常后续逻辑混进 `try` 误捕异常）；
- `finally`：**无论**正常结束、中途 `return` 还是抛异常，离开前必定执行——硬件句柄关闭必须放在此处。

---

## 2. 朴素 `try / finally` ↔ `with` 上下文管理器等价对照

当“打开 → 操作 → 必定关闭”在多处重复出现时，重复手写 `try / finally` 会让代码显得啰嗦且易漏。Python 提供 `with` 协议（对标 Java `try-with-resources`）：

- 实现 `__enter__(self)`（进入 `with` 时获取资源并返回）与 `__exit__(self, exc_type, exc_val, exc_tb)`（退出 `with` 时必定释放资源）；
- 亦可配合标准库 `contextlib.contextmanager` 用几行代码封装轻量上下文管理器。

> 在 `src/jc/core/driver/base.py` 中，当前只有一处 `open_inspect_close`，因此直接写直白的 `try / finally` 最清楚；等实验 02–06 多处需要持有设备会话时，再演进为 `with` 上下文管理器。

---

## 3. 错误返回 vs 抛异常：工程边界

- **前置/环境不可恢复错误**（DLL 不存在、参数类型非法、平台不对）：在边界处 **`raise` 异常**（如 `FileNotFoundError`、`ValueError`），由顶层 `cli.py` 捕获并转为清晰提示与退出码 `1`。
- **预期内的业务/硬件阶段结果**（`OpenDevice` 返回 `0`、`GetDeviceInf` 返回 `0`）：转化为结构化 [`OpenResult`](../../src/jc/core/driver/base.py)（含 `ok`、`stage`、`handle_opened`、`handle_closed`），便于调用方和测试精准断言失败阶段。

---

## 三关自检

1. **讲清**：说明 `try / finally` 与 `with` 的等价关系，以及为什么 `open_inspect_close` 里读取返回失败甚至抛出异常时都必须执行 `close_device`。
2. **改参**：在 [05_errors_and_lifecycle.py](05_errors_and_lifecycle.py) 中，把演示 3 里的 `crash=True` 改为 `crash=False`，预判输出顺序再运行验证。
3. **排错**：将演示 1 的 `try / finally` 暂时去掉并直接把关闭语句写在 `return` 之后，确认 `closed_handles` 为空列表（句柄泄漏）。
