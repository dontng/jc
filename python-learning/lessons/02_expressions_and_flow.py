"""第 02 章配套程序：运算符、if/elif/else 分支与 for/while 循环。

运行方式：
    python python-learning/lessons/02_expressions_and_flow.py
"""

# 1. 算术与比较运算
print("=== 1. 算术与比较 ===")
print("5 / 2  =", 5 / 2)
print("5 // 2 =", 5 // 2)
print("5 % 2  =", 5 % 2)

speed_rpm = 80
in_range = -100 <= speed_rpm <= 100
print(f"speed_rpm={speed_rpm}, 是否在 [-100, 100] 安全区间: {in_range}")

# 2. if / elif / else 多分支
print("\n=== 2. 温度分级判断 ===")
for temp_c in (42.0, 68.5, 83.0):
    if temp_c >= 80.0:
        level = "过温停止"
    elif temp_c >= 60.0:
        level = "高温告警"
    else:
        level = "正常"
    print(f"  temp={temp_c:5.1f} C -> {level}")

# 3. for 循环 + break（模拟最多重试 3 次，第 2 次成功即停止）
print("\n=== 3. for 循环与 break ===")
connected = False
for attempt in range(1, 4):
    print(f"  第 {attempt} 次尝试打开设备...")
    if attempt == 2:
        print("  打开成功，提前结束重试")
        connected = True
        break
print("  最终连接状态:", connected)

# 4. continue（跳过无效采样点，累加有效值）
print("\n=== 4. continue 过滤异常采样 ===")
total = 0
valid_count = 0
for sample in (10, -1, 20, -1, 30):
    if sample < 0:
        continue  # 负数表示无效采样，跳过
    total += sample
    valid_count += 1
print(f"  有效采样数={valid_count}, 总和={total}, 均值={total / valid_count:.1f}")

# 5. while 循环（逐步减速直到停稳）
print("\n=== 5. while 循环逐步减速 ===")
current_rpm = 30
while current_rpm > 0:
    print(f"  当前转速={current_rpm} rpm")
    current_rpm -= 10
print("  已停稳 (0 rpm)")
