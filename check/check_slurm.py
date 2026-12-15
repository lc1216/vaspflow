# -*- coding: utf-8 -*-
"""`check slurm` —— 报告当前 Slurm 任务及其执行目录。

输出内容：
  * 队列里的作业：JOBID / 用户 / 状态 / 已运行时间 / 分区 / 节点 / 作业名
  * 每个作业的**执行地址**（scontrol 的 WorkDir）与提交脚本
  * 资源：NumNodes / NumTasks / NumCPUs / gres 与输出日志路径
  * 执行目录的类型提示（neb/path、IS/FS、cdd/CONTCAR1 等）

用法：
  check slurm          只看自己的作业
  check slurm --all    看全部用户的作业
"""

import json
import os
import re
import subprocess
from ._common import _run, _hostname


def _squeue_rows(all_users=False):
    """-> [(jid, user, state, time, partition, nodes, name, nodelist)]"""
    out = _run(["squeue", "-h", "-o", "%i|%u|%T|%M|%P|%D|%j|%R"])
    me = os.environ.get("USER") or os.environ.get("LOGNAME") or ""
    rows = []
    for line in out.strip().splitlines():
        parts = line.split("|")
        if len(parts) < 8:
            continue
        if not all_users and me and parts[1].strip() != me:
            continue
        rows.append(tuple(p.strip() for p in parts[:8]))
    return rows


def _job_detail(jid):
    """-> dict(workdir, command, nodes, tasks, cpus, gres, stdout, partition)"""
    info = {
        "workdir": "", "command": "", "nodes": "", "tasks": "",
        "cpus": "", "gres": "", "stdout": "", "partition": "",
    }
    text = _run(["scontrol", "show", "job", jid])
    if not text:
        return info
    pat = {
        "workdir": r"WorkDir=(\S+)",
        "command": r"Command=(\S+)",
        "nodes": r"NumNodes=(\S+)",
        "tasks": r"NumTasks=(\S+)",
        "cpus": r"NumCPUs=(\d+)",
        "gres": r"Gres=(\S+)",
        "stdout": r"StdOut=(\S+)",
        "partition": r"Partition=(\S+)",
    }
    for key, pat_str in pat.items():
        m = re.search(pat_str, text)
        if m:
            info[key] = m.group(1)
    return info


def _dir_hint(workdir):
    """根据路径猜测这是哪一类计算目录。"""
    low = workdir.rstrip("/")
    base = os.path.basename(low)
    parent = os.path.basename(os.path.dirname(low))
    if re.match(r"^\d+$", base) and parent.endswith("_path") or parent == "path":
        return f"{parent}/{base}（NEB 图像）"
    if base.endswith("_path") or base == "path":
        return "NEB 路径段"
    if base in ("IS", "FS") or re.match(r"^TS_\d+$", base):
        return "NEB 端点"
    if base in ("CONTCAR1", "CONTCAR2"):
        return f"cdd 分量（{base}）"
    if base == "cdd":
        return "差分电荷密度"
    if base == "cohp":
        return "COHP"
    if base == "neb" or base.startswith("neb_multi"):
        return "NEB 工作目录"
    if base:
        return base
    return "?"


def run_check_slurm(args=None):
    """打印 Slurm 任务与执行地址；返回 0。"""
    args = list(args or [])
    all_users = any(a in ("--all", "-a", "all") for a in args)

    rows = _squeue_rows(all_users=all_users)
    as_json = "--json" in args
    if as_json:
        jobs = []
        for jid, user, state, tm, part, nodes, name, nodelist in rows:
            d = _job_detail(jid)
            jobs.append({"jobid": jid, "user": user, "state": state, "time": tm,
                         "partition": part, "nodes": nodes, "name": name,
                         "nodelist": nodelist, "workdir": d["workdir"],
                         "workdir_type": _dir_hint(d["workdir"]) if d["workdir"] else "",
                         "command": d["command"], "gres": d["gres"],
                         "num_cpus": d["cpus"], "stdout": d["stdout"]})
        print(json.dumps({"node": _hostname(), "all_users": all_users, "jobs": jobs},
                         ensure_ascii=False, indent=2))
        return 0
    print("=" * 90)
    print(f" 🖥️  Slurm 任务  ➡️  {_hostname()}"
          f"{'（全部用户）' if all_users else '（本用户）'}")
    print("-" * 90)

    if not rows:
        print("  当前队列为空。")
        print("=" * 90)
        return 0

    print(f" 共 {len(rows)} 个作业\n")
    header = f" {'JOBID':<8} {'USER':<8} {'ST':<3} {'TIME':<11} {'PART':<12} {'NODES':<6} {'NAME':<20}"
    print(header)
    print("-" * 90)
    for jid, user, state, tm, part, nodes, name, _nl in rows:
        print(f" {jid:<8} {user:<8} {state:<3} {tm:<11} {part:<12} {nodes:<6} {name:<20}")

    print()
    print(" 执行地址（WorkDir）：")
    print("-" * 90)
    for jid, user, state, _tm, _part, _nodes, name, nodelist in rows:
        d = _job_detail(jid)
        wd = d["workdir"] or "（未获取到）"
        print(f" · 作业 {jid}  [{state}] {name}")
        print(f"     地址   : {wd}")
        if wd != "（未获取到）":
            print(f"     类型   : {_dir_hint(wd)}")
        if d["command"]:
            print(f"     脚本   : {d['command']}")
        res = []
        if d["nodes"] or d["tasks"] or d["cpus"]:
            res.append(f"节点 {d['nodes'] or '?'}")
            res.append(f"任务 {d['tasks'] or '?'}")
            res.append(f"CPU {d['cpus'] or '?'}")
        if d["gres"] and d["gres"] not in ("(null)", "N/A"):
            res.append(f"GRES {d['gres']}")
        if res:
            print(f"     资源   : " + "，".join(res))
        if nodelist and nodelist not in ("(None)", "(Resources)"):
            print(f"     节点   : {nodelist}")
        if d["stdout"]:
            print(f"     标准输出: {d['stdout']}")
        print()

    print("=" * 90)
    print("  提示：`check slurm --all` 可查看全部用户的作业")
    return 0
