"""第六讲配套可执行代码：模块与包、sys.path、__init__.py 门面与 pyproject.toml 检查。

对应工程源码：
- pyproject.toml
- src/jc/__init__.py
- src/jc/core/driver/__init__.py

运行方式：
    python python-learning/lessons/06_modules_and_packages.py
"""

from __future__ import annotations

from pathlib import Path
import sys

try:
    import tomllib  # Python 3.11+ 标准库内置
except ModuleNotFoundError:
    tomllib = None  # type: ignore[assignment]


def inspect_project_root() -> Path:
    """定位仓库根目录（本脚本位于 python-learning/lessons/ 下，向上 2 级）。"""
    return Path(__file__).resolve().parents[2]


def show_pyproject_summary(root: Path) -> None:
    print("=== 1. 读取 pyproject.toml（对标 Maven pom.xml）===")
    toml_path = root / "pyproject.toml"
    raw_text = toml_path.read_text(encoding="utf-8")
    if tomllib is None:
        print("  (当前 Python < 3.11，无内置 tomllib，直接打印原始内容)")
        print(raw_text)
        return
    data = tomllib.loads(raw_text)
    project = data["project"]
    print(f"  name            = {project['name']}")
    print(f"  version         = {project['version']}")
    print(f"  requires-python = {project['requires-python']}")
    print(f"  scripts         = {project.get('scripts', {})}")


def show_package_import(root: Path) -> None:
    print("\n=== 2. 包导入路径与 __init__.py 门面导出 ===")
    src_dir = str(root / "src")
    already_in_path = src_dir in sys.path
    print(f"  src 是否已在 sys.path: {already_in_path}")
    if not already_in_path:
        sys.path.insert(0, src_dir)

    import jc
    from jc.core import driver

    print(f"  jc 包位置         : {jc.__file__}")
    print(f"  jc 版本           : {jc.__version__}")
    print(f"  driver 模块位置   : {driver.__file__}")
    print(f"  driver 公开导出数 : {len(driver.__all__)} -> {driver.__all__[:5]} ...")


def show_module_identity() -> None:
    print("\n=== 3. 当前模块与命名空间 ===")
    print(f"  __name__ = {__name__!r}")
    print(f"  __file__ = {Path(__file__).name!r}")


def main() -> int:
    root = inspect_project_root()
    print(f"仓库根目录: {root}\n")
    show_pyproject_summary(root)
    show_package_import(root)
    show_module_identity()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
