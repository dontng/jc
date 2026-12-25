# 第 08 章：字节、位运算与调用 C 动态库（`ctypes`）

- **本章目标**：彻底看懂位运算与十六进制掩码、字节序与 `bytes`/`str` 转换、`ctypes.Structure` 的内存对齐规则，以及为什么调用 DLL 前必须写清 `argtypes`、`restype` 和 `ctypes.byref()`。
- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)
- **配套可执行代码**：[08_bytes_bits_and_ctypes.py](08_bytes_bits_and_ctypes.py)

```bash
python python-learning/lessons/08_bytes_bits_and_ctypes.py
```

---

## 1. 十六进制与位运算全景

硬件寄存器、驱动手册和 CAN 报文经常把多个字段“压”进一个整数的二进制位里。每 **1 位十六进制**正好对应 **4 位二进制**（`0xF = 1111`，`0xFF = 1111 1111 = 1 字节`），所以用十六进制看字节比十进制直观得多。

### 1.1 常用位运算符速查

| 运算符 | 名称 | 示例（按 8 位看） | 常见用途 |
|---|---|---|---|
| `&` | 按位与（同 1 为 1） | `0x5A & 0x0F` → `0x0A` | **掩码取值**：只保留关心的几位，其余清零 |
| `\|` | 按位或（有 1 为 1） | `0x50 \| 0x0A` → `0x5A` | **置位/拼接**：把某几位置 1 或拼合字段 |
| `^` | 按位异或（不同为 1） | `0x0F ^ 0x03` → `0x0C` | 翻转指定位、简易校验 |
| `~` | 按位取反 | `~0` → `-1`（Python 整数有符号无限长，配合 `& 0xFF` 看低 8 位） | 构造反码掩码 |
| `>>` | 右移 | `0x0121 >> 8` → `0x01` | 把高字节移到最低位，方便读取 |
| `<<` | 左移 | `0x01 << 8` → `0x0100` | 把数值放到高字节位置，方便拼接 |

### 1.2 逐位拆解：`0x0121` 如何变成 `"V1.21"`

手册规定版本号是 16 位无符号整数，高 8 位是主版本、低 8 位是次版本：

```text
0x0121 二进制：0000 0001  0010 0001
               └─高 8 位─┘ └─低 8 位─┘
                 (0x01)      (0x21)
```

```python
raw = 0x0121
major = (raw >> 8) & 0xFF       # 右移 8 位得 0x01，再 & 0xFF 确保只留 8 位 -> 1
minor = raw & 0xFF              # 屏蔽掉高 8 位，只留低 8 位 -> 0x21 (十进制 33)
text = f"V{major}.{minor:02X}"  # 格式化为至少 2 位大写十六进制 -> "V1.21"
```

- **陷阱**：如果这里漏写了 `:02X` 而直接写 `f"V{major}.{minor}"`，`0x21` 会按十进制打印成 `33`（错变成 `V1.33`）；`0x02` 会丢掉前导零变成 `V1.2`。

---

## 2. 原始字节 `bytes`、文本 `str` 与字节序

在底层内存和总线上流动的是 **`bytes`（由 `0..255` 整数构成的不可变字节序列）**，而人类阅读的是 **`str`（Unicode 文本）**。Python 严格区分两者，绝不混用：
- `b"ABC"` 是 `bytes`（长度为 3，元素 `b"ABC"[0]` 是整数 `65`）；
- `"ABC"` 是 `str`（字符序列）。
- `str -> bytes` 叫 **编码**（`.encode("utf-8")`）；`bytes -> str` 叫 **解码**（`.decode("ascii", errors="replace")`）。其中 `errors="replace"` 表示遇到乱码字节时替换为 Unicode 替换字符（U+FFFD），而不是让整个程序崩溃。

### 2.1 为什么要做 NUL（`\x00`）截断？
C 语言的字符串没有单独存长度，而是约定**遇到第一个字节 `0x00`（`\x00`，NUL 结束符）就代表字符串结束**。固定 40 字节的数组里，有效名字 `"USBCANFD-100U"` 后面可能残留未清零的历史脏字节。因此解码步骤固定为两步：

```python
def decode_c_string(raw: bytes) -> str:
    before_nul = raw.split(b"\x00", 1)[0]                         # 1. 只取第一个 0x00 之前
    return before_nul.decode("ascii", errors="replace").strip()   # 2. 解码并去掉首尾空白
```

（`split(sep, 1)` 里的 `1` 表示**最多切一刀**，找到第一个 `\x00` 就停，既省开销又语义明确。）

### 2.2 字节序（Endianness）
运行 [08_bytes_bits_and_ctypes.py](08_bytes_bits_and_ctypes.py) 时，你会看到 `hw_Version = 0x0100`、`fw_Version = 0x0121` 对应的前 4 个内存字节是：

```text
00 01 21 01
```

低字节在前、高字节在后——这就是 x86/x64 Windows 架构使用的**小端序（Little-Endian）**。记住它，以后对着逻辑分析仪或十六进制报文看多字节整数字段就不会把 `00 01` 误读成 `0x0001`。

---

## 3. 用 `ctypes.Structure` 精确对应 C 结构体

Python 无法直接读取 C 语言的 `.h` 头文件，因此必须用标准库 `ctypes` 按**完全相同的字段顺序、类型宽度与对齐方式**重建结构体描述：

| `ctypes` 类型 | 对应 C 类型 | 常见宽度（Windows x64） |
|---|---|---|
| `ctypes.c_ubyte` | `unsigned char` / `uint8_t` | 1 字节 |
| `ctypes.c_ushort` | `unsigned short` / `uint16_t` | 2 字节 |
| `ctypes.c_uint` | `unsigned int` / `uint32_t` | 4 字节 |
| `ctypes.c_char * 20` | `char[20]` | 20 字节定长字符数组（这里的 `*` 表示“数组元素个数”，不是数字相乘） |
| `ctypes.c_void_p` | `void*`（指针 / 句柄） | 64 位下 8 字节，32 位下 4 字节 |

```python
class ZcanDeviceInfo(ctypes.Structure):
    _fields_ = [
        ("hw_Version", ctypes.c_ushort),        # 偏移 0, 大小 2
        ("fw_Version", ctypes.c_ushort),        # 偏移 2, 大小 2
        ("dr_Version", ctypes.c_ushort),        # 偏移 4, 大小 2
        ("in_Version", ctypes.c_ushort),        # 偏移 6, 大小 2
        ("irq_Num", ctypes.c_ushort),           # 偏移 8, 大小 2
        ("can_Num", ctypes.c_ubyte),            # 偏移 10, 大小 1
        ("str_Serial_Num", ctypes.c_char * 20), # 偏移 11..30, 大小 20
        ("str_hw_Type", ctypes.c_char * 40),    # 偏移 31..70, 大小 40
        # 偏移 71：编译器插入 1 字节填充（padding）！
        ("reserved", ctypes.c_ushort * 4),      # 偏移 72..79, 大小 8
    ]
```

**为什么要特别注意内存对齐（Alignment）？**  
CPU 按字宽对齐读取内存更快，因此 C 编译器默认遵循规则：**宽度为 $N$ 字节的字段，必须放在 $N$ 的整数倍偏移上**。
- 前 8 个字段紧密排列共占 `71` 字节（`0..70`）；
- 第 9 个字段 `reserved` 的元素类型是 `c_ushort`（2 字节），不能放在奇数偏移 `71` 上，必须在偏移 `71` 处**空出 1 字节填充**，从偏移 `72` 开始放；
- 最终结构体总大小是 **`80` 字节**（而不是 `71 + 8 = 79`）。
- 只要有一个字段错位，后面读出来的序列号、型号、保留字段就全部错乱。这正是 [tests/test_driver_open.py](../../tests/test_driver_open.py) 用断言逐字段锁定偏移与 `sizeof == 80` 的原因。

---

## 4. 惯用写法（Idiom）：显式声明 `argtypes` / `restype` 与 `byref`

调用 DLL 函数前，必须把参数列表和返回值类型显式声明给 `ctypes`：

```python
dll.ZCAN_OpenDevice.argtypes = [ctypes.c_uint, ctypes.c_uint, ctypes.c_uint]
dll.ZCAN_OpenDevice.restype = ctypes.c_void_p

dll.ZCAN_GetDeviceInf.argtypes = [ctypes.c_void_p, ctypes.POINTER(ZcanDeviceInfo)]
dll.ZCAN_GetDeviceInf.restype = ctypes.c_uint
```

- **漏写 `restype = ctypes.c_void_p` 会怎样？** `ctypes` 默认假设所有 C 函数都返回 32 位 `int`。在 64 位 Windows 上，设备句柄如果超过 32 位范围就会被**静默截断**，随后传给 `GetDeviceInf` / `CloseDevice` 会失败甚至触发内存访问崩溃。
- **漏写 `argtypes` 会怎样？** 参数类型或宽度不匹配时不会提前报错，而是直接把错误的字节塞进 C 函数栈/寄存器里。
- **`ctypes.byref(info)` 是什么？** 相当于 C 语言里的取地址符 `&info`——把 `info` 结构体在内存中的地址交给 DLL，让 DLL 直接往这块内存里填入硬件信息（比 `ctypes.pointer(info)` 更轻量，适合只用于传递参数的场景）。

---

## 问与答（Q&A）

**问：为什么 Python 和 `zlgcan.dll` 必须同为 64 位（或同为 32 位）？**  
答：操作系统不允许 64 位进程加载 32 位动态库（反之亦然），会直接报错拒绝加载。用 `struct.calcsize("P") * 8` 可以立刻查出当前 Python 的指针位数（`8 * 8 = 64` 位或 `4 * 8 = 32` 位）。

**问：`bytes` 和 `bytearray` 有什么区别？**  
答：`bytes` 是不可变的（读出的数据帧、常量字节串）；如果需要在原地逐字节修改某个缓冲区，则用可变的 `bytearray`。

---

## 动手练习

1. 运行 [08_bytes_bits_and_ctypes.py](08_bytes_bits_and_ctypes.py)，逐项核对 9 个字段偏移是否为 `0, 2, 4, 6, 8, 10, 11, 31, 72`，并观察小端序前 4 字节 `00 01 21 01`。
2. 取消脚本中 `# _pack_ = 1` 的注释再运行一次，观察总大小从 `80` 变为 `79`、`reserved` 偏移从 `72` 变为 `71`（验证完毕记得注释回去）。
3. 打开 [src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py) 从头到尾走读一遍，确认已经能看懂它的每一个字段、声明和错误检查。
