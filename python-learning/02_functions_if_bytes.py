"""第 02 阶：函数 def、条件判断 if、位运算、bytes 字节串与切片。

学完本文件，你可以直接看懂 python/exp01_device_open.py 的：
- 第 89–94 行：format_bcd_version（位运算把 0x0121 拆成 V1.21）
- 第 96–98 行：decode_c_string（把 C 字符数组 bytes 转成 Python 字符串）
- 第 101–108 行：mask_serial（字符串切片给序列号脱敏）

运行方式：
    python python-learning/02_functions_if_bytes.py
"""


# 1. 函数定义：def 函数名(参数: 类型) -> 返回类型:
#    冒号后面的类型标注（raw: int、-> str）给人和编辑器看，让输入输出一目了然。
def format_bcd_version(raw: int) -> str:
    # 0x0121 在二进制里高 8 位是 0x01，低 8 位是 0x21：
    # - raw >> 8 把高 8 位右移到低位
    # - & 0xFF   只保留最低 8 位
    major = (raw >> 8) & 0xFF
    minor = raw & 0xFF
    return f"V{major}.{minor:02X}"


# 2. bytes（字节串）与 str（字符串）的区别：
#    - C 语言 / CAN 报文给我们的都是原始字节 bytes（前面带 b，如 b"ABC\x00\x00"）
#    - 终端显示、日志处理用的是文本 str（如 "ABC"）
def decode_c_string(raw: bytes) -> str:
    # C 字符串遇到 '\0' (0x00) 就结束：
    # split(b"\x00", 1)[0] 取第一个 NUL 字节之前的内容，再 decode("ascii") 变文本
    before_nul = raw.split(b"\x00", 1)[0]
    return before_nul.decode("ascii", errors="replace").strip()


# 3. if 提前返回（卫语句）+ 字符串切片：
#    cleaned[:2]  取前 2 个字符
#    cleaned[-2:] 取后 2 个字符
def mask_serial(serial: str) -> str:
    cleaned = serial.strip()
    if not cleaned:
        return "<empty>"
    if len(cleaned) <= 4:
        return "****"
    return f"{cleaned[:2]}***{cleaned[-2:]}"


print("0x0100 ->", format_bcd_version(0x0100))
print("0x0121 ->", format_bcd_version(0x0121))

raw_c_buf = b"USBCANFD-100U\x00garbage_after_nul"
print("C 字节缓冲解码 ->", repr(decode_c_string(raw_c_buf)))

print("脱敏 MOCKSN00012345 ->", mask_serial("MOCKSN00012345"))
print("脱敏 1234           ->", mask_serial("1234"))
print("脱敏 空字符串        ->", mask_serial("   "))

# 4. 动手改一处（验证理解）：
#    (1) 传 0x020A 给 format_bcd_version，先手算结果再运行验证。
#    (2) 把 raw_c_buf 里的 \x00 删掉，看 decode_c_string 会多打出什么。
#    (3) 故意把 mask_serial 的 cleaned[:2] 改成 cleaned[:3]，看脱敏输出怎么变化。
