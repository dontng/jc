# 第 03 章：容器与字符串（`list`、`tuple`、`dict` 与 `str`）

- **本章目标**：熟练使用 Python 日常写代码最离不开的三种容器——列表、元组、字典，以及字符串的切分与清理。
- **配套可执行代码**：[03_containers_and_strings.py](03_containers_and_strings.py)

```bash
python python-learning/lessons/03_containers_and_strings.py
```

---

## 1. 列表（`list`）：有序、可增删改的集合

用方括号 `[]` 创建列表，元素按顺序存放，索引从 **`0`** 开始，负数索引 `-1` 表示最后一个元素：

```python
handles = [0x1001, 0x1002]
handles.append(0x1003)     # 在末尾追加一个元素
first = handles[0]         # 取第 1 个：0x1001
last = handles[-1]         # 取最后 1 个：0x1003
count = len(handles)       # 元素个数：3
```

遍历列表时，直接用 `for item in handles:` 即可，不必每次手写下标：

```python
for h in handles:
    print(hex(h))
```

如果同时需要序号和元素，用内置函数 `enumerate(handles)`：

```python
for idx, h in enumerate(handles):
    print(f"第 {idx} 个句柄: {hex(h)}")
```

---

## 2. 元组（`tuple`）：有序、但创建后不可修改

用圆括号 `()` 创建元组。它像“锁死长度和内容的列表”，适合存放固定不变的选项表或一组打包返回的值：

```python
VALID_SCENARIOS = ("ok", "open_fail", "info_fail")
if "ok" in VALID_SCENARIOS:
    print("合法场景")
```

试图修改元组元素（如 `VALID_SCENARIOS[0] = "bad"`）会直接报错，从而防止程序在运行中意外改坏常量表。

---

## 3. 字典（`dict`）：按“键 → 值”快速查找

用花括号 `{}` 创建字典，存放成对的 `key: value`（例如设备型号到类型号的映射、配置项表）：

```python
device_types = {
    "USBCANFD-100U": 42,
    "USBCANFD-200U": 41,
    "USBCANFD-MINI": 43,
}

code = device_types["USBCANFD-100U"]              # 42
device_types["USBCANFD-400U"] = 76                # 新增或覆盖一个键
unknown = device_types.get("UNKNOWN", -1)         # 键不存在时返回默认值 -1，不报错
```

遍历字典的所有键值对，使用 `.items()`：

```python
for model, type_id in device_types.items():
    print(f"{model} -> {type_id}")
```

---

## 4. 字符串常用操作与切片

字符串可以看作“不可修改的字符序列”，支持和列表一样的索引与**切片 `s[start:stop]`**（同样左闭右开）：

```python
serial = "  MOCKSN00012345  "
cleaned = serial.strip()         # 去掉首尾空白 -> "MOCKSN00012345"
head = cleaned[:2]               # 前 2 个字符 -> "MO"
tail = cleaned[-2:]              # 后 2 个字符 -> "45"
masked = f"{head}***{tail}"      # "MO***45"
```

---

## 5. 惯用写法（Idiom）：简单列表推导式

当你需要把一个列表里的每个元素做一次简单变换生成新列表时，先看朴素写法，再看推导式：

```python
handles = [0x1001, 0x1002, 0x1003]

# 朴素写法（完全正确，最直观）
hex_list = []
for h in handles:
    hex_list.append(hex(h))

# 惯用写法（一行列表推导式，逻辑完全等价）
hex_list = [hex(h) for h in handles]
```

**克制原则**：只在一层循环、一眼看懂的简单转换时用推导式；如果出现多层循环或复杂分支，老老实实写朴素 `for`。

---

## 问与答（Q&A）

**问：`device_types["不存在的键"]` 和 `device_types.get("不存在的键")` 有什么区别？**  
答：方括号 `[]` 遇到不存在的键会立刻抛出 `KeyError` 报错（适合“该键必须存在、缺了就是程序 bug”的场景）；`.get(key, default)` 遇到不存在的键会安全返回 `default`（不传时返回 `None`），适合读取可选配置。

**问：为什么把列表赋值给另一个变量 `b = a`，改 `b` 会连带改掉 `a`？**  
答：在 Python 里，`b = a` 只是让两个名字指向同一个列表对象，并没有复制内容。如果需要一份互不影响的独立副本，显式写 `b = a.copy()`。

---

## 动手练习

1. 运行 [03_containers_and_strings.py](03_containers_and_strings.py)，对照观察 `list`、`tuple`、`dict` 和切片的输出。
2. 在 `device_types` 字典里新增 `"USBCANFD-800U": 59`，运行查看遍历结果。
3. 写一个 5 行的 `for` 循环，从列表 `[10, -5, 25, 0, -2, 18]` 中筛出所有大于 `0` 的数放到新列表 `positives` 中；写完后再试着把它改写成一行列表推导式 `[x for x in nums if x > 0]` 对比可读性。
