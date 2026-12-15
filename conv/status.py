# -*- coding: utf-8 -*-
"""扫描一个容器目录，报告每个子目录的计算完成情况（conv status）。

判定依据（都取自 VASP 自己的输出，不依赖目录名）：

| 标志 | 出现位置 | 含义 |
|---|---|---|
| `reached required accuracy` | OUTCAR | 结构弛豫收敛（最可靠的完成标志）|
| `General timing and accounting` | OUTCAR | VASP 正常跑完（含单点/静态）|
| `VASP ... Job finished at` | vasp.log | 作业脚本正常结束 |
| `VASP ... Job started at`（无 finished）| vasp.log | 仍在运行，或被杀 |

分档：
  ✓ 完成   —— 有 `reached required accuracy`
  ⚠ 结束未收敛 —— 有 `General timing`/`Job finished`，但没有 accuracy（NSW 用完、单点、或 EDIFFG 太严）
  ▶ 运行中 —— 有输出但没有结束标志，且最近有改动
  ✗ 异常中断 —— 有输出、无结束标志、且超过 N 分钟没有改动
  ○ 未开始 —— 目录里没有 OUTCAR
"""
import re
import sys
import time
from pathlib import Path

from core import (CONVERGED_RE, FINISHED_OUTCAR_RE, JOB_STARTED_RE, JOB_FINISHED_RE,
                  ENERGY_RE, ERROR_RE, STATE_OK, STATE_UNCONV, STATE_RUNNING,
                  STATE_SUSPECT, STATE_EMPTY, _read, inspect_dir)

def collect(root: Path, depth=1):
    """按深度收集计算目录。depth=1 只看直接子目录，-1 表示递归。"""
    out = []
    if depth == -1:
        for occ in sorted(root.rglob("OUTCAR")):
            out.append(occ.parent)
        for vlog in sorted(root.rglob("vasp.log")):
            if vlog.parent not in out:
                out.append(vlog.parent)
        return sorted(set(out))

    def walk(d, level):
        if level > depth:
            return
        try:
            subdirs = sorted([p for p in d.iterdir() if p.is_dir()])
        except OSError:
            return
        for sub in subdirs:
            if sub.name.startswith("."):
                continue
            if (sub / "OUTCAR").exists() or (sub / "vasp.log").exists() or (sub / "POSCAR").exists():
                out.append(sub)
            if level < depth:
                walk(sub, level + 1)

    walk(root, 1)
    return sorted(set(out))


SYMBOL = {
    STATE_OK: "✓",
    STATE_UNCONV: "!",
    STATE_RUNNING: "▶",
    STATE_SUSPECT: "✗",
    STATE_EMPTY: "○",
}
LABEL = {
    STATE_OK: "完成(收敛)",
    STATE_UNCONV: "结束未收敛",
    STATE_RUNNING: "运行中",
    STATE_SUSPECT: "异常中断",
    STATE_EMPTY: "未开始",
}


def run_conv_status_workflow(args=None):
    """conv status [容器目录] —— 报告一系列计算目录的完成情况。"""
    args = list(args or [])
    depth = 1
    as_csv = False
    only_pending = False
    stale_minutes = 30
    root = Path(".")

    for a in args:
        if a in ("-r", "--recursive"):
            depth = -1
        elif a.startswith("--depth="):
            depth = int(a.split("=", 1)[1])
        elif a in ("--csv",):
            as_csv = True
        elif a in ("--pending", "-p"):
            only_pending = True
        elif a.startswith("--stale="):
            stale_minutes = int(a.split("=", 1)[1])
        elif not a.startswith("-"):
            root = Path(a)

    if not root.exists():
        print(f"[-] 目录不存在: {root}")
        return 2

    print("\n" + "=" * 88)
    print(f" 📋 VASPFLOW CONV STATUS: 计算完成情况扫描  ➡️  {root.resolve()}")
    print("=" * 88)
    print(f"    判定标志: OUTCAR 里出现 'reached required accuracy'")
    print(f"    判定结束: 'General timing and accounting' / vasp.log 里的 'Job finished at'")
    print(f"    扫描深度: {'递归' if depth == -1 else depth} 层    无更新超过 {stale_minutes} 分钟视为异常")

    dirs = collect(root, depth)
    if not dirs:
        print("\n[-] 没有找到任何计算目录（需要含 OUTCAR 或 vasp.log 或 POSCAR）")
        return 1

    results = [inspect_dir(d, stale_minutes) for d in dirs]

    if only_pending:
        results = [r for r in results if r["state"] != STATE_OK]

    if as_csv:
        print("\ndir,state,energy_eV,ionic_steps,note")
        for r in results:
            e = "" if r["energy"] is None else f"{r['energy']:.6f}"
            note = r["note"].replace(",", ";")
            print(f"{r['dir']},{r['state']},{e},{r['ionic_steps']},{note}")
    else:
        name_w = max([len(r["dir"].name) for r in results] + [12])
        name_w = min(name_w, 34)
        print()
        print(f"  {'状态':<4} {'目录':<{name_w}} {'能量 F (eV)':>16} {'离子步':>6}  备注")
        print(f"  {'-'*4} {'-'*name_w} {'-'*16} {'-'*6}  {'-'*30}")
        for r in results:
            sym = SYMBOL.get(r["state"], "?")
            e = f"{r['energy']:.6f}" if r["energy"] is not None else "-"
            name = r["dir"].name
            if len(name) > name_w:
                name = name[:name_w - 1] + "…"
            print(f"  {sym:<4} {name:<{name_w}} {e:>16} {r['ionic_steps']:>6}  {r['note']}")
        print()

    # 汇总
    counts = {}
    for r in results:
        counts[r["state"]] = counts.get(r["state"], 0) + 1
    total_checked = len(dirs)
    ok = counts.get(STATE_OK, 0)

    print("-" * 88)
    parts = []
    for st in (STATE_OK, STATE_UNCONV, STATE_RUNNING, STATE_SUSPECT, STATE_EMPTY):
        if counts.get(st):
            parts.append(f"{LABEL[st]} {counts[st]}")
    print("  " + " | ".join(parts) if parts else "  （无结果）")

    if not only_pending:
        print(f"  完成率: {ok}/{total_checked}" + ("" if total_checked == 0
                                              else f"  ({ok*100.0/total_checked:.0f}%)"))

    # 给出可执行的下一步
    pending = [r for r in results if r["state"] in (STATE_UNCONV, STATE_SUSPECT, STATE_EMPTY)]
    running = [r for r in results if r["state"] == STATE_RUNNING]
    if running:
        print(f"\n  ▶ 还有 {len(running)} 个在运行，等它们结束再判断:")
        for r in running[:5]:
            print(f"      {r['dir']}")
    if pending:
        print(f"\n  需要处理的 {len(pending)} 个目录:")
        for r in pending[:10]:
            print(f"      [{LABEL[r['state']]}] {r['dir']}  {r['note']}")
        print("\n  重新提交示例（在各自目录里执行）:")
        for r in pending[:5]:
            if (r["dir"] / "vasp_slurm.sh").exists():
                print(f"      (cd {r['dir']} && sbatch vasp_slurm.sh)")
    print("=" * 88)

    return 0 if counts.get(STATE_OK, 0) == total_checked else 1
