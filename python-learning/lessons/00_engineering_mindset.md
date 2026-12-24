# 第零讲（工程设计）：项目结构、RESTful 落地与核心开发习惯

本讲结合 [src/jc/](../../src/jc/) 的真实结构，把三个常被空谈成口号的工程问题落到具体代码与场景里：**为什么按边界拆目录**、**没有 Web 需求时如何理解并复用 RESTful 规范**、以及**面对硬件与控制时必须守住的三个实战习惯**。

---

## 1. 项目结构：用变更场景检验边界，而不是背“依赖倒置”

### 反例：平铺脚本为什么一定会失控
早期如果把所有代码平铺在单个 `python/exp01_device_open.py` 里，前 50 行看起来最简单；但只要推进到实验 02–06，四个变化源会立刻撞在一起：
- 换硬件型号（100U → 200U 双通道）：要改驱动调用；
- 换交互壳（命令行 → PySide6 窗口 → 自动化测试脚本）：要改输入输出与线程；
- 换具体关节模组协议（不同 CAN ID、缩放系数、错误码）：要改编解码；
- 公开仓库与本地私有隔离：真实协议与 DLL 不能误提交到公开仓库。

如果这四类代码混在一个文件里，任何一次改动都会波及另外三块，且永远无法在不接真机的电脑上跑自动化测试。

### 正例：`jc` 当前的四层隔离与单向依赖

```text
外层入口（src/jc/cli.py / 未来的 ui/ / 未来的 REST 壳）
                    │  只调用内核公开 API
                    ▼
          核心内核（src/jc/core/，无 UI、无私有报文）
                    │  只依赖抽象契约（Protocol）
                    ▼
     具体实现（zlgcan.py / mock.py / 本地 private_adapters/）
```

- **检验标准**：现在删除 `src/jc/cli.py`，`src/jc/core/driver/` 依然能被 `tests/test_driver_open.py` 完整驱动并通过全部 8 项测试；未来替换 `MockZlgBackend` 为 `ZlgDllBackend`（或 200U 驱动），`open_inspect_close()` 一行不用改。
- **物理隔离**：`private_adapters/` 被 `.gitignore` 永久忽略，私有协议表、hooks 与厂商 DLL 留在本地挂载，不污染通用内核。

---

## 2. 没有 Web 需求时，如何真正理解并落地 RESTful？

在 Java Spring MVC 里接触 RESTful，很容易误以为“RESTful = 写网页”。实际上，**RESTful 是跨进程/跨语言的接口建模规范，与 HTML 网页无关**。对于 Python 上位机，应分三层落地：

### 2.1 先立红线：纯单机软件不要硬套 HTTP
如果当前程序只是单机 CLI 或本地桌面软件，不需要被其他进程或工控机远程调用，**绝不要为了“时髦”强行起一个 HTTP 服务器**——那只会平白引入端口占用、序列化开销和进程管理复杂度。

### 2.2 无 Web 时，把 RESTful 的三条规范迁移到本地代码

| RESTful 规范（HTTP 世界） | 本地 Python 上位机等价落点（无需 HTTP） |
|---|---|
| **资源建模**（`GET /devices/0`） | 按对象组织子命令与模块（`jc open` → 将来 `jc device info`、`jc channel listen`），而非平铺 `step1.py`、`run2.py`。 |
| **幂等性区分**（`PUT` 幂等 vs `POST` 非幂等） | 控制指令严格区分**绝对设定**与**相对增量**：`set_target_rpm(100)` 幂等（总线重发一次仍是 100 rpm）；`move_delta(+10°)` 非幂等（通信重发一次会多转 10°，极危险）。 |
| **统一状态码与响应体**（`2xx`/`4xx`/`5xx` + JSON） | 函数统一返回不可变结果对象 [`OpenResult`](../../src/jc/core/driver/base.py)（含 `ok`、`stage`、`message`、`summary`），一眼区分调用参数错（`load`）还是硬件/总线错（`open` / `get_info`）。 |

### 2.3 真需要跨进程/远程控制时，如何零改动挂上 REST 壳？
当产线自动化脚本（另一台电脑、C# 或 LabVIEW）需要远程调用你的上位机，或采用“本地后端守硬件 + 独立前端”架构时，因为 `src/jc/core/` 是无界面内核，在 Python 中只需用 **FastAPI** 写约 **20 行薄壳**即可直接复用全部驱动逻辑（对比 Spring MVC 的 `@RestController` + `@GetMapping`）：

```python
from fastapi import FastAPI, HTTPException
from jc.core.driver import MockZlgBackend, open_inspect_close

app = FastAPI(title="jc host API")

@app.get("/devices/{device_index}")
def inspect_device(device_index: int):
    # 直接复用无界面内核，不重写任何驱动与清理逻辑
    backend = MockZlgBackend(scenario="ok")
    result = open_inspect_close(backend, device_index=device_index)

    if not result.ok:
        # 责任划分：索引/参数问题归 404，底层硬件读取故障归 503
        status_code = 404 if result.stage == "open" else 503
        raise HTTPException(status_code=status_code, detail=result.message)

    return result  # 自动将 dataclass 序列化为 JSON 返回 (HTTP 200)
```

**结论**：Web 框架永远只是最外层的一张薄皮。现阶段 `jc` 不安装 FastAPI、不写 HTTP；守住 `src/jc/core/` 的纯洁性，未来接 UI、接 CLI、接 REST 都是 20 行适配的事。

---

## 3. 面对硬件与控制系统的三个实战习惯

1. **先写“失败与清理”，再写“成功”**
   在 [open_inspect_close](../../src/jc/core/driver/base.py) 中，成功路径只有 3 行；真正决定程序能不能交付的是其余分支：无效句柄直接返回不误关、读取失败或抛异常时 `finally` 必定调用 `close_device` 防止句柄泄漏、关闭失败单独暴露。面对真实硬件，默认任何一步都可能在中途失败。
2. **首行输出即诊断证据（可观察性）**
   `jc open` 启动首行固定打印 `[env] platform=... python_bits=... struct_size=...`。当 Windows 现场出现 32/64 位不匹配或 `ZCAN_DEVICE_INFO` 对齐错位时，看第一行就能定位，不需要猜。
3. **架构先行，实现延迟抽象**
   在 [docs/architecture.md](../../docs/architecture.md) 中锁定未来模块位置与依赖方向，但在代码里**绝不提前建空目录和空抽象层**（如尚未做到实验 03 就不建空 `codec/`）。等第二个真实设备或第二条协议出现时，再把共性抽出来——让抽象从真实痛点里长出来。
