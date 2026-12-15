# -*- coding: utf-8 -*-
"""check 子命令共享的小工具（原先在 check_cpu / check_gpu / check_slurm 各有一份）。

统一在这里维护：命令行执行、主机名、Slurm 节点信息解析。
"""

import re
import subprocess


def _run(cmd, timeout=20):
    """执行命令并返回 stdout；失败/超时返回空串（不抛异常）。"""
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout).stdout
    except Exception:
        return ""


def _hostname():
    return _run(["hostname", "-s"]).strip() or "localhost"


def _slurm_node_info():
    """读取 `scontrol show node` 本机信息 -> 统一 dict。

    字段：
      gres_total / gres_alloc  GPU 张数（总计 / 已分配）
      cpu_alloc / cpu_total    CPU 核数（已分配 / 总计）
      load                     1 分钟负载（CPULoad）
    """
    info = {"gres_total": 0, "gres_alloc": 0, "cpu_alloc": 0,
            "cpu_total": 0, "load": None}
    out = _run(["scontrol", "show", "node", _hostname()])
    m = re.search(r"Gres=(\S*)", out)
    if m:
        mg = (re.search(r"gpu:[^:]*:(\d+)", m.group(1))
              or re.search(r"gpu:(\d+)", m.group(1)))
        if mg:
            info["gres_total"] = int(mg.group(1))
    m = re.search(r"AllocTRES=([^\n]*)", out)
    if m:
        mg = re.search(r"gres/gpu=(\d+)", m.group(1))
        if mg:
            info["gres_alloc"] = int(mg.group(1))
    m = re.search(r"CPUAlloc=(\d+)", out)
    if m:
        info["cpu_alloc"] = int(m.group(1))
    m = re.search(r"CPUTot=(\d+)", out)
    if m:
        info["cpu_total"] = int(m.group(1))
    m = re.search(r"CPULoad=([\d.]+)", out)
    if m:
        info["load"] = float(m.group(1))
    return info
