"""允许通过 `python -m jc` 直接运行上位机命令行入口。"""

from jc.cli import main

if __name__ == "__main__":
    raise SystemExit(main())
