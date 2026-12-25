"""第 01 章配套程序：程序基本形式、type/repr、字符串格式化对比与 IEEE 754 浮点深挖。

运行方式：
    python python-learning/lessons/01_basic_program.py
"""

from decimal import Decimal
from fractions import Fraction
import math

# 1. 常量约定（全大写）与普通变量（小写 + 下划线）
DEVICE_TYPE_100U = 42
STATUS_OK = 1

model_name = "USBCANFD-100U"
channels = 1
target_rpm = 60.0
gear_ratio = 6.0
is_connected = False
device_info = None  # 尚未读取到设备信息时，用 None 表示空

output_rpm = target_rpm / gear_ratio

print("=== 1. 基本输出 ===")
print("型号:", model_name, "通道数:", channels)
print("是否已连接:", is_connected, "当前设备信息:", device_info)

# 2. type() 查看类型、repr() 暴露真实值、显式类型转换
print("\n=== 2. type() / repr() 与显式转换 ===")
print("DEVICE_TYPE_100U:", type(DEVICE_TYPE_100U), repr(DEVICE_TYPE_100U))
print("target_rpm      :", type(target_rpm), repr(target_rpm))
print("model_name      :", type(model_name), repr(model_name))
print("is_connected    :", type(is_connected), repr(is_connected))
print("device_info     :", type(device_info), repr(device_info))

text_num = "42"
print("看起来一样的 print ->", text_num, "vs", 42)
print("一眼分清的 repr    ->", repr(text_num), "vs", repr(42))
parsed_num = int(text_num)
print("字符串 '42' 转整数后加 1 =", parsed_num + 1)

# 3. 字符串格式化的四种写法对比
print("\n=== 3. 字符串格式化对比 ===")
print("逗号拼接   :", "型号:", model_name, "通道:", channels)
print("+ 号拼接   : " + "型号: " + model_name + ", 通道: " + str(channels))
print("% 占位符   : " + ("型号: %s, 通道: %d" % (model_name, channels)))
print(".format()  : " + "型号: {}, 通道: {}".format(model_name, channels))
print(f"f-string   : 型号: {model_name}, 通道: {channels}")

print(f"小数控制   : {target_rpm:.1f} / {gear_ratio:.1f} = {output_rpm:.2f} rpm")
print(f"十六进制   : 0x{289:04X}")
print(f"调试名值   : {channels=}, {model_name!r}")

# 4. IEEE 754 浮点数：0.1、0.2、0.3 的真实存储与四种正确用法
print("\n=== 4. IEEE 754 浮点数实测 ===")
sum_val = 0.1 + 0.2
print(f"0.1       -> hex={0.1.hex()} | 精确值={Decimal(0.1)}")
print(f"0.2       -> hex={0.2.hex()} | 精确值={Decimal(0.2)}")
print(f"0.3       -> hex={0.3.hex()} | 精确值={Decimal(0.3)}")
print(f"0.1 + 0.2 -> hex={sum_val.hex()} | 精确值={Decimal(sum_val)}")
print(f"直接 == 比较 : 0.1 + 0.2 == 0.3 -> {sum_val == 0.3}")
print(f"方式 1 isclose : {math.isclose(sum_val, 0.3, rel_tol=1e-9, abs_tol=1e-12)}")

# 方式 2：定点数整数缩放（例：单位 0.1 N·m）
torque_sum_dnm = 1 + 2
print(f"方式 2 整数缩放 : 1 + 2 = {torque_sum_dnm} (0.1 N·m), 显示={torque_sum_dnm / 10:.1f} N·m")

# 方式 3：Decimal（注意必须传字符串）
dec_ok = Decimal("0.1") + Decimal("0.2") == Decimal("0.3")
print(f"方式 3 Decimal('0.1') : 相等={dec_ok}")
print(f"反例 Decimal(0.1)     : {Decimal(0.1)}")

# 方式 4：Fraction 有理数
frac_ok = Fraction(1, 10) + Fraction(2, 10) == Fraction(3, 10)
print(f"方式 4 Fraction       : 相等={frac_ok}")

# 5. 常用符号实测（:、.、{{}}、_、r""、0x）
print("\n=== 5. 符号上手实测 ===")
baud_bps = 1_000_000
print(f"冒号格式 : |{42:>6}| |{42:<6}| |{42:^6}| |{baud_bps:,}| |{10:08b}|")
print(f"点号访问 : lower={model_name.lower()!r}, int_bits={(42).bit_length()}, type(0x0121)={type(0x0121)}")
print(f"花括号转义: {{literal}} -> 实际变量={channels}")
print("原始字符串 :", repr(r"C:\new\test.dll"), "vs 普通字符串:", repr("a\nb"))

