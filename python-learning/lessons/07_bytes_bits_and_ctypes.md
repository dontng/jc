# 第七讲：位运算、字节串（`bytes`）与 `ctypes` 内存布局

- **对应工程源码**：[src/jc/core/driver/base.py](../../src/jc/core/driver/base.py)（版本号与脱敏工具）、[src/jc/core/driver/zlgcan.py](../../src/jc/core/driver/zlgcan.py)（结构体与 DLL 绑定）
- **配套可执行代码**：[07_bytes_bits_and_ctypes.py](07_bytes_bits_and_ctypes.py)

```bash
python python-learning/lessons/07_bytes_bits_and_ctypes.py
```

---

## 1. 位运算与十六进制格式化

硬件手册与 CAN 报文通常以紧凑的二进制或十六进制位域编码信息。致远手册 V1.21（p.5）规定版本号为 16 位无符号整数 `USHORT`，`0x0121` 表示 `V1.21`：

```python
major = (raw >> 8) & 0xFF
minor = raw & 0xFF
f"V{major}.{minor:02X}"
```

- `raw >> 8`：右移 8 位，将高字节移至低字节位置；
- `& 0xFF`：按位与掩码，仅保留最低 8 位；
- `{minor:02X}`：至少 2 位大写十六进制格式化，不足两位左侧补 `0`（例如 `0x02` → `"02"`）。

---

## 2. 原始字节（`bytes`）与文本（`str`）的严格区分

Python 3 将“内存/总线上的原始字节序列 `bytes`”与“人类可读的 Unicode 文本 `str`”严格区分：

- `bytes` 字面量以 `b` 为前缀（如 `b"USBCANFD-100U\x00\xff"`）；
- C 字符串以 `NUL`（`0x00`）结尾，固定长度缓冲（如 `char[40]`）在 `\x00` 之后可能残留未清零的脏字节。

因此 `decode_c_string(raw: bytes) -> str` 按三步处理：
1. `raw.split(b"\x00", 1)[0]`：在首个 `0x00` 处截断，丢弃尾部残留；
2. `.decode("ascii", errors="replace")`：解码为 `str`，遇非法字节用占位符替代而不崩溃；
3. `.strip()`：去除首尾空白。

随后 `mask_serial` 通过切片 `cleaned[:2]` 与 `cleaned[-2:]` 脱敏中间字符，防止真实序列号进入日志或公开记录。

---

## 3. `ctypes.Structure`、内存对齐与 DLL 签名绑定

Java 调用本地库通常走 JNI / JNA；Python 直接调用 Windows 动态库（`zlgcan.dll`）时，解释器无法读取 `.h` 头文件，必须通过 `ctypes` 重建两类 ABI 契约：

1. **结构体内存布局（`ctypes.Structure`）**：
   在 `_fields_` 中按 C 成员顺序与精确宽度类型声明字段。C 编译器默认按对齐要求插入填充字节（padding）：
   - `ZCAN_DEVICE_INFO` 前 8 个字段占偏移 `0..70`（共 71 字节）；
   - `reserved` 为 `c_ushort * 4`（2 字节对齐），因此在偏移 `71` 自动填充 1 字节，`reserved` 实际从偏移 `72` 开始，总大小为 **80 字节**（已与官方 x64 `zlgcan.h` 对齐核对）。
2. **函数签名与按引用传递**：
   - `argtypes` / `restype` 显式声明 C 函数参数与返回类型（`c_void_p` 表示句柄指针，`POINTER(ZcanDeviceInfo)` 表示结构体指针）；
   - `ctypes.byref(info)` 等价于 C 中的 `&info`，将结构体地址传给 DLL 原地填充。

---

## 三关自检

1. **讲清**：说明为什么 `ZCAN_DEVICE_INFO` 的字段大小之和是 79 字节，但 `sizeof(ZcanDeviceInfo)` 却是 80 字节。
2. **改参**：在 [07_bytes_bits_and_ctypes.py](07_bytes_bits_and_ctypes.py) 中取消 `_pack_ = 1` 的注释，对比总大小（80 → 79）与 `reserved` 偏移（72 → 71）。
3. **排错**：将 `raw_c_buf` 中的 `\x00` 删掉，观察解码结果如何混入尾部脏字节。
