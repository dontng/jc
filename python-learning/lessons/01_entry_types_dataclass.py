"""第一讲配套可执行代码：入口约定、类型契约与不可变数据载体。

对应工程源码：
- src/jc/__main__.py
- src/jc/cli.py
- src/jc/core/driver/base.py

运行方式：
    python python-learning/lessons/01_entry_types_dataclass.py
    python python-learning/lessons/01_entry_types_dataclass.py --simulate-fail
"""

from __future__ import annotations

from dataclasses import FrozenInstanceError, dataclass
import sys


@dataclass(frozen=True)
class DeviceSummary:
    """不可变设备摘要：一旦构造，字段只读。"""

    hw_version: str
    can_channels: int
    hw_type: str
    serial_masked: str


@dataclass(frozen=True)
class OpenResult:
    """结构化执行结果：失败时 summary 允许为 None。"""

    ok: bool
    stage: str
    message: str
    summary: DeviceSummary | None = None


def build_result(simulate_fail: bool) -> OpenResult:
    """根据开关构造成功或失败结果，演示无 new 实例化与默认参数 None。"""
    if simulate_fail:
        return OpenResult(
            ok=False,
            stage="open",
            message="模拟打开失败：未获得有效设备句柄 (0)",
        )

    summary = DeviceSummary(
        hw_version="V1.00",
        can_channels=1,
        hw_type="USBCANFD-100U (DEMO)",
        serial_masked="MO***45",
    )
    return OpenResult(
        ok=True,
        stage="done",
        message="打开、读取并关闭成功",
        summary=summary,
    )


def demonstrate_immutability(summary: DeviceSummary) -> None:
    """验证 frozen=True 的运行期保护：尝试修改字段必然触发异常。"""
    try:
        # 类型检查器与运行期都会阻止对 frozen dataclass 字段重新赋值
        summary.can_channels = 2  # type: ignore[misc]
    except FrozenInstanceError as exc:
        print(f"[immutable] 修改只读字段被拦截: {type(exc).__name__}: {exc}")


def main(argv: list[str] | None = None) -> int:
    """主入口：既可读取系统命令行参数，也可由测试直接传入 argv 列表。"""
    args = sys.argv[1:] if argv is None else argv
    simulate_fail = "--simulate-fail" in args

    print(f"[entry] __name__={__name__!r} args={args}")
    result = build_result(simulate_fail=simulate_fail)

    if result.summary is not None:
        s = result.summary
        print(f"[info] hw_type={s.hw_type!r} channels={s.can_channels} hw={s.hw_version} serial={s.serial_masked}")
        demonstrate_immutability(s)
    else:
        print("[info] summary 为 None，跳过设备详情打印")

    tag = "OK" if result.ok else "FAIL"
    print(f"[{tag}][{result.stage}] {result.message}")
    return 0 if result.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
