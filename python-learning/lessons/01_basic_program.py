"""第 01 章配套程序：Python 程序的基本形式、变量、基本类型与输出。

运行方式：
    python python-learning/lessons/01_basic_program.py
"""

# 1. 常量约定（全大写）与普通变量（小写 + 下划线）
DEVICE_TYPE_100U = 42
STATUS_OK = 1

model_name = "USBCANFD-100U"
channels = 1
target_rpm = 60.0
gear_ratio = 6.0
is_connected = False
device_info = None  # 尚未读取到设备信息时，用 None 表示空

# 2. 简单计算与输出
output_rpm = target_rpm / gear_ratio

print("=== 基本输出 ===")
print("型号:", model_name, "通道数:", channels)
print("是否已连接:", is_connected, "当前设备信息:", device_info)

# 3. 查看类型与显式类型转换
print("\n=== 类型与转换 ===")
print("DEVICE_TYPE_100U 的类型:", type(DEVICE_TYPE_100U))
print("target_rpm 的类型:", type(target_rpm))
print("model_name 的类型:", type(model_name))
print("is_connected 的类型:", type(is_connected))

text_num = "42"
parsed_num = int(text_num)
print("字符串 '42' 转整数后加 1 =", parsed_num + 1)

# 4. 惯用写法：f-string 格式化
print("\n=== f-string 格式化 ===")
print(f"设备={model_name} (类型号={DEVICE_TYPE_100U}, 状态常量={STATUS_OK})")
print(f"电机转速={target_rpm:.1f} rpm, 减速比={gear_ratio:.1f}, 输出端转速={output_rpm:.2f} rpm")
print(f"十进制 289 的十六进制表示: 0x{289:04X}")
