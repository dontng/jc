"""第 03 章配套程序：列表、元组、字典、字符串切片与推导式。

运行方式：
    python python-learning/lessons/03_containers_and_strings.py
"""

# 1. 列表 list：有序可变
print("=== 1. 列表 list ===")
handles = [0x1001, 0x1002]
handles.append(0x1003)
print("句柄个数:", len(handles), "第一个:", hex(handles[0]), "最后一个:", hex(handles[-1]))

for idx, h in enumerate(handles):
    print(f"  handles[{idx}] = {hex(h)}")

# 拷贝与别名对比
copied = handles.copy()
copied.append(0x1004)
print("原列表未受 copy 影响:", len(handles), "副本长度:", len(copied))

# 2. 元组 tuple：有序不可变
print("\n=== 2. 元组 tuple ===")
VALID_SCENARIOS = ("ok", "open_fail", "info_fail")
print("VALID_SCENARIOS =", VALID_SCENARIOS)
print("'ok' 是否合法:", "ok" in VALID_SCENARIOS)
print("'bad' 是否合法:", "bad" in VALID_SCENARIOS)

# 3. 字典 dict：键值对映射
print("\n=== 3. 字典 dict ===")
device_types = {
    "USBCANFD-100U": 42,
    "USBCANFD-200U": 41,
    "USBCANFD-MINI": 43,
}
device_types["USBCANFD-400U"] = 76
print("查 100U:", device_types["USBCANFD-100U"])
print("安全查未知型号:", device_types.get("UNKNOWN", -1))
for model, type_id in device_types.items():
    print(f"  {model:<15} -> {type_id}")

# 4. 字符串清理与切片
print("\n=== 4. 字符串清理与切片 ===")
raw_serial = "  MOCKSN00012345  "
cleaned = raw_serial.strip()
masked = f"{cleaned[:2]}***{cleaned[-2:]}"
print(f"原始={raw_serial!r} -> 清理={cleaned!r} -> 脱敏={masked!r}")

# 5. 朴素 for 循环 vs 简单列表推导式
print("\n=== 5. 朴素循环 vs 推导式 ===")
hex_naive = []
for h in handles:
    hex_naive.append(hex(h))
hex_idiom = [hex(h) for h in handles]
print("朴素结果:", hex_naive)
print("推导结果:", hex_idiom)
