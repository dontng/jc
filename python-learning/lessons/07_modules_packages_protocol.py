"""第 07 章配套程序：模块与包导入、pyproject.toml 检查与 Protocol 接口解耦。

对应工程源码：
- pyproject.toml
- src/jc/__init__.py
- src/jc/core/driver/base.py

运行方式：
    python python-learning/lessons/07_modules_packages_protocol.py
"""

from __future__ import annotations

from pathlib import Path
import sys
from typing import Protocol

try:
    import tomllib  # Python 3.11+ 内置
except ModuleNotFoundError:
    tomllib = None  # type: ignore[assignment]


class SimpleBackend(Protocol):
    """只约定需要哪些方法，不要求实现类显式继承。"""

    def open_device(self) -> int: ...

    def close_device(self, handle: int) -> bool: ...


class DemoOkBackend:
    def open_device(self) -> int:
        return 0x1001

    def close_device(self, handle: int) -> bool:
        return handle == 0x1001


class DemoBusyBackend:
    def open_device(self) -> int:
        return 0

    def close_device(self, handle: int) -> bool:
        return False


def run_once(backend: SimpleBackend) -> str:
    handle = backend.open_device()
    if handle == 0:
        return "打开失败 (handle=0)"
    closed = backend.close_device(handle)
    return f"打开成功 (handle=0x{handle:X}), 关闭={closed}"


def inspect_jc_package() -> None:
    root = Path(__file__).resolve().parents[2]
    toml_path = root / "pyproject.toml"
    print("=== 1. 读取工程配置 pyproject.toml ===")
    raw = toml_path.read_text(encoding="utf-8")
    if tomllib is None:
        print(raw.strip())
    else:
        proj = tomllib.loads(raw)["project"]
        print(f"  name={proj['name']}, version={proj['version']}, requires-python={proj['requires-python']}")
        print(f"  scripts={proj.get('scripts', {})}")

    print("\n=== 2. 导入 src/jc/ 包并查看 driver 门面导出 ===")
    src_dir = str(root / "src")
    if src_dir not in sys.path:
        sys.path.insert(0, src_dir)

    import jc
    from jc.core import driver

    print(f"  jc 包路径       : {jc.__file__}")
    print(f"  driver 公开符号 : {len(driver.__all__)} 个 -> {driver.__all__[:5]} ...")


def main() -> int:
    inspect_jc_package()
    print("\n=== 3. Protocol 接口解耦演示 ===")
    print("  DemoOkBackend   ->", run_once(DemoOkBackend()))
    print("  DemoBusyBackend ->", run_once(DemoBusyBackend()))
    print(f"\n=== 4. 当前模块名 ===\n  __name__ = {__name__!r}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
