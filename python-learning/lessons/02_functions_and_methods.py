"""第二讲配套可执行代码：函数/方法的 5 种写法、参数传递与早返回简化。

对应工程源码：
- src/jc/core/driver/base.py
- src/jc/core/driver/mock.py

运行方式：
    python python-learning/lessons/02_functions_and_methods.py
"""

from __future__ import annotations


# 1. 模块级函数：无内部状态，无需套进类里
def format_bcd_version(raw: int) -> str:
    major = (raw >> 8) & 0xFF
    minor = raw & 0xFF
    return f"V{major}.{minor:02X}"


# 2. 包含实例方法、@classmethod、@staticmethod 的完整示例
class AdapterProfile:
    KNOWN_TYPES = {"100U": 42, "200U": 41, "MINI": 43}

    def __init__(self, name: str, type_code: int) -> None:
        self.name = name
        self.type_code = type_code

    def describe(self) -> str:
        """实例方法：访问 self 上的状态。"""
        return f"AdapterProfile(name={self.name!r}, type_code={self.type_code})"

    @classmethod
    def from_model_name(cls, model: str) -> AdapterProfile:
        """类方法：作为备选构造器（对标 Java 静态工厂方法）。"""
        key = model.upper()
        if not cls.is_supported(key):
            raise ValueError(f"不支持的型号: {model!r}")
        return cls(name=key, type_code=cls.KNOWN_TYPES[key])

    @staticmethod
    def is_supported(model: str) -> bool:
        """静态方法：逻辑归属本类，但不读取 self 或 cls 状态。"""
        return model.upper() in AdapterProfile.KNOWN_TYPES


# 3. `*` 之后强制使用关键字参数，防止相邻整型参数传反
def make_channel_config(*, abit_bps: int, dbit_bps: int, listen_only: bool = True) -> dict[str, int | bool]:
    return {"abit_bps": abit_bps, "dbit_bps": dbit_bps, "listen_only": listen_only}


# 4. 可变参数透传演示
def log_event(stage: str, *tags: str, **fields: object) -> str:
    tag_part = ",".join(tags) if tags else "-"
    kv_part = " ".join(f"{k}={v!r}" for k, v in fields.items())
    return f"[{stage}][{tag_part}] {kv_part}"


# 5. 早返回（Guard Clause）对比深层嵌套
def check_port_flat(raw: int | None) -> str:
    if raw is None:
        return "err:missing"
    if raw <= 0:
        return "err:non_positive"
    return f"ok:{raw}"


# 6. 默认参数安全写法（避免使用 `items=[]`）
def append_frame_id(frame_id: int, items: list[int] | None = None) -> list[int]:
    target = [] if items is None else items
    target.append(frame_id)
    return target


def main() -> int:
    print("=== 1. 模块级函数 ===")
    print("  0x0121 ->", format_bcd_version(0x0121))

    print("\n=== 2. 实例方法 / @classmethod / @staticmethod ===")
    print("  is_supported('100u') ->", AdapterProfile.is_supported("100u"))
    p = AdapterProfile.from_model_name("100u")
    print("  describe()           ->", p.describe())

    print("\n=== 3. lambda 用于单表达式排序键 ===")
    pairs = [("MINI", 43), ("200U", 41), ("100U", 42)]
    sorted_pairs = sorted(pairs, key=lambda item: item[1])
    print("  按类型号排序 ->", sorted_pairs)

    print("\n=== 4. 强制关键字参数与 *args / **kwargs ===")
    cfg = make_channel_config(abit_bps=1_000_000, dbit_bps=5_000_000)
    print("  config ->", cfg)
    try:
        make_channel_config(1_000_000, 5_000_000)  # type: ignore[misc]
    except TypeError as exc:
        print(f"  位置传参被拦截: {exc}")
    print("  log_event ->", log_event("open", "mock", "exp01", device_type=42, index=0))

    print("\n=== 5. 早返回与安全默认参数 ===")
    print("  check_port_flat ->", [check_port_flat(v) for v in (None, 0, 42)])
    print("  第一次调用 ->", append_frame_id(0x100))
    print("  第二次调用 ->", append_frame_id(0x200), "（未相互污染）")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
