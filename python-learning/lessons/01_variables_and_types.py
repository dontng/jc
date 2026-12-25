"""第一讲配套可执行代码：变量绑定、可变性、None、类型标注与 f-string。

对应工程源码：
- src/jc/core/driver/zlgcan.py
- src/jc/core/driver/base.py
- src/jc/core/driver/mock.py

运行方式：
    python python-learning/lessons/01_variables_and_types.py
"""

from __future__ import annotations

from typing import Final


# 常量约定：全大写；需要静态类型检查器保护时可加 Final
ZCAN_USBCANFD_100U: Final[int] = 42
STATUS_OK: Final[int] = 1
VALID_MODES = ("ok", "open_fail", "info_fail")  # tuple：不可变选项表


def demo_binding_and_mutability() -> None:
    print("=== 1. 名称绑定：不可变 vs 可变 ===")
    # 不可变对象 (int)：重新赋值会让名字指向新对象
    a = 42
    b = a
    b = 41
    print(f"  int  : a={a} (id={id(a)}), b={b} (id={id(b)}) -> 互不影响")

    # 可变对象 (list)：两个名字绑定同一对象时，原地修改彼此可见
    original_list = [0x1001]
    shared_list = original_list
    shared_list.append(0x1002)
    print(f"  list : original={original_list}, shared={shared_list}, is_same={original_list is shared_list}")

    # 显式拷贝可切断别名关系
    copied_list = original_list.copy()
    copied_list.append(0x1003)
    print(f"  copy : original={original_list}, copied={copied_list}, is_same={original_list is copied_list}")


def demo_none_and_equality() -> None:
    print("\n=== 2. None、==（值相等）与 is（对象同一性）===")
    summary: str | None = None
    print(f"  summary is None     -> {summary is None}")
    print(f"  summary is not None -> {summary is not None}")

    x = [1, 2]
    y = [1, 2]
    print(f"  x == y (值相等)     -> {x == y}")
    print(f"  x is y (同一对象)   -> {x is y}")


def demo_formatting() -> None:
    print("\n=== 3. 朴素字符串拼接 vs f-string ===")
    bits = 64
    hw_type = "USBCANFD-100U "
    minor = 0x0A

    # 朴素写法：显式 str() 转换与多段 "+" 拼接
    naive = "[env] bits=" + str(bits) + " hw_type='" + hw_type + "'"
    # 简洁惯用写法：f-string + !r + :02X
    clean = f"[env] bits={bits} hw_type={hw_type!r} minor=0x{minor:02X}"

    print("  naive ->", naive)
    print("  clean ->", clean)


def demo_scope_note() -> None:
    print("\n=== 4. 常量、元组与局部类型标注取舍 ===")
    # 局部变量含义明显时无需重复写 `count: int = 0`
    count = 0
    for mode in VALID_MODES:
        count += 1
        print(f"  mode[{count}]={mode}")
    print(f"  device_type={ZCAN_USBCANFD_100U}, status_ok={STATUS_OK}")


def main() -> int:
    demo_binding_and_mutability()
    demo_none_and_equality()
    demo_formatting()
    demo_scope_note()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
