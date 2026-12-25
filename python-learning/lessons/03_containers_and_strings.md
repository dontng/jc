# 第 03 章：容器与字符串（`list`、`tuple`、`dict` 与 `str`）

- **本章目标**：掌握列表、元组、字典和字符串的创建、访问、修改与遍历；分清“可变对象”与“共享引用”的常见陷阱；看懂 `len()`、`hex()`、`enumerate()`、`in` 等常用内置工具，并理性取舍列表推导式。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py)
- **配套可执行代码**：[03_containers_and_strings.py](03_containers_and_strings.py)

```bash
python python-learning/lessons/03_containers_and_strings.py
```

---

## 1. 先认识三个通用工具：`len()`、`in`、`hex()`

操作容器和整数时，这几个内置函数和运算符几乎每章都会出现：
- **`len(x)`**：返回容器的长度或字符串的字符个数。例如 `len([10, 20, 30])` 返回 `3`，`len("abc")` 返回 `3`。
- **`item in container`**：判断元素是否存在，返回 `True` 或 `False`（否定用 `not in`）。例如 `"ok" in ("ok", "fail")` 返回 `True`。
- **`hex(n)`**：把整数转成带 `0x` 前缀的小写十六进制字符串。例如 `hex(4097)` 返回 `'0x1001'`。注意它返回的是**字符串**，不能再参与加减运算；需要不带 `0x` 或大写补零时，用 `f"{n:04X}"`（冒号 `:` 右边：`0` 不足位补零、`4` 至少 4 位、`X` 大写十六进制，如 `f"{289:04X}"` 得 `'0121'`）。

---

## 2. 列表（`list`）：有序、可增删改

用方括号 `[]` 创建列表。元素按插入顺序排列，索引从 **`0`** 开始，负数索引 `-1` 表示最后一个元素：

```python
handles = [0x1001, 0x1002]
handles.append(0x1003)      # 在末尾追加 1 个元素 -> [4097, 4098, 4099]
handles[0]                  # 第 1 个元素：0x1001
handles[-1]                 # 最后 1 个元素：0x1003
len(handles)                # 元素个数：3
```

> 索引越界（例如 `handles[5]`）会立刻报 `IndexError: list index out of range`。

### 2.1 遍历列表的两种方式

```python
# 方式 1：只需要元素本身（最常见）
for h in handles:
    print(hex(h))

# 方式 2：同时需要下标序号和元素，用 enumerate()
for idx, h in enumerate(handles):
    print(f"第 {idx} 个句柄: {hex(h)}")
```

- `enumerate(handles)` 每次循环会吐出一对 `(序号, 元素)`，例如 `(0, 0x1001)`、`(1, 0x1002)`。比手写 `for i in range(len(handles)): h = handles[i]` 更短，也少了一个可能写错的下标变量。
- 若希望序号从 `1` 开始显示给用户看，传第二参数：`enumerate(handles, start=1)`。

### 2.2 关键陷阱：别名（共享引用）vs 副本（`.copy()`）

在 Python 里，把列表直接赋值给另一个变量名**不会复制内容**：

```python
a = [0x1001, 0x1002]
b = a                 # b 和 a 指向同一个列表！
b.append(0x1003)
print(a)              # 输出：[4097, 4098, 4099] —— a 也被改掉了！

c = a.copy()          # 创建一份独立的浅拷贝
c.append(0x1004)
print(len(a), len(c)) # 输出：3 4 —— 互不影响
```

只有**可变对象**（`list`、`dict`）存在“改 `b` 会连累 `a`”的问题；不可变对象（`int`、`float`、`str`、`tuple`）无法原地修改内容，因此不存在这种副作用。

---

## 3. 元组（`tuple`）：有序、但创建后不可修改

用圆括号 `()` 创建元组。语法上它像“锁死的列表”：

```python
VALID_SCENARIOS = ("ok", "open_fail", "info_fail")
print("ok" in VALID_SCENARIOS)   # True
```

**已经有列表了，为什么还要元组？**
1. **防误改**：像“合法的命令行模式表”这种固定常量，写成元组后，如果后面代码误写 `VALID_SCENARIOS.append("bad")` 或 `VALID_SCENARIOS[0] = "x"`，Python 会立刻报错（`AttributeError` / `TypeError`），把 bug 拦在第一时间。
2. **表达语义**：看到方括号 `[]`，读者知道“这批东西可能增删”；看到圆括号 `()`，读者立刻明白“这是固定不变的一组值”。
3. **细节坑**：只有 1 个元素的元组**必须带逗号**——`("ok",)` 才是元组，而 `("ok")` 只是一对普通圆括号包裹的字符串 `"ok"`。

---

## 4. 字典（`dict`）：按“键 → 值”快速查找

用花括号 `{}` 创建字典，里面是成对的 `key: value`（这里**冒号 `:` 连接键和值，逗号 `,` 分隔不同条目**）：

```python
device_types = {
    "USBCANFD-100U": 42,
    "USBCANFD-200U": 41,
    "USBCANFD-MINI": 43,
}

code = device_types["USBCANFD-100U"]          # 查：42
device_types["USBCANFD-400U"] = 76            # 增/改：键不存在就新增，已存在就覆盖
unknown = device_types.get("UNKNOWN", -1)     # 安全查：不存在时返回默认值 -1
```

- **底层直觉**：字典按“键的哈希值”定位，哪怕存了十万条型号，查一条也几乎是瞬间完成，不需要像列表那样从头挨个比对。因此键必须是**不可变类型**（通常是 `str`、`int`、`tuple`），不能用 `list` 当键。
- **`d[key]` vs `d.get(key, default)` 怎么选**：
  - `d[key]`：键**按约定必须存在**（缺了就是程序 bug 或配置损坏），让它立刻报 `KeyError` 暴露问题；
  - `d.get(key, default)`：键是**可选的**（没有就用默认值，不传 `default` 时默认返回 `None`）。
- **遍历字典**：
  - `for k in d:` 只遍历键；
  - `for k, v in d.items():` 同时拿到键和值（工程里最常用）；
  - `for v in d.values():` 只遍历值。

---

## 5. 字符串（`str`）：不可变的字符序列

字符串支持和列表一样的索引与**切片 `s[start:stop]`**（这里方括号里的冒号 `:` 分隔“起点”和“终点”，左闭右开；省略 `start` 从头开始，省略 `stop` 到尾结束）：

```python
raw = "  MOCKSN00012345  "
cleaned = raw.strip()        # 去掉首尾空格/换行符 -> "MOCKSN00012345"
head = cleaned[:2]           # 下标 0, 1（不含 2） -> "MO"
tail = cleaned[-2:]          # 倒数第 2 个到末尾  -> "45"
masked = f"{head}***{tail}"  # "MO***45"
```

**重要性质**：字符串是**不可变**的。`raw.strip()` 不会改写 `raw` 本身，而是返回一个**新字符串**。新手最常犯的错误是单独写一行 `raw.strip()` 却没有接住返回值，结果后面 `raw` 还是带空格的。

其他高频方法（同样返回新结果，不改原字符串）：
- `s.split(",")`：按逗号切成列表，例如 `"a,b,c".split(",")` → `['a', 'b', 'c']`；
- `",".join(["a", "b", "c"])`：反向拼回字符串 `"a,b,c"`；
- `s.lower()` / `s.upper()`：转全小写 / 全大写；
- `s.startswith("USB")` / `s.endswith(".dll")`：判断前缀 / 后缀。

---

## 6. 容器选型速查表

| 需求 | 首选容器 | 理由 |
|---|---|---|
| 一组顺序可变的数据（采样点、打开的句柄） | `list` | 支持 `append`/增删/排序 |
| 固定不变的选项表或函数打包返回多个值 | `tuple` | 防误改、语义清晰 |
| 按名字/编号查对应配置或状态 | `dict` | $O(1)$ 查找、键值对自解释 |
| 只需要去重和判断“在不在集合里” | `set`（如 `{"ok", "fail"}`） | 自动去重、判存快（后续按需使用） |

---

## 7. 惯用写法（Idiom）：简单列表推导式

当你需要“对列表里的每个元素做同一件简单转换，得到一个新列表”时，对比两种写法：

```python
handles = [0x1001, 0x1002, 0x1003]

# 朴素写法：创建空列表 -> 循环 -> 逐个 append
hex_list = []
for h in handles:
    hex_list.append(hex(h))

# 惯用写法：列表推导式（等价于上面 3 行）
hex_list = [hex(h) for h in handles]
```

也可以加一个简单过滤条件：`positives = [x for x in nums if x > 0]`。

- **为什么推荐？** 去掉了重复的 `= []` 和 `.append(...)` 样板代码，一眼就能读出“从 `handles` 映射出每个 `hex(h)`”，且通常比手写 `append` 略快。
- **什么时候不要用？** 只要出现**两层以上 `for`**、复杂 `if/else`、或者函数里带打印/修改外部状态等副作用，就不要硬挤成一行推导式——写回朴素 `for` 循环永远更容易调试和加断点。

---

## 问与答（Q&A）

**问：`b = a.copy()` 如果列表里又套着另一个列表（二维列表），改内层列表会影响原列表吗？**  
答：会！`.copy()` 只是“浅拷贝”（只复制最外层容器，里面嵌套的列表仍共享引用）。需要完全独立的深层副本时，用标准库的 `copy.deepcopy(a)`。

**问：为什么 `"ab" + "cd"` 没问题，但把 1000 段字符串循环 `s += chunk` 拼起来性能差？**  
答：因为字符串不可变，每次 `+=` 都要分配新内存并复制前面所有内容。少量拼接用 `f-string`；循环里拼很多段时，先存进列表再用 `"".join(parts)` 一次拼好。

---

## 动手练习

1. 运行 [03_containers_and_strings.py](03_containers_and_strings.py)，对照观察 `list`、`tuple`、`dict`、切片与推导式的输出。
2. 在脚本中把 `copied = handles.copy()` 临时改成 `copied = handles`，再运行一次，亲眼确认 `len(handles)` 也变成了 `4`，然后改回。
3. 在交互终端或脚本里对比 `type(("ok"))` 和 `type(("ok",))`，记住单元素元组的逗号。
4. 写一个 5 行的 `for` 循环，从 `[10, -5, 25, 0, -2, 18]` 中筛出大于 `0` 的数；再改写成 `[x for x in nums if x > 0]` 对比可读性。
