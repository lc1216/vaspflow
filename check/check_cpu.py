# -*- coding: utf-8 -*-
"""`check cpu` —— 报告物理核心/逻辑线程总数与当前占用。

数据来源：
  * /proc/stat    —— 实时忙闲采样（0.5 s 两次差分）
  * /proc/cpuinfo / lscpu —— 物理核心与超线程
  * scontrol show node / squeue —— Slurm 视角的核分配与各作业占用

非 Linux 或读取失败时自动退回 os.cpu_count()，不会报错。
"""

import os
import re
import subprocess
import time


def _run(cmd, timeout=20):
    try:
        return subprocess.run(cmd, capture_output=True, text=True,
                              timeout=timeout).stdout
    except Exception:
        return ""


def _hostname():
    return _run(["hostname", "-s"]).strip() or "localhost"


def _threads():
    return os.cpu_count() or 1


def _physical_cores():
    """物理核心数：优先 lscpu，其次 /proc/cpuinfo 的 core id + physical id。"""
    try:
        with open("/proc/cpuinfo", "r", encoding="utf-8", errors="ignore") as f:
            pairs = set()
            phys = core = None
            for line in f:
                if line.startswith("physical id"):
                    phys = line.split(":")[1].strip()
                elif line.startswith("core id"):
                    core = line.split(":")[1].strip()
                elif not line.strip():
                    if phys is not None and core is not None:
                        pairs.add((phys, core))
                    phys = core = None
            if pairs:
                return len(pairs)
    except OSError:
        pass
    try:
        import psutil
        n = psutil.cpu_count(logical=False)
        if n:
            return int(n)
    except Exception:
        pass
    return None


def _cpu_sample(interval=0.5):
    """采样 /proc/stat，返回 (busy_ratio, used_cores)。读不到返回 (None, None)。"""
    def snapshot():
        try:
            with open("/proc/stat", "r", encoding="utf-8") as f:
                first = f.readline().split()
            vals = [int(x) for x in first[1:]]
            idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
            total = sum(vals)
            return total, idle
        except OSError:
            return None, None

    t1, i1 = snapshot()
    if t1 is None:
        # 非 Linux（如 Windows）退回 psutil
        try:
            import psutil
            pct = psutil.cpu_percent(interval=interval)
            return pct / 100.0, pct / 100.0 * _threads()
        except Exception:
            return None, None
    time.sleep(interval)
    t2, i2 = snapshot()
    if t2 is None or t2 <= t1:
        return None, None
    dt = t2 - t1
    di = i2 - i1
    busy = max(0.0, (dt - di) / dt)
    return busy, busy * _threads()


def _slurm_node_info():
    info = {"cpu_alloc": 0, "cpu_total": 0, "load": None}
    out = _run(["scontrol", "show", "node", _hostname()])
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


def _top_jobs(limit=6):
    """本用户当前作业占用的核数（squeue 的 NumCPUs 列）。"""
    out = _run(["squeue", "-o", "%i|%j|%T|%C|%R"])
    rows = []
    for line in out.strip().splitlines()[1:]:
        parts = line.split("|")
        if len(parts) < 5:
            continue
        try:
            cpus = int(parts[3].strip())
        except ValueError:
            continue
        rows.append((parts[0].strip(), parts[1].strip(), parts[2].strip(),
                     cpus, parts[4].strip()))
    rows.sort(key=lambda r: -r[3])
    return rows[:limit]


def _top_procs(limit=5):
    out = _run(["ps", "-eo", "pcpu,user,comm", "--sort=-pcpu"])
    agg = {}
    for line in out.strip().splitlines()[1:]:
        parts = line.split(None, 2)
        if len(parts) < 3:
            continue
        try:
            pcpu = float(parts[0])
        except ValueError:
            continue
        user = parts[1]
        name = parts[2]
        if pcpu < 1.0:
            continue
        key = f"{name}({user})"
        agg[key] = agg.get(key, 0.0) + pcpu
    return sorted(agg.items(), key=lambda kv: -kv[1])[:limit]


def run_check_cpu(args=None):
    """打印 CPU 使用报告；返回 0。"""
    node = _hostname()
    threads = _threads()
    physical = _physical_cores()
    busy, used = _cpu_sample()
    slurm = _slurm_node_info()
    jobs = _top_jobs()
    procs = _top_procs()

    print("=" * 90)
    print(f" 🧠 CPU 使用情况  ➡️  {node}")
    print("-" * 90)
    if physical:
        print(f" 物理核心      : {physical} 个")
        ht = threads / physical if physical else 1
        grade = f"（超线程 {ht:.0f} 线程/核）" if ht >= 1.5 else "（无超线程）"
        print(f" 逻辑线程      : {threads} 个 {grade}")
    else:
        print(f" 逻辑线程      : {threads} 个（未能识别物理核心数）")

    if slurm["cpu_total"]:
        print(f" Slurm 分配    : {slurm['cpu_alloc']} / {slurm['cpu_total']} 核"
              f"（本节点 AllocTRES cpu）")

    if used is not None:
        idle = threads - used
        print(f" 实时占用      : {used:.1f} 核（{busy * 100:.1f}%）"
              f"，空闲 {idle:.1f} 核")
    else:
        print(f" 实时占用      : 无法采样 /proc/stat（当前系统不支持）")

    if slurm["load"] is not None:
        print(f" 系统负载      : {slurm['load']:.2f}（1 分钟平均，等于正在跑的核数）")

    if procs:
        print()
        print(" 占用 CPU 最多的进程：")
        for name, pcpu in procs:
            print(f"   · {name:<28s} {pcpu / 100:.1f} 核 ({pcpu:.0f}%)")

    if jobs:
        print()
        print(" 队列中的作业（NumCPUs）：")
        for row in jobs:
            jid, name, state, cpus = row[0], row[1], row[2], row[3]
            nodelist = row[4] if len(row) > 4 else "?"
            print(f"   · {jid:<8s} {state:<4s} {cpus:>4d} 核  {name:<20s} {nodelist}")

    print("=" * 90)
    return 0
