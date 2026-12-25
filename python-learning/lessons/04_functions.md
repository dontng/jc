# 第 04 章：函数——把代码组织成可复用的块

- **本章目标**：学会用 `def` 拆分函数，理解参数、返回值、局部变量，以及什么时候给函数加上类型标注。
- **配套可执行代码**：[04_functions.py](04_functions.py)

```bash
python python-learning/lessons/04_functions.py
```

---

## 1. 定义与调用函数

当一段逻辑会在多处用到，或者你想给一串步骤起个清楚的名字时，用 `def`（define）定义函数：

```python
def mask_serial(serial):
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"

result = mask_serial("MOCKSN00012345")
print(result)   # MO***45
```

- `def 函数名(参数列表):` 声明函数，函数体缩进 4 个空格；
- **`return`** 结束函数并把结果交还给调用方；若函数没有写 `return`，默认返回 `None`；
- **一次返回多个值**：可以写 `return status, data`，调用方用 `status, data = get_info()` 直接拆包接收（底层打包成了一个元组）。

---

## 2. 局部变量与作用域

在函数内部创建的变量（如上面的 `cleaned`）叫**局部变量**：
- 它只在本次函数调用期间存在，函数一结束就销毁；
- 函数外部访问不到它，不同函数里就算起了同名局部变量也互不干扰。

因此，写函数的好习惯是：**需要什么数据就通过参数传进来，算出的结果通过 `return` 传出去**，尽量不要偷偷读写外部全局变量。

---

## 3. 默认参数与关键字参数

给参数写上默认值，调用时就可以省略常见选项：

```python
def open_mock(device_type=42, device_index=0):
    print(f"打开设备 type={device_type}, index={device_index}")

open_mock()                                # 使用全部默认值：42, 0
open_mock(41)                              # 位置传参：41, 0
open_mock(device_type=42, device_index=1)  # 关键字传参：不怕传反顺序
```

---

## 4. 惯用写法（Idiom）：类型标注与 `*` 强制关键字参数

基础写法不要求写类型；但在工程代码（例如 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)）中，为了让人和编辑器一眼看清输入输出，常在函数签名上补充**类型标注**：

```python
# 朴素写法
def mask_serial(serial):
    ...

# 工程惯用写法：标明输入是 str、输出是 str
def mask_serial(serial: str) -> str:
    ...
```

当一个函数有多个同类型参数（比如两个 `int` 波特率）容易传反时，可以在参数表里放一个单独的 `*`，强制后面的参数**必须写名字**：

```python
def set_baud(*, abit_bps: int, dbit_bps: int) -> str:
    return f"{abit_bps}/{dbit_bps}"

set_baud(abit_bps=1000000, dbit_bps=5000000)  # 正确
# set_baud(1000000, 5000000)                  # 会直接报 TypeError，防传反
```

---

## 问与答（Q&A）

**问：写完类型标注后，如果我故意传错类型（比如给 `raw: int` 传了 `"abc"`），Python 会自动拦住吗？**  
答：Python 解释器运行期**不会**强制检查类型标注，真正报 `TypeError` 是在函数内部对 `"abc"` 做数字运算时。类型标注的价值是让 VS Code（Pylance）在你写代码时就画红线提醒，并让读者秒懂接口契约。

**问：为什么不建议写 `def add_item(x, items=[]):` 这种默认空列表？**  
答：默认参数只在函数**定义时**求值一次。如果默认值是可变列表 `[]`，多次调用就会共用同一个列表并互相污染。正确做法是写 `items=None`，在函数体内 `if items is None: items = []`。

**问：什么时候该用 `lambda`？**  
答：只有当某个函数（例如 `sorted(items, key=...)`）只需要一个一行就能写完的小回调时才用 `lambda`；其他任何情况都直接写 `def`。

---

## 动手练习

1. 运行 [04_functions.py](04_functions.py)，观察位置传参、关键字传参、多返回值拆包和 `*` 拦截的效果。
2. 给 [04_functions.py](04_functions.py) 中的 `is_safe_rpm(rpm, limit=100.0)` 改写测试值，确认 `-100.0`、`0.0`、`100.1` 的返回结果。
3. 亲手写一个函数 `clamp(value, low, high)`：小于 `low` 返回 `low`，大于 `high` 返回 `high`，否则返回 `value`（上位机里非常常用的限幅函数），并用 3 组输入打印验证。
