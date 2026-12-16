# -*- coding: utf-8 -*-
"""`check gpu` —— 报告 GPU 总量、哪些卡在忙、被谁占用。

数据来源：
  * nvidia-smi  —— 真实卡数、显存、利用率、进程
  * scontrol show node / squeue —— Slurm 视角的分配量（gres/gpu）

没有 nvidia-smi 或不在 GPU 节点时，自动退回 Slurm 信息，不会报错。
"""

import json
import os
import re
import subprocess
from ._common import _run, _hostname, _slurm_node_info


def _gpu_table():
    """-> (list of dicts, ok)"""
    csv = _run(["nvidia-smi",
                "--query-gpu=index,name,memory.used,memory.total,utilization.gpu",
                "--format=csv,noheader,nounits"])
    gpus = []
    for line in csv.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 5:
            continue
        try:
            gpus.append({
                "index": int(parts[0]),
                "name": parts[1],
                "mem_used": int(float(parts[2])),
                "mem_total": int(float(parts[3])),
                "util": int(float(parts[4])),
                "procs": [],
            })
        except ValueError:
            continue
    return gpus


def _gpu_processes(gpus):
    """把 nvidia-smi 的进程表按 GPU 归类，并补上用户与命令名。"""
    uuid_map = {}
    csv = _run(["nvidia-smi", "--query-gpu=index,uuid", "--format=csv,noheader"])
    for line in csv.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) == 2:
            uuid_map[parts[1]] = int(parts[0])
    by_index = {g["index"]: g for g in gpus}

    csv = _run(["nvidia-smi",
                "--query-compute-apps=gpu_uuid,pid,process_name,used_memory",
                "--format=csv,noheader"])
    for line in csv.strip().splitlines():
        parts = [p.strip() for p in line.split(",")]
        if len(parts) < 4:
            continue
        uuid, pid, name, mem = parts[0], parts[1], parts[2], parts[3]
        idx = uuid_map.get(uuid)
        if idx is None or idx not in by_index:
            continue
        user = _run(["ps", "-o", "user=", "-p", pid]).strip() or "?"
        by_index[idx]["procs"].append({
            "pid": pid,
            "name": os.path.basename(name),
            "user": user,
            "mem": mem,
        })
    return gpus


def run_check_gpu(args=None):
    """打印 GPU 使用报告；返回 0。"""
    node = _hostname()
    gpus = _gpu_processes(_gpu_table())
    slurm = _slurm_node_info()

    # lspci 硬件卡数 / 驱动绑定（驱动未加载、只暴露部分卡或 vfio 直通时用于对比）
    lspci_gpus_n, lspci_model, binding = 0, "", None
    try:
        from slurm_gen import lspci_gpu_details
        _details = lspci_gpu_details()
        if _details:
            lspci_gpus_n, lspci_model = len(_details), _details[0]["model"]
            binding = {"nvidia": 0, "vfio": 0, "none": 0}
            for _d in _details:
                _drv = _d["driver"].lower()
                if _drv.startswith("nvidia"):
                    binding["nvidia"] += 1
                elif "vfio" in _drv:
                    binding["vfio"] += 1
                else:
                    binding["none"] += 1
    except Exception:
        pass
    hw_gpus, hw_model, driver_ok = lspci_gpus_n, lspci_model, bool(gpus)
    if gpus:
        hw_gpus, hw_model = len(gpus), (gpus[0]["name"] if gpus else "")

    as_json = "--json" in (args or [])
    if as_json:
        data = {
            "node": node,
            "gpus": gpus,
            "total": len(gpus),
            "in_use": [g["index"] for g in gpus if g["procs"] or g["mem_used"] > 0 or g["util"] > 0],
            "slurm": slurm,
            "driver_ok": driver_ok,
            "hardware_gpus": hw_gpus if not gpus else len(gpus),
            "hardware_model": hw_model if not gpus else (gpus[0]["name"] if gpus else ""),
            "gpu_binding": binding,
        }
        print(json.dumps(data, ensure_ascii=False, indent=2))
        return 0
    print("=" * 90)
    print(f" 🎮 GPU 使用情况  ➡️  {node}")
    print("-" * 90)

    if not gpus:
        if hw_gpus:
            print(f"  [!] lspci 检测到 {hw_gpus} 张 NVIDIA 显卡（{hw_model}），"
                  f"但 nvidia-smi 不可用 —— NVIDIA 驱动未加载/异常。")
            if binding:
                print(f"      lspci 驱动绑定: nvidia {binding['nvidia']} 张, vfio-pci {binding['vfio']} 张, "
                      f"未绑定 {binding['none']} 张（vfio-pci/未绑定 不能用于 VASP 计算）")
            print("      排查: nvidia-smi / lsmod | grep nvidia / dkms status / uname -r；"
                  "需管理员加载驱动或重建 DKMS 后重启节点。")
        else:
            print("  [-] 本节点未检测到 nvidia-smi 或没有可用的 GPU。")
        if slurm["gres_total"]:
            print(f"  [i] Slurm 记录本节点 GRES: gpu × {slurm['gres_total']}"
                  f"（已分配 {slurm['gres_alloc']}）")
        print("=" * 90)
        return 0

    total = len(gpus)
    model = gpus[0]["name"]
    if lspci_gpus_n > total:
        print(f"  [!] lspci 显示 {lspci_gpus_n} 张 NVIDIA 卡（{lspci_model}），但 nvidia-smi 仅暴露 {total} 张"
              f" —— 部分卡未被驱动接管（如 vfio-pci）或初始化失败。")
        if binding and (binding['vfio'] or binding['none']):
            print(f"      lspci 驱动绑定: nvidia {binding['nvidia']} 张, vfio-pci {binding['vfio']} 张, "
                  f"未绑定 {binding['none']} 张")
    in_use = [g for g in gpus if g["procs"] or g["mem_used"] > 0 or g["util"] > 0]
    idle = [g for g in gpus if g not in in_use]
    n_proc = sum(len(g["procs"]) for g in gpus)

    print(f" 总 GPU 数     : {total} × {model}")
    if slurm["gres_total"]:
        print(f" Slurm 分配    : {slurm['gres_alloc']} / {slurm['gres_total']} 张"
              f"（本节点 AllocTRES gres/gpu）")
    print(f" 正在使用      : {len(in_use)} 张"
          f"（{'、'.join('GPU' + str(g['index']) for g in in_use) if in_use else '无'}）"
          f"，共 {n_proc} 个进程")
    print(f" 空闲          : {len(idle)} 张"
          f"（{'、'.join('GPU' + str(g['index']) for g in idle) if idle else '无'}）")
    print()
    print(f" {'GPU':>3}  {'显存(已用/总量)':>20}  {'利用率':>6}  进程")
    print("-" * 90)
    for g in gpus:
        mem = f"{g['mem_used']} / {g['mem_total']} MiB"
        if g["procs"]:
            users = {}
            names = {}
            for p in g["procs"]:
                users[p["user"]] = users.get(p["user"], 0) + 1
                names[p["name"]] = names.get(p["name"], 0) + 1
            desc = "、".join(f"{k}×{v}" for k, v in names.items())
            who = "、".join(f"{k}:{v}" for k, v in users.items())
            desc = f"{desc}（{who}）"
        else:
            desc = "—"
        print(f" {g['index']:>3}  {mem:>20}  {str(g['util']) + '%':>6}  {desc}")
    print("=" * 90)
    print("  提示：GPU 全部 0% 但作业在跑 → 很可能没申请 --gres=gpu 或脚本未绑卡")
    return 0
