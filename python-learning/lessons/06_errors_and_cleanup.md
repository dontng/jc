# 第 06 章：错误处理与资源清理

- **本章目标**：学会看懂 Python 报错信息，用 `try / except` 处理预期错误，用 `try / finally` 与 `with` 保证打开的硬件或文件一定被关闭。
- **配套可执行代码**：[06_errors_and_cleanup.py](06_errors_and_cleanup.py)

```bash
python python-learning/lessons/06_errors_and_cleanup.py
```

---

## 1. 怎么看懂报错（Traceback）

程序出错时，终端会打印一段从外层到内层的调用链（Traceback）。**读 Traceback 要从最后一行往上读**：
- **最后一行**：告诉你错的类型和原因（例如 `FileNotFoundError: 未找到 zlgcan.dll`、`ValueError: invalid literal for int()`）；
- **倒数第二行**：告诉你具体停在哪个文件的第几行代码。

---

## 2. `try / except`：拦截可预期的错误

当某一步操作可能失败（例如把用户输入转成整数、读取可能不存在的文件），用 `try / except` 包起来，避免程序直接崩溃退出：

```python
raw = "abc"
try:
    device_index = int(raw)
except ValueError as exc:
    print(f"参数不是合法整数: {exc}")
```

- 只捕获你**能处理的具体异常类型**（如 `ValueError`、`FileNotFoundError`）；
- 不要写裸 `except:` 把所有错误一锅端吞掉，否则真正的代码 bug 会被藏起来。

用 **`raise`** 可以主动抛出异常，向调用方报告“前置条件不满足”（例如 `raise ValueError("设备索引不能为负数")`）。

---

## 3. `try / finally`：保证清理代码必定执行

操作外部资源（文件、网络连接、CAN 盒句柄）时，有一个铁律：**只要打开成功，无论后面读取是成功、提前 `return`、还是中途抛异常，都必须关闭。**

```python
handle = open_device()
try:
    info = read_info(handle)
    if info is None:
        return "读取失败"   # 即便这里提前 return，finally 依然会先执行
finally:
    close_device(handle)    # 必定执行，杜绝句柄泄漏
```

这正是 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 中 `open_inspect_close()` 保证不漏关 CAN 盒的核心写法。

---

## 4. 惯用写法（Idiom）：`with` 自动关闭资源

读写文件时，几乎所有 Python 代码都用 `with` 语句替代手写 `try / finally`：

```python
# 朴素写法
f = open("demo.txt", encoding="utf-8")
try:
    text = f.read()
finally:
    f.close()

# 惯用写法：离开 with 缩进块时自动调用 close()
with open("demo.txt", encoding="utf-8") as f:
    text = f.read()
```

自定义类只要实现 `__enter__`（进入时获取资源）和 `__exit__`（离开时释放资源），同样可以配合 `with` 使用。

---

## 问与答（Q&A）

**问：什么时候该“返回失败结果”，什么时候该 `raise` 抛异常？**  
答：前置环境不对（DLL 找不到、参数非法）直接 `raise` 异常，由最外层统一打印报错并退出；业务流程内预期会出现的硬件状态（比如 `OpenDevice` 返回 `0`），可以转为结构化结果对象（如 `OpenResult(ok=False, stage="open", ...)`），便于调用方按阶段判断。

**问：`finally` 里的代码在异常发生后执行，会把原来的异常吞掉吗？**  
答：不会。Python 会先跑完 `finally` 里的收尾工作，然后再把原来的异常继续往外层抛，既保证了资源释放，又不会掩盖真正的故障原因。

---

## 动手练习

1. 运行 [06_errors_and_cleanup.py](06_errors_and_cleanup.py)，观察“提前 return”和“中途抛异常”两种情况下 `finally` 是否都关闭了句柄。
2. 临时把 `run_open_read_close` 里的 `try:` 和 `finally:` 删掉，把 `dev.close(handle)` 直接挪到 `if data is None: return ...` 后面，再运行一次，亲眼看到 `closed_handles` 变为空列表（句柄泄漏），然后改回。
3. 写一个安全转整数函数 `parse_non_negative_int(text)`：能转且 `>= 0` 返回该整数，否则抛出 `ValueError` 并写明原因。
