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

CONVERGED_RE = re.compile(r"reached required accuracy", re.IGNORECASE)
FINISHED_OUTCAR_RE = re.compile(r"General timing and accounting", re.IGNORECASE)
JOB_STARTED_RE = re.compile(r"Job started at", re.IGNORECASE)
JOB_FINISHED_RE = re.compile(r"Job finished at", re.IGNORECASE)
ENERGY_RE = re.compile(r"^\s*\d+\s+F=\s*(-?[\d\.]+E[+-]\d+)", re.MULTILINE)
ERROR_RE = re.compile(r"\bERROR\b|I REFUSE TO CONTINUE|fatal error", re.IGNORECASE)

STATE_OK = "OK"
STATE_UNCONV = "UNCONVERGED"
STATE_RUNNING = "RUNNING"
STATE_SUSPECT = "INTERRUPTED"
STATE_EMPTY = "NOT_STARTED"


def _read(path, limit=2_000_000):
    """读文件的前若干字节 —— OUTCAR 可能几百 MB，只关心尾部标志。"""
    try:
        p = Path(path)
        size = p.stat().st_size
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            if size > limit:
                # 结束标志在文件末尾，直接跳到尾部
                f.seek(max(0, size - limit))
            return f.read()
    except OSError:
        return ""


def inspect_dir(d: Path, stale_minutes=30):
    """检查单个计算目录，返回状态字典。"""
    outcar = d / "OUTCAR"
    vlog = d / "vasp.log"
    res = {
        "dir": d,
        "state": STATE_EMPTY,
        "energy": None,
        "ionic_steps": 0,
        "mtime": None,
        "note": "",
    }
    if not outcar.exists() and not vlog.exists():
        return res

    # 最近改动时间（取目录及其主要输出里最新的）
    stamps = []
    for name in ("OUTCAR", "OSZICAR", "vasp.log", "CONTCAR", "vasprun.xml"):
        p = d / name
        if p.exists():
            try:
                stamps.append(p.stat().st_mtime)
            except OSError:
                pass
    if stamps:
        res["mtime"] = max(stamps)

    tail = _read(outcar) if outcar.exists() else ""
    log_txt = _read(vlog) if vlog.exists() else ""

    # 能量和离子步要从 OSZICAR 取 —— F= 在 OSZICAR 里，OUTCAR 用的是
    # "free  energy   TOTEN  =" 的写法。OUTCAR 作为兜底。
    osz = _read(d / "OSZICAR") if (d / "OSZICAR").exists() else ""
    energies = ENERGY_RE.findall(osz)
    if energies:
        res["energy"] = float(energies[-1])
        res["ionic_steps"] = len(energies)
    elif tail:
        m2 = re.findall(r"free\s+energy\s+TOTEN\s*=\s*(-?[\d\.]+)\s*eV", tail)
        if m2:
            res["energy"] = float(m2[-1])
        res["ionic_steps"] = len(re.findall(r"free\s+energy\s+TOTEN", tail))

    converged = bool(CONVERGED_RE.search(tail))
    finished = bool(FINISHED_OUTCAR_RE.search(tail)) or bool(JOB_FINISHED_RE.search(log_txt))
    has_error = bool(ERROR_RE.search(tail)) or bool(ERROR_RE.search(log_txt))

    if converged:
        res["state"] = STATE_OK
        res["note"] = f"{res['ionic_steps']} 个离子步"
        return res

    if finished:
        res["state"] = STATE_UNCONV
        res["note"] = "结束但未达收敛判据（NSW 用完 / 单点 / EDIFFG 过严）"
        if has_error:
            res["note"] += "，且日志里有 ERROR"
        return res

    # 没有结束标志
    if res["mtime"] is not None:
        age_min = (time.time() - res["mtime"]) / 60.0
        if age_min <= stale_minutes:
            res["state"] = STATE_RUNNING
            res["note"] = f"{age_min:.0f} 分钟内有更新"
        else:
            res["state"] = STATE_SUSPECT
            res["note"] = f"{age_min:.0f} 分钟无更新（可能被杀/崩溃）"
    else:
        res["state"] = STATE_SUSPECT
        res["note"] = "有输入但没有任何输出时间戳"
    return res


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
