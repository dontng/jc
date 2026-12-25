# 第 06 章：错误处理与资源清理

- **本章目标**：学会从最后一行往上读懂 Traceback；掌握 `try / except / else / finally` 四个子句各自的精确职责；分清何时抛异常、何时返回结果对象；彻底明白为什么 `with` 和 `try / finally` 是防硬件句柄泄漏的底线。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/cli.py](../../src/jc/cli.py)、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)
- **配套可执行代码**：[06_errors_and_cleanup.py](06_errors_and_cleanup.py)

```bash
python python-learning/lessons/06_errors_and_cleanup.py
```

---

## 1. 怎么看懂报错（Traceback）

程序出错退出时，Python 会打印一段“异常回溯（Traceback）”，例如：

```text
Traceback (most recent call last):
  File "demo.py", line 10, in <module>
    main()
  File "demo.py", line 6, in main
    num = int("abc")
ValueError: invalid literal for int() with base 10: 'abc'
```

读 Traceback 的正确顺序是**从下往上**：
1. **看最后一行**：异常类型（`ValueError`）和具体原因（`'abc'` 不是合法十进制整数）；
2. **看倒数第二组 `File ..., line ...`**：真正出错的文件和行号（`demo.py` 第 6 行）；
3. **继续往上看**：一层层告诉你“是谁调用了这行代码”，方便找到错误源头（比如非法 `"abc"` 是从哪里传进来的）。

常见内置异常速查：`ValueError`（类型对但内容非法，如 `int("abc")`）、`TypeError`（类型不匹配，如 `"a" + 1`）、`KeyError`（字典缺键）、`IndexError`（列表越界）、`FileNotFoundError`（文件不存在）、`AttributeError`（对象没有这个属性/方法）。

---

## 2. `try / except / else / finally` 四子句全景

### 2.1 `try / except`：只拦截你能处理的具体错误

```python
raw = "abc"
try:
    device_index = int(raw)
except ValueError as exc:
    print(f"参数不是合法整数: {exc}")
```

- `as exc` 把捕获到的异常对象绑定到名字 `exc`，便于打印具体原因；
- **只捕获具体的异常类型**（如 `ValueError`、`FileNotFoundError`）。
- **反面教材：不要写裸 `except:`**（甚至随意写 `except Exception:` 后什么都不做）。那样会把拼错变量名（`NameError`）、按键中断（`KeyboardInterrupt`）甚至真实逻辑 bug 全部悄悄吞掉，程序静默产出错误数据却无从排查。

### 2.2 主动抛出异常：`raise` 与自定义异常

当函数发现前置条件不满足时，用 `raise` 立刻报错，不要勉强往下算：

```python
if index < 0:
    raise ValueError(f"设备索引不能为负数: {index}")
```

需要向调用方区分“这是哪一类业务故障”时，可以定义一个极简的自定义异常类（只需继承 `Exception`）：

```python
class DriverLoadError(RuntimeError):
    """DLL 加载或导出函数缺失时抛出。"""
```

如果在 `except` 里把底层异常包装成更有意义的业务异常，用 **`raise DriverLoadError("...") from exc`** 保留原始报错链，排查时既能看到顶层提示，又不会丢失底层真凶。

### 2.3 `else` 与 `finally` 的精确分工

完整的 `try` 语句最多有四个部分：

```python
try:
    num = int(raw)          # 1. 只放“可能抛预期异常的那几行”
except ValueError as exc:
    print(f"转换失败: {exc}")  # 2. 只有 try 抛了 ValueError 才执行
else:
    print(f"转换成功: {num}")  # 3. 只有 try 没有抛异常时才执行
finally:
    print("无论成败都会收尾")   # 4. 无论成功、失败、提前 return、抛未捕获异常，必定执行
```

**为什么要把正常后续代码放进 `else` 而不是直接塞在 `try` 里？**  
为了缩小 `try` 的包围圈——避免后续代码意外抛出同类型异常时，被上面的 `except` 误判成“第一步失败了”。

---

## 3. `try / finally`：防止硬件句柄泄漏的铁律

操作外部资源（文件、网络连接、CAN 盒句柄）有一条铁律：**只要打开成功，无论后面读取是正常完成、提前 `return` 还是中途崩溃抛异常，都必须执行关闭。**

```python
handle = open_device()
try:
    info = read_info(handle)
    if info is None:
        return "读取失败"     # 即便这里提前 return，finally 依然会先执行！
finally:
    close_device(handle)      # 必定执行，确保设备不会一直处于“被占用”状态
```

- 如果 `try` 里抛出了未被捕获的异常，Python 会**先跑完 `finally` 把句柄关掉，然后再把原来的异常原封不动向外抛**——既不漏关资源，也不掩盖故障。
- 这正是 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 中 `open_inspect_close()` 保证安全关闭 CAN 盒的核心结构。
- 顺带注意：**关闭函数应当尽量幂等**——如果已经关过了再调一次也不应该崩溃，这样收尾代码最稳健。

---

## 4. 惯用写法（Idiom）：`with` 上下文管理器

只要对象支持上下文管理协议，用 `with` 就比每次手写 `try / finally` 更短、更不容易漏写 `close()`：

```python
# 朴素写法（完全正确，但重复样板多，且容易忘记 try/finally）
f = open("demo.txt", encoding="utf-8")
try:
    text = f.read()
finally:
    f.close()

# 惯用写法：离开缩进块时自动调用 close()，异常也一样关闭
with open("demo.txt", encoding="utf-8") as f:
    text = f.read()
```

**`with` 底层到底干了什么？** 它只是语法糖，要求对象实现两个双下划线方法：
- **`__enter__(self)`**：进入 `with` 块时自动调用，它的返回值会赋给 `as` 后面的变量（如 `f`）；
- **`__exit__(self, exc_type, exc, tb)`**：离开 `with` 块时**必定自动调用**（哪怕中途 `return` 或抛异常）。如果块内没出错，三个异常参数都是 `None`；它返回 `False`/`None` 表示不吞掉异常（推荐默认如此），返回 `True` 才会抑制异常继续传播。

对比与取舍：
- **什么时候用 `with`？** 读写文件（`open`）、加锁、数据库连接、或者你封装的“会话对象”（如 [06_errors_and_cleanup.py](06_errors_and_cleanup.py) 第 4 节）。
- **什么时候手写 `try / finally`？** 当你要像 `open_inspect_close()` 一样把“关闭动作本身的返回状态（如 `STATUS_OK` 还是关闭失败）”接住并记录进 `OpenResult` 时，显式 `try / finally` 反而更直白、更好控制。

---

## 问与答（Q&A）

**问：什么时候该 `raise` 抛异常，什么时候该返回 `OpenResult(ok=False, ...)`？**  
答：看调用方能不能预期并按流程处理：
- **前置条件不对 / 程序不可能继续**（DLL 文件找不到、参数类型错、位数不匹配）：直接 `raise` 异常，由最外层统一打印报错并返非零退出码；
- **硬件交互里预期会发生的结果分支**（如 `OpenDevice` 返回 `0`、`GetDeviceInf` 失败）：转成带 `ok`、`stage`、`message` 的结果对象，方便调用方和单元测试按阶段精确核对。

**问：如果 `finally` 里也写了一个 `return`，会发生什么？**  
答：那是个**非常危险的陷阱**——`finally` 里的 `return` 会直接覆盖掉 `try` 里原本的返回值，甚至把 `try` 里还没抛出去的异常静默吞掉！永远不要在 `finally` 里写 `return`。

---

## 动手练习

1. 运行 [06_errors_and_cleanup.py](06_errors_and_cleanup.py)，确认“提前 `return`”“中途抛异常”和“`with` 语句”三种情形下句柄都被关闭。
2. 临时把 `run_open_read_close` 里的 `try:` 和 `finally:` 删掉，把 `dev.close(handle)` 挪到 `if data is None: return ...` 之后再运行，亲眼看到 `closed_handles` 变为空列表（句柄泄漏），然后改回。
3. 写一个函数 `parse_non_negative_int(text: str) -> int`：合法非负整数返回该值，否则抛出 `ValueError` 并写明原因；用 `"0"`、`"-3"`、`"abc"` 三组输入配合 `try / except` 测试。
