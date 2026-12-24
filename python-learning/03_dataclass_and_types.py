"""第 03 阶：@dataclass 数据载体、frozen=True 与 None（可选值）。

学完本文件，你可以直接看懂 python/exp01_device_open.py 的：
- 第 13、17 行：from __future__ import annotations 与 dataclass 导入
- 第 54–77 行：DeviceSummary 与 OpenExperimentResult
- 第 111–121 行：summarize_device_info 返回结构化摘要

运行方式：
    python python-learning/03_dataclass_and_types.py
"""

from __future__ import annotations

from dataclasses import dataclass


# 1. 为什么用 @dataclass？
#    如果一个函数要返回“硬件版本、固件版本、通道数、型号、脱敏序列号”，
#    用普通列表或 5 个零散变量很容易搞混顺序；
#    @dataclass 像 C 里的 struct：把相关字段打包成一个有名字的对象，并自动生成构造函数和打印格式。
#    frozen=True 表示“创建后不允许乱改字段”（只读记录，防止后面代码不小心改脏数据）。
@dataclass(frozen=True)
class DeviceSummary:
    hw_version: str
    can_channels: int
    hw_type: str
    serial_masked: str


# 2. Optional / X | None：
#    “打开失败”时根本读不到设备信息，所以 summary 允许为空（None），默认值就是 None。
@dataclass(frozen=True)
class OpenExperimentResult:
    ok: bool
    stage: str
    message: str
    summary: DeviceSummary | None = None


ok_summary = DeviceSummary(
    hw_version="V1.00",
    can_channels=1,
    hw_type="USBCANFD-100U (MOCK)",
    serial_masked="MO***45",
)
ok_result = OpenExperimentResult(
    ok=True,
    stage="done",
    message="打开、读取并关闭成功",
    summary=ok_summary,
)
fail_result = OpenExperimentResult(
    ok=False,
    stage="open",
    message="返回无效句柄 (0)",
    # 不传 summary 时，默认就是 None
)

print("成功结果:", ok_result)
print("失败结果:", fail_result)

# 3. 使用前先判断 `is not None`，这是工程里防空指针/AttributeError 的标准习惯
for item in (ok_result, fail_result):
    if item.summary is not None:
        print(f"[有摘要] 型号={item.summary.hw_type} 通道={item.summary.can_channels}")
    else:
        print(f"[无摘要] 停在阶段={item.stage} 原因={item.message}")

# 4. 动手改一处（验证理解）：
#    (1) 在文件末尾取消下面这行的注释并运行，看看 frozen=True 会报什么错（FrozenInstanceError）：
#        ok_summary.can_channels = 2
#    (2) 给 DeviceSummary 加一个新字段 fw_version: str，看看构造 ok_summary 时不传它会报什么错。
