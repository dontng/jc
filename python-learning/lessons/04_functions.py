"""第 04 章配套程序：函数定义、返回值拆包、作用域、默认/关键字参数与类型标注。

运行方式：
    python python-learning/lessons/04_functions.py
"""

from __future__ import annotations


# 1. 最基本的函数：输入 -> 处理 -> return 输出
def mask_serial(serial: str) -> str:
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"


# 2. 带默认值的参数 + 早返回判断
def is_safe_rpm(rpm: float, limit: float = 100.0) -> bool:
    return -limit <= rpm <= limit


# 3. 一次返回多个值（本质是返回元组，调用方拆包接收）
def check_device(device_index: int) -> tuple[bool, str]:
    if device_index != 0:
        return False, f"索引 {device_index} 不存在"
    return True, "USBCANFD-100U"


# 4. 使用 `*` 强制关键字传参，避免相邻同类型参数传反
def format_baud(*, abit_bps: int, dbit_bps: int) -> str:
    return f"abit={abit_bps} bps, dbit={dbit_bps} bps"


# 5. 安全的可变默认参数写法（用 None 替代 []）
def record_id(frame_id: int, history: list[int] | None = None) -> list[int]:
    target = [] if history is None else history
    target.append(frame_id)
    return target


print("=== 1. 基本调用与早返回 ===")
print("脱敏 MOCKSN00012345 ->", mask_serial("MOCKSN00012345"))
print("脱敏 1234           ->", mask_serial("1234"))
print("转速 80 安全吗      ->", is_safe_rpm(80))
print("转速 120 安全吗     ->", is_safe_rpm(120))
print("限值 150 时 120 安全吗 ->", is_safe_rpm(120, limit=150.0))

print("\n=== 2. 多返回值拆包 ===")
ok, detail = check_device(0)
print(f"index=0 -> ok={ok}, detail={detail}")
ok, detail = check_device(1)
print(f"index=1 -> ok={ok}, detail={detail}")

print("\n=== 3. 强制关键字传参 ===")
print(format_baud(abit_bps=1_000_000, dbit_bps=5_000_000))

print("\n=== 4. 安全默认参数 ===")
print("第一次调用:", record_id(0x100))
print("第二次调用:", record_id(0x200), "(独立新列表，互不污染)")
