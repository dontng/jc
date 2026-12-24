"""第 05 阶：异常处理 try/except 与硬件资源清理 try/finally。

学完本文件，你可以直接看懂 src/jc/ 中的：
- mock.py / zlgcan.py：不满足前置条件时主动 raise 报错
- base.py 中的 open_inspect_close()：为什么 ZCAN_CloseDevice 必须放在 finally 里
- cli.py 中的 _run_open_command()：用 try/except 把加载失败变成清晰的错误提示和退出码 1

运行方式：
    python python-learning/05_try_finally_errors.py
"""


def fake_load_dll(exists: bool) -> str:
    if not exists:
        # raise 会立刻中断当前函数，把错误沿着调用链往上抛
        raise FileNotFoundError("找不到 zlgcan.dll（请检查路径和同级 kerneldlls）")
    return "loaded:zlgcan.dll"


def fake_open_read_close(read_ok: bool, read_crash: bool = False) -> None:
    handle = 0x1001
    print(f"1. 打开设备成功，获得句柄 0x{handle:X}")

    # 关键点：一旦设备打开成功，无论中间“读信息”是返回失败还是直接抛异常，
    # finally 代码块都一定会执行，防止句柄泄漏导致下次打不开设备。
    try:
        if read_crash:
            raise RuntimeError("模拟读取过程中意外崩溃")
        if not read_ok:
            print("2. 读取设备信息返回 STATUS_ERR (0)")
            return  # 即使这里提前 return，finally 依然会先执行！
        print("2. 读取设备信息成功 STATUS_OK (1)")
    finally:
        print(f"3. [finally] 必定执行关闭设备 0x{handle:X}")


print("=== 演示 A：try/except 拦截加载失败 ===")
try:
    fake_load_dll(exists=False)
except FileNotFoundError as exc:
    print(f"[FAIL][load] 捕获到预期错误: {exc}")

print("\n=== 演示 B：读取返回失败并提前 return，finally 仍关闭 ===")
fake_open_read_close(read_ok=False)

print("\n=== 演示 C：读取直接抛异常，finally 仍先关闭，再把异常抛给外层 ===")
try:
    fake_open_read_close(read_ok=True, read_crash=True)
except RuntimeError as exc:
    print(f"外层捕获到崩溃: {exc}")

# 4. 动手改一处（验证理解）：
#    (1) 在演示 B 里把 fake_open_read_close(read_ok=False) 改成 read_ok=True，观察输出顺序。
#    (2) 试着把 try/finally 拆掉，把“3. 关闭设备”直接写在 if not read_ok: return 后面，
#        再跑演示 B——你会亲眼看到“设备打开了但根本没关闭”的泄漏现场。
