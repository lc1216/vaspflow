# -*- coding: utf-8 -*-
"""外部命令行工具的薄封装：统一可执行文件探测、返回码检查和超时处理。"""
import shutil
import subprocess


def run_vaspkit(cwd, input_text, timeout=300):
    """在 cwd 下以给定交互输入运行 vaspkit。

    返回 (ok, message)。找不到可执行文件、超时或返回码非 0 时 ok=False，
    调用方据此决定是跳过、告警还是中止，而不是静默继续或抛未捕获异常。
    """
    exe = shutil.which("vaspkit")
    if not exe:
        return False, "PATH 中找不到 vaspkit"
    try:
        res = subprocess.run(
            [exe], cwd=str(cwd), input=input_text, text=True,
            capture_output=True, timeout=timeout,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        return False, f"vaspkit 执行异常: {exc!r}"
    if res.returncode != 0:
        detail = (res.stderr or res.stdout or "").strip().splitlines()
        tail = detail[-1] if detail else ""
        return False, f"vaspkit 退出码 {res.returncode}" + (f": {tail}" if tail else "")
    return True, ""
