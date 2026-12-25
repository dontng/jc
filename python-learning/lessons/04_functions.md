# 第 04 章：函数——把代码组织成可复用的块

- **本章目标**：掌握函数定义、参数传递与返回值机制，分清 `return` 和 `print`、局部变量与全局变量，彻底理解“默认可变参数陷阱”、类型标注、`*` 强制关键字参数与 `lambda` 的适用边界。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/cli.py](../../src/jc/cli.py)
- **配套可执行代码**：[04_functions.py](04_functions.py)

```bash
python python-learning/lessons/04_functions.py
```

---

## 1. 定义与调用函数：`return` 还是 `print`？

当一段逻辑要在多处复用，或者你想把一串步骤封装成一个“名字就能说清意图”的积木时，使用 `def`（define）定义函数：

```python
def mask_serial(serial):
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"

result = mask_serial("MOCKSN00012345")
print(result)   # 输出：MO***45
```

- **执行流程**：读到 `def` 时，Python **只把函数体登记下来，不会立刻执行它**；只有写 `mask_serial(...)` 调用时，才会跳进函数体从上到下运行。
- **`return` 和 `print` 的本质区别**（新手最容易混）：
  - `print(...)` 只是往屏幕**显示文字**，函数结束后调用方什么也拿不到；
  - `return 值` 才会把结果**交还给调用方**，供后面继续计算、写文件或做测试断言。
  - 如果函数末尾没有执行任何 `return` 语句（或只写了光秃秃的 `return`），Python 会**自动返回 `None`**。如果误把 `print` 当成 `return`，常见症状就是 `result = f()` 之后发现 `result` 变成了 `None`。
- **早返回（Early Return）**：上面 `mask_serial` 里先处理“空串”“太短”两种特殊情况并立刻 `return`，主逻辑就不用被套在两层 `if ... else:` 里面，读起来更平直。

### 1.1 一次返回多个值（元组打包与拆包）

```python
def lookup_model(index):
    if index == 0:
        return True, "USBCANFD-100U"
    return False, f"索引 {index} 不存在"

ok, detail = lookup_model(0)   # 自动拆包：ok=True, detail="USBCANFD-100U"
```

底层并没有魔法：`return a, b` 只是悄悄打包成一个二元组 `(a, b)` 返回；调用方写 `ok, detail = ...` 时按顺序拆开接收。

---

## 2. 局部变量与作用域

在函数内部创建的变量（例如 `cleaned`）叫**局部变量**：
- 生命周期仅限本次函数调用，函数一返回就销毁；
- 函数外面访问不到它（会报 `NameError`）；
- 不同函数里哪怕都叫 `count`、`result`，也各自独立、互不覆盖。

Python 查找一个变量名时，按 **局部（Local）→ 外层嵌套函数（Enclosing）→ 模块全局（Global）→ 内置名字（Built-in）** 的顺序查找（常称 LEGB 规则）。

**为什么尽量少读写全局变量？**  
如果函数偷偷读取或修改模块顶部的一个全局变量，读函数签名的人看不出它到底依赖什么输入、又产生了什么副作用；单元测试也没法干净地反复运行。好习惯是：**需要的输入走参数，算出的结果走 `return`。**

---

## 3. 参数传递的几种方式与避坑

### 3.1 位置参数、默认参数与关键字参数

```python
def open_mock(device_type=42, device_index=0):
    print(f"打开设备 type={device_type}, index={device_index}")

open_mock()                                # 全部用默认值 -> 42, 0
open_mock(41)                              # 位置传参：按顺序对号入座 -> 41, 0
open_mock(device_type=42, device_index=1)  # 关键字传参：写明参数名，顺序无关
open_mock(41, device_index=1)              # 可混用，但位置参数必须在关键字参数前面
```

- 规则：定义时，**带默认值的参数必须写在无默认值的参数后面**；调用时，**位置参数必须写在关键字参数前面**。
- 优点：关键字传参虽然多打几个字，但在参数超过 2 个、尤其是布尔值或数字（例如 `open_mock(42, 0)` vs `open_mock(device_type=42, device_index=0)`）时，读者不用跳回定义处核对第 2 个 `0` 到底是什么意思。

### 3.2 著名陷阱：不要用 `[]` 或 `{}` 做默认参数

```python
# 错误写法！
def append_bad(value, target=[]):
    target.append(value)
    return target

print(append_bad(1))   # [1]
print(append_bad(2))   # [1, 2] —— 第二次居然残留了 1！
```

**为什么会这样？** 因为默认参数 `[]` 只在解释器执行 `def` 定义函数**那一次**创建，之后每次不传 `target` 的调用都在往**同一个列表对象**里追加。

正确写法（惯用模式）：

```python
def append_good(value, target=None):
    if target is None:
        target = []   # 每次调用时现造一个全新的空列表
    target.append(value)
    return target
```

### 3.3 读懂他人代码会遇到的 `*args` 与 `**kwargs`

在第三方库或框架代码里偶尔会看到：
```python
def wrapper(*args, **kwargs):
    ...
```
- `*args` 把多余的**位置参数**收集成一个元组 `args`；
- `**kwargs` 把多余的**关键字参数**收集成一个字典 `kwargs`。
自己写业务代码时，能写清楚具体参数名就**不要**滥用 `*args` / `**kwargs`，否则调用者完全看不出函数到底需要哪些参数。

---

## 4. 惯用写法（Idiom）：类型标注与 `*` 强制关键字参数

### 4.1 类型标注（Type Hints）

```python
# 朴素写法（完全合法）
def mask_serial(serial):
    ...

# 工程惯用写法：注明参数类型和返回值类型
def mask_serial(serial: str) -> str:
    ...
```

这里**冒号 `:`** 贴在参数名后标注参数期望类型（`serial: str`），**箭头 `->`** 写在括号与行尾冒号之间标注返回值类型（`-> str`）；末尾那个 `:` 依然表示“函数体从下一行缩进开始”。

对比与取舍：
- **它解决了什么问题？** 在 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py) 这类工程文件里，不需要通读函数体，光看第一行签名就能确定输入输出类型；VS Code 的 Pylance 也能在你写错参数类型或拼错属性名时立刻画红线提醒。
- **重要边界**：Python 解释器在**运行时不会强制检查类型标注**。如果你故意给 `serial: str` 传一个整数 `123`，报错是因为函数体里执行了 `123.strip()`（`AttributeError`），而不是因为类型标注拦住了它。
- **怎么取舍？** 一次性几行小脚本可以不写；进入 `src/jc/` 模块边界和公共函数时，一律写清参数和返回值类型标注。

### 4.2 用单独的 `*` 强制关键字传参

当函数有多个**同类型**参数（例如仲裁域波特率和数域波特率都是 `int`），靠位置传参极易传反且难以肉眼发现：

```python
def set_baud(*, abit_bps: int, dbit_bps: int) -> str:
    return f"{abit_bps}/{dbit_bps}"

set_baud(abit_bps=1000000, dbit_bps=5000000)   # 正确，意图自解释
# set_baud(1000000, 5000000)                   # 直接报 TypeError，把传反风险归零
```

`*` 之后的每一个参数都**必须写参数名**。代价是调用处多敲几个字符；收益是在硬件配置、限值参数等“写反可能烧设备或得出假结果”的函数上彻底杜绝顺序错误。

---

## 问与答（Q&A）

**问：参数传进函数后，在函数里面修改它会改变外面的变量吗？**  
答：看这个对象本身能不能被原地修改：
- 如果传入 `int` / `str` / `tuple` 并在函数里重新赋值（如 `x = x + 1`），只是把局部名字 `x` 改指新对象，**外部不受影响**；
- 如果传入 `list` / `dict` 并在函数里原地修改（如 `items.append(1)`），**外部看到的同一个列表会被改掉**。因此不要在名字叫 `calc_xxx` 的纯计算函数里悄悄改动传入的列表。

**问：什么时候该用 `lambda`，什么时候必须用 `def`？**  
答：`lambda x: x * 2` 就是一个“没有名字、只能写**单个表达式**并自动返回结果”的迷你函数，等价于：
```python
def double(x):
    return x * 2
```
它只适合塞给 `sorted(items, key=lambda item: item[1])` 这类只需要一行小回调的地方。`lambda` 不能写多行语句、不能写注释、出错时 Traceback 里只显示 `<lambda>` 难以排查——其他任何场景一律用 `def`。

**问：函数应该写多长？**  
答：没有死板的数字限制。一个实用判尺是：**如果这段代码需要滚动屏幕才能看完，或者你忍不住想在函数内部用注释分段“# 第一步…… # 第二步……”，就值得把每一段拆成有清楚名字的小函数。**

---

## 动手练习

1. 运行 [04_functions.py](04_functions.py)，对照观察早返回、多返回值拆包、`*` 强制关键字和安全默认参数的效果。
2. 临时把 `04_functions.py` 里安全默认参数演示处的 `target=None` 改成 `target=[]`（并删掉 `if target is None:`），运行观察两次调用结果如何互相污染，然后改回。
3. 亲手写一个限幅函数 `clamp(value: float, low: float, high: float) -> float`：小于 `low` 返回 `low`，大于 `high` 返回 `high`，否则返回 `value`；再用 `-5.0`、`50.0`、`120.0`（范围 `0.0..100.0`）打印验证。
