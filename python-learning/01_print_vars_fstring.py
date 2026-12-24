"""第 01 阶：从 Hello, world! 到变量、进制与 f-string 格式化输出。

学完本文件，你可以直接看懂 python/exp01_device_open.py 的：
- 第 26–32 行：设备类型与状态常量（ZCAN_USBCANFD_100U = 42 等）
- 第 322、338–346 行：f-string 打印环境与设备摘要

运行方式：
    python python-learning/01_print_vars_fstring.py
"""

# 1. 最基本的输出：print() 把括号里的内容显示到屏幕
print("Hello, world!")

# 2. 变量与常见类型：整数(int)、十六进制整数、字符串(str)、布尔值(bool)
#    在上位机代码里，全大写名字通常表示“约定不要随便改的常量”。
ZCAN_USBCANFD_100U = 42
STATUS_OK = 1
raw_version = 0x0121  # 0x 开头表示 16 进制整数，等价于十进制 289
hw_type = "USBCANFD-100U"
is_open = True

print("设备类型号 =", ZCAN_USBCANFD_100U)
print("raw_version 十进制 =", raw_version, "十六进制 =", hex(raw_version))
print("是否打开 =", is_open)

# 3. f-string：在引号前加 f，大括号 {} 里可以直接塞变量或表达式
#    exp01 里几乎所有日志都是这样拼出来的。
print(f"[env] device_type={ZCAN_USBCANFD_100U} status_ok={STATUS_OK}")

# 4. 格式说明符（exp01 里最常用的两个）：
#    - {value!r}   : 用 repr 形式打印字符串（会带上引号，方便一眼看出首尾有没有多余空格）
#    - {num:02X}   : 转成至少 2 位的大写 16 进制，不足两位左边补 0
minor_hex = 0x02
print(f"[info] hw_type={hw_type!r} minor=0x{minor_hex:02X}")

# 5. 动手改一处（验证理解）：
#    (1) 把 raw_version 改成 0x0100，看看 hex(raw_version) 输出什么。
#    (2) 把 hw_type 改成 "USBCANFD-100U  "（末尾加两个空格），对比 {hw_type} 和 {hw_type!r} 的区别。
#    (3) 故意去掉第 30 行引号前面的字母 f，再运行一次，看看屏幕会打印什么。
