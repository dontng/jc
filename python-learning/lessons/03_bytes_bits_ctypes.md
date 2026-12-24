# 第三讲：位运算、字节串（`bytes`）与 `ctypes` 内存布局

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)（版本号与脱敏工具）、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)（结构体与 DLL 绑定）
- **配套可执行代码**：[03_bytes_bits_ctypes.py](03_bytes_bits_ctypes.py)

```bash
python python-learning/lessons/03_bytes_bits_ctypes.py
```

---

## 1. 位运算与十六进制格式化

硬件手册与 CAN 报文通常以紧凑的二进制或十六进制位域编码信息。例如致远手册 V1.21（p.5）规定版本号为 16 位无符号整数 `USHORT`，`0x0121` 表示 `V1.21`：

```python
major = (raw >> 8) & 0xFF
minor = raw & 0xFF
f"V{major}.{minor:02X}"
```

- `raw >> 8`：算术右移 8 位，将高字节移至低字节位置；
- `& 0xFF`：按位与掩码，屏蔽高阶位，仅保留最低 8 位；
- `{minor:02X}`：按至少 2 位大写十六进制格式化，不足两位左侧补 `0`（例如 `0x02` 输出为 `"02"`）。

---

## 2. 原始字节（`bytes`）与文本（`str`）的严格区分

Python 3 将“内存/总线上的原始字节序列 `bytes`”与“人类可读的 Unicode 文本 `str`”严格区分为两种类型：

- `bytes` 字面量以 `b` 为前缀，例如 `b"USBCANFD-100U\x00\xff"`；
- C 语言字符串以 `NUL` 字节（`0x00`）作为结束符，固定长度缓冲区（如 `char[40]`）在 `\x00` 之后可能残留未清零的脏字节。

因此 `decode_c_string(raw: bytes) -> str` 分三步处理：
1. `raw.split(b"\x00", 1)[0]`：在第一个 `0x00` 处截断，丢弃尾部残留字节；
2. `.decode("ascii", errors="replace")`：将字节序列解码为 `str`，非法字节替换为占位符而不崩溃；
3. `.strip()`：去除首尾空白。

随后，脱敏函数 `mask_serial` 通过字符串切片 `cleaned[:2]`（前 2 字符）与 `cleaned[-2:]`（后 2 字符）隐藏中间字符，避免真实设备序列号进入日志或公开记录。

---

## 3. `ctypes.Structure`、内存对齐与 DLL 签名绑定

当 Python 直接调用 C 编写的 Windows 动态库（`zlgcan.dll`）时，解释器无法读取 `.h` 头文件，必须通过 `ctypes` 显式重建两类 ABI 契约：

1. **结构体内存布局（`ctypes.Structure`）**：
   在 `_fields_` 中按 C 结构体成员声明顺序与精确宽度类型（`c_ushort`、`c_ubyte`、`c_char * 20` 等）定义字段。C 编译器默认按成员对齐要求插入填充字节（padding）：
   - `ZCAN_DEVICE_INFO` 的前 8 个字段占偏移 `0..70`（共 71 字节）；
   - 最后一个字段 `reserved` 为 `c_ushort * 4`（要求 2 字节对齐），因此偏移 `71` 处自动填充 1 字节，`reserved` 实际从偏移 `72` 开始，结构体总大小为 **80 字节**。
   - 若定义错一个字段宽度或对齐方式，DLL 写入内存时会发生偏移错位甚至内存破坏。

2. **函数参数/返回类型与按引用传递**：
   - `argtypes` / `restype` 显式声明 C 函数签名（如 `c_void_p` 表示句柄指针，`POINTER(ZcanDeviceInfo)` 表示结构体指针）；
   - `ctypes.byref(info)` 等价于 C 中的 `&info`，将结构体内存地址传给 DLL 由其原地填充。

---

## 动手验证

1. 运行 [03_bytes_bits_ctypes.py](03_bytes_bits_ctypes.py)，核对输出的 9 个字段偏移是否为 `0, 2, 4, 6, 8, 10, 11, 31, 72`，并观察偏移 `71` 的 1 字节填充。
2. 在脚本的 `DemoZcanDeviceInfo` 类中临时取消 `_pack_ = 1` 的注释并重新运行，对比结构体总大小从 `80` 变为 `79`、`reserved` 偏移从 `72` 变为 `71`（这正是 C 语言 `#pragma pack(1)` 的直接效果）。
3. 尝试将 `raw_c_buf` 中的 `\x00` 删除，观察解码输出如何把尾部垃圾字节一并带出。
