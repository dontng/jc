# 第 08 章：字节、位运算与调用 C 动态库（`ctypes`）

- **本章目标**：学会处理硬件通信中最基础的十六进制、位运算、原始字节串 `bytes`，以及用 `ctypes` 在 Python 里精确对应 C 语言结构体并调用 Windows DLL。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)
- **配套可执行代码**：[08_bytes_bits_and_ctypes.py](08_bytes_bits_and_ctypes.py)

```bash
python python-learning/lessons/08_bytes_bits_and_ctypes.py
```

---

## 1. 十六进制与位运算

硬件协议与驱动手册经常把多个小数值压在一个整数里。例如致远手册 V1.21（p.5）规定版本号是 16 位无符号整数，高 8 位是主版本、低 8 位是次版本，`0x0121` 代表 `V1.21`：

```python
raw = 0x0121
major = (raw >> 8) & 0xFF   # 右移 8 位，再只保留低 8 位 -> 1
minor = raw & 0xFF          # 直接只保留低 8 位 -> 0x21
text = f"V{major}.{minor:02X}"   # "V1.21"
```

- `>> 8`：向右移动 8 个二进制位（相当于去掉低 8 位）；
- `& 0xFF`：按位与掩码（`0xFF` 二进制是 `11111111`，只留下最低 8 位，其余清零）；
- `{minor:02X}`：按至少 2 位大写十六进制显示，不足两位补 `0`。

---

## 2. 原始字节 `bytes` 与文本 `str`

在计算机底层和 CAN 总线上流动的是**原始字节（`bytes`）**，而不是人类阅读的文字（`str`）。Python 把二者严格分开：

```python
raw_buf = b"USBCANFD-100U\x00GARBAGE"   # 前面带 b 表示字节串
```

C 语言的字符串遇到字节 `0x00`（`\x00`，称为 NUL 结束符）就代表结束了，固定长度数组后面可能残留未清零的旧数据。因此把 C 缓冲安全转为 Python 字符串需要三步：

```python
def decode_c_string(raw: bytes) -> str:
    before_nul = raw.split(b"\x00", 1)[0]              # 1. 在第一个 0x00 处截断
    return before_nul.decode("ascii", errors="replace").strip()  # 2. 解码并去空白
```

---

## 3. 用 `ctypes.Structure` 对应 C 结构体与内存对齐

Windows 下的 `zlgcan.dll` 是 C 语言编译出来的动态库。Python 看不到 `.h` 头文件，必须用标准库 `ctypes` 按完全相同的字段顺序和类型宽度在 Python 里重建一份结构体描述：

```python
class ZcanDeviceInfo(ctypes.Structure):
    _fields_ = [
        ("hw_Version", ctypes.c_ushort),     # 2 字节，偏移 0
        ("fw_Version", ctypes.c_ushort),     # 2 字节，偏移 2
        ("dr_Version", ctypes.c_ushort),     # 2 字节，偏移 4
        ("in_Version", ctypes.c_ushort),     # 2 字节，偏移 6
        ("irq_Num", ctypes.c_ushort),        # 2 字节，偏移 8
        ("can_Num", ctypes.c_ubyte),         # 1 字节，偏移 10
        ("str_Serial_Num", ctypes.c_char * 20),  # 20 字节，偏移 11..30
        ("str_hw_Type", ctypes.c_char * 40),     # 40 字节，偏移 31..70
        ("reserved", ctypes.c_ushort * 4),   # 8 字节，偏移 72..79（偏移 71 空出 1 字节对齐！）
    ]
```

**为什么要特别在意“内存对齐”？**  
前 8 个字段总共占 71 字节（偏移 `0..70`），但最后一个字段 `reserved` 是 2 字节整数数组，C 编译器默认会把它放到偶数偏移 `72` 上，在偏移 `71` 插入 **1 字节填充**，因此整个结构体是 **80 字节** 而不是 79 字节。这一布局已经与官方 x64 `zlgcan.h` 逐字段核对一致。

---

## 4. 惯用写法（Idiom）：显式声明 `argtypes` / `restype` 与 `byref`

调用 DLL 函数前，必须显式告诉 `ctypes` 每个参数和返回值的 C 类型，防止 64 位指针（句柄）被错误截断为 32 位整数：

```python
dll.ZCAN_OpenDevice.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_uint]
dll.ZCAN_OpenDevice.restype = ctypes.c_void_p

dll.ZCAN_GetDeviceInf.argtypes = [ctypes.c_void_p, ctypes.POINTER(ZcanDeviceInfo)]
dll.ZCAN_GetDeviceInf.restype = ctypes.c_uint
```

调用时用 **`ctypes.byref(info)`** 把结构体地址交给 DLL（相当于 C 里的 `&info`），让 DLL 把硬件信息直接填进 `info`。

---

## 问与答（Q&A）

**问：为什么 Python 和 `zlgcan.dll` 必须同为 64 位（或同为 32 位）？**  
答：64 位进程无法加载 32 位 DLL（反之亦然），Windows 会直接拒绝加载并报错。`struct.calcsize("P") * 8` 可以立刻查出当前 Python 是 64 位还是 32 位。

**问：如果我漏写了 `restype = ctypes.c_void_p` 会怎样？**  
答：`ctypes` 默认认为 C 函数返回 32 位 `int`。在 64 位 Windows 上，设备句柄如果超过 32 位范围就会被截断，后面把残缺句柄传给 `GetDeviceInf` / `CloseDevice` 会失败甚至崩溃。

---

## 动手练习

1. 运行 [08_bytes_bits_and_ctypes.py](08_bytes_bits_and_ctypes.py)，逐行核对 9 个字段的偏移是否为 `0, 2, 4, 6, 8, 10, 11, 31, 72`。
2. 取消脚本中 `# _pack_ = 1` 的注释再运行一次，观察总大小从 `80` 变为 `79`、`reserved` 偏移从 `72` 变为 `71`（然后再注释回去）。
3. 打开 [src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py) 从头读到尾，确认你已经能看懂它的每一行。
