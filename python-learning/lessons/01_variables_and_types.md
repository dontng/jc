# 第一讲：变量模型、动态绑定、`None` 与类型契约（Java ↔ Python）

- **对应工程源码**：[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)、[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/cli.py](../../src/jc/cli.py)
- **配套可执行代码**：[01_variables_and_types.py](01_variables_and_types.py)

```bash
python python-learning/lessons/01_variables_and_types.py
```

---

## 1. 变量本质：Java 的“类型化容器” vs Python 的“名称绑定”

| 维度 | Java | Python |
|---|---|---|
| 变量本质 | 栈/对象上的**固定类型内存格**，编译期确定类型 | **贴在对象上的名称标签**，类型属于对象而非变量名 |
| 声明写法 | `int deviceType = 42;` | `device_type = 42` |
| 能否改绑不同类型 | 不能（编译报错） | 运行期允许（`x = 1; x = "ok"` 合法，但工程中应避免） |
| 常量约束 | `final int STATUS_OK = 1;`（编译期强制） | 全大写命名约定 `STATUS_OK = 1`；需静态检查时加 `typing.Final` |
| 空值语义 | `null`（仅引用类型可用） | `None`（单例对象，所有变量都可绑定） |
| 相等性 vs 同一性 | `equals()` vs `==` | `==`（值相等）vs `is`（是否同一对象；判空**必须**用 `is None` / `is not None`） |
| 命名规范 | `camelCase` | `snake_case`（变量/函数）、`PascalCase`（类）、`UPPER_SNAKE_CASE`（常量） |

关键结论：在 Python 中，`a = [1, 2]; b = a` 并非复制一份列表，而是**两个名字指向同一个可变列表对象**。修改 `b.append(3)` 会同时影响 `a`。这也是理解可变/不可变对象的关键。

---

## 2. 可变（Mutable）与不可变（Immutable）

- **不可变类型**：`int`、`float`、`str`、`bytes`、`bool`、`tuple`、`None`。任何“修改”都会创建新对象。
- **可变类型**：`list`、`dict`、`set`。原地修改（如 `.append()`）不会更换对象地址。

因此，在 [src/jc/core/driver/mock.py](../../src/jc/core/driver/mock.py) 中：
- 固定选项表使用不可变 **`tuple`**：`VALID_SCENARIOS = ("ok", "open_fail", ...)`；
- 动态追加的历史句柄记录使用可变 **`list`**：`self.closed_handles: list[int] = []`。

---

## 3. 类型标注：何时写、如何压制啰嗦感

Python 运行期不强制检查类型标注。引入类型标注是为了**在公共边界上提供与 Java 接近的可读性与 IDE 检查能力**。

观察 [src/jc/cli.py](../../src/jc/cli.py) 与 [src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)：

```python
from __future__ import annotations  # 延迟求值注解，保证 3.10+ 稳定解析 X | None

def main(argv: list[str] | None = None) -> int:
    ...
```

**朴素写法 ↔ 简洁标注对照（避免过度啰嗦）**：
- **应标注**（公共边界）：模块常量（需 `Final` 时）、函数参数与返回值、数据类字段。
- **不必标注**（局部显而易见）：函数体内的 `handle = 0`、`closed = False`、`count = 0`。重复写 `count: int = 0` 只会制造噪音。

---

## 4. 字符串格式化：为何推荐 `f-string`

```python
# 朴素拼接（类似 Java "+"，类型不一致时还必须手写 str()）
msg = "[env] bits=" + str(bits) + " hw_type='" + hw_type + "'"

# Python 惯用表达（直接嵌入表达式，可读且少出错）
msg = f"[env] bits={bits} hw_type={hw_type!r}"
```

两个工程高频格式符：`{val!r}`（带引号输出 `repr`，便于发现首尾空格）与 `{num:02X}`（至少 2 位大写十六进制，左侧补 `0`）。

---

## 三关自检

1. **讲清**：用自己的话解释 `b = a` 对 `int`（不可变）与 `list`（可变）产生不同现象的原因，以及为什么判空应写 `x is None` 而非 `x == None`。
2. **改参**：在 [01_variables_and_types.py](01_variables_and_types.py) 中，将 `shared_list` 演示改为 `copied_list = original_list.copy()`，预判再运行确认两者不再相互影响。
3. **排错**：将 `f"[info] ..."` 的前缀字母 `f` 去掉，运行观察终端输出如何变化并恢复。
