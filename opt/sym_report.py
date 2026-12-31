# -*- coding: utf-8 -*-
"""sym 结果报告与已有结果目录检查。

职责：
  * 扫描 `sym_<元素>/` 下的一级构型子目录，读取每个构型的运行状态与能量；
  * 在母容器中写出 `SYM_REPORT.txt`（含排名与最稳定结构）；
  * 重新执行 `python vaspflow.py sym <目录>` 且该目录已存在时：
      - 计算全部结束且报告已是最新 → 打印报告，说明计算与报告都已完成；
      - 计算全部结束但报告缺失/过旧 → 生成（或刷新）报告；
      - 计算尚未全部结束 → 刷新进度报告并提示稍后再运行。

报告由脚本自动维护，`SYM_REPORT.txt` 末尾的 `[REPORT_STATUS] COMPLETE/INCOMPLETE`
用于机器判断；`STABLE_CONTCAR` 是计算全部完成后能量最低构型的 CONTCAR 副本。
"""
import re
import shutil
import time
from pathlib import Path

import core
from conv import sym_energy

REPORT_NAME = "SYM_REPORT.txt"
STABLE_NAME = "STABLE_CONTCAR"
STATUS_RE = re.compile(r"\[REPORT_STATUS\]\s*(\w+)")
_STATUS_LABEL = {
    core.STATE_OK: "完成(收敛)",
    core.STATE_UNCONV: "结束未收敛",
    core.STATE_RUNNING: "运行中",
    core.STATE_SUSPECT: "异常中断",
    core.STATE_EMPTY: "未开始",
}


def _has_content(p) -> bool:
    try:
        p = Path(p)
        return p.is_file() and p.stat().st_size > 0
    except OSError:
        return False


def _is_calc_subdir(d: Path) -> bool:
    if not d.is_dir() or d.name.startswith("."):
        return False
    return any(_has_content(d / name) for name in
               ("INCAR", "POSCAR", "CONTCAR", "OUTCAR", "vasp_slurm.sh", "KPOINTS"))


def calc_subdirs(master) -> list:
    master = Path(master)
    if not master.is_dir():
        return []
    return sorted((d for d in master.iterdir() if _is_calc_subdir(d)),
                  key=lambda p: p.name.lower())


def has_calc_subdirs(master) -> bool:
    return bool(calc_subdirs(master))


def _incar_static(d: Path) -> bool:
    """INCAR 是否为静态单点（IBRION=-1 或 NSW<=1 且非离子弛豫）。"""
    p = d / "INCAR"
    if not _has_content(p):
        return False
    vals = {}
    try:
        for raw in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            clean = raw.replace("\xa0", " ").split("#")[0].split("!")[0].strip()
            if "=" not in clean:
                continue
            k, v = clean.split("=", 1)
            vals[k.strip().upper()] = v.split("(")[0].strip()

        def _num(key):
            try:
                return float(vals[key].split()[0])
            except (KeyError, ValueError, IndexError):
                return None
        ibrion = _num("IBRION")
        nsw = _num("NSW")
        if ibrion is not None and ibrion <= -1:
            return True
        if nsw is not None and nsw <= 1 and (ibrion is None or ibrion <= -1):
            return True
    except OSError:
        pass
    return False


def scan_results(master) -> list:
    """扫描母容器的一级构型目录，返回状态/能量记录列表。"""
    rows = []
    for d in calc_subdirs(master):
        info = core.inspect_dir(d)
        state = info.get("state", core.STATE_EMPTY)
        finished = state in (core.STATE_OK, core.STATE_UNCONV)
        static = _incar_static(d)
        if state == core.STATE_OK:
            status = "完成(收敛)"
        elif state == core.STATE_UNCONV:
            status = "完成(静态)" if static else "结束未收敛"
        else:
            status = _STATUS_LABEL.get(state, str(state))
        src, einfo = sym_energy.find_energy_source(d)
        toten = sigma0 = encut = None
        n_steps = info.get("ionic_steps", 0) or 0
        if isinstance(einfo, dict):
            toten = einfo.get("toten")
            sigma0 = einfo.get("sigma0")
            encut = einfo.get("encut")
            if einfo.get("n_steps"):
                n_steps = einfo["n_steps"]
        if toten is None and info.get("energy") is not None:
            toten = info.get("energy")
        rows.append({
            "name": d.name,
            "dir": d,
            "comp": sym_energy.read_composition(d),
            "toten": toten if finished else None,
            "sigma0": sigma0 if finished else None,
            "encut": encut,
            "n_steps": n_steps,
            "state": state,
            "finished": finished,
            "status": status,
            "source": src.name if src else "",
            "mtime": info.get("mtime") or 0.0,
        })
    return rows


def _ranked(rows):
    return sorted((r for r in rows if r["finished"] and r["toten"] is not None),
                  key=lambda r: r["toten"])


def _table(widths, names):
    return " | ".join(f"{n:^{w}}" for n, w in zip(names, widths))


def _rule(widths):
    return "-+-".join("-" * w for w in widths)


def _build_report(master: Path, rows, all_done: bool, best, stable_ok: bool) -> str:
    n = len(rows)
    done = sum(1 for r in rows if r["finished"])
    converged = sum(1 for r in rows if r["status"] == "完成(收敛)")
    lines = []
    lines.append("=" * 118)
    lines.append("        VASPFLOW SYM 构型计算与最稳定结构报告")
    lines.append("=" * 118)
    lines.append(f" 目录         : {master.resolve()}")
    lines.append(f" 生成时间     : {time.strftime('%Y-%m-%d %H:%M:%S')}")
    if all_done and n:
        if converged == n:
            lines.append(f" 总体状态     : ✅ 计算与报告均已完成（{n}/{n} 个构型全部收敛）")
        else:
            lines.append(f" 总体状态     : ✅ 计算任务全部结束（{n}/{n} 个构型；其中收敛 {converged} 个，"
                         f"其余见状态列）")
    else:
        lines.append(f" 总体状态     : ⏳ 计算尚未全部完成（已完成 {done}/{n} 个构型）")
    lines.append(" 判定口径     : 以 core.inspect_dir 为准：OUTCAR 含 reached required accuracy → 完成(收敛)；"
                 "正常收尾（General timing / vasp.log Job finished）→ 已结束；其余为运行中/异常/未开始。")
    lines.append(" 能量口径     : 取最后一次 FREE ENERGIE 的 TOTEN；只有已结束且能读到 TOTEN 的构型参与排名。")
    lines.append("                总能量不含化学势基准；不同组分/ENCUT 的能量严格来说不可直接比较。")
    encuts = sorted({r["encut"] for r in rows if r["encut"] is not None})
    comps = sorted({r["comp"] for r in rows if r["comp"]})
    if len(encuts) > 1:
        lines.append(f" ⚠ 检出不同 ENCUT: {encuts} —— 不同截断能的能量差不可直接比较！")
    if len(comps) > 1:
        lines.append(f" ⚠ 检出 {len(comps)} 种组分: {'；'.join(comps)} —— 跨组分比较仅作参考。")
    lines.append("-" * 118)

    widths = [6, 24, 24, 18, 20, 8, 16]
    lines.append(_table(widths, ["Rank", "构型目录", "组分", "TOTEN (eV)",
                                  "E(sigma->0) (eV)", "离子步", "状态"]))
    lines.append(_rule(widths))
    ranked = _ranked(rows)
    rank_of = {id(r): i for i, r in enumerate(ranked, 1)}
    # 排名靠前的先显示，其余按目录名排序
    shown = list(ranked) + sorted((r for r in rows if id(r) not in rank_of),
                                  key=lambda r: r["name"].lower())
    for r in shown:
        rank = str(rank_of.get(id(r), "-"))
        toten = f"{r['toten']:.6f}" if (r["finished"] and r["toten"] is not None) else "--"
        sigma = f"{r['sigma0']:.6f}" if (r["finished"] and r["sigma0"] is not None) else "--"
        mark = "  ← 最稳定" if best is not None and r is best else ""
        lines.append(
            f"{rank:^{widths[0]}} | {r['name']:^{widths[1]}} | {r['comp']:^{widths[2]}} | "
            f"{toten:^{widths[3]}} | {sigma:^{widths[4]}} | {r['n_steps']:^{widths[5]}} | "
            f"{r['status']:^{widths[6]}}{mark}")
    lines.append(_rule(widths))

    lines.append("")
    if all_done and best is not None:
        lines.append(f" 🏆 最稳定结构（TOTEN 最低）: {best['name']}")
        lines.append(f"    TOTEN        = {best['toten']:.6f} eV")
        if best["sigma0"] is not None:
            lines.append(f"    E(sigma->0)  = {best['sigma0']:.6f} eV")
        lines.append(f"    组分         = {best['comp'] or '--'}")
        if best["source"]:
            lines.append(f"    能量来源     = {best['dir'] / best['source']}")
        contcar = best["dir"] / "CONTCAR"
        if _has_content(contcar):
            lines.append(f"    结构文件     = {contcar.resolve()}")
            if stable_ok:
                lines.append(f"    稳定结构副本 = {(master / STABLE_NAME).resolve()}  （由 {best['name']}/CONTCAR 复制）")
        else:
            lines.append(f"    结构文件     = {contcar.resolve()}  （缺失或为空）")
        if len(ranked) > 1:
            lines.append(f"    次低构型     = {ranked[1]['name']}（高出 {(ranked[1]['toten'] - best['toten']) * 1000:.2f} meV）")
        if any(r["status"] != "完成(收敛)" for r in ranked):
            lines.append("    ⚠ 排名中含‘完成(静态)’或‘结束未收敛’构型，请结合状态列判断稳定性。")
    elif all_done:
        lines.append(" [!] 所有计算任务已结束，但没有可读取 TOTEN 的已完成构型，无法确定最稳定结构。")
    else:
        pending = [r for r in rows if not r["finished"]]
        lines.append(f" ⏳ 计算尚未全部完成（{done}/{n} 已结束），暂不评定最终最稳定结构。")
        if pending:
            lines.append("    未结束目录: " + ", ".join(f"{r['name']}({r['status']})" for r in pending[:20])
                         + (" ..." if len(pending) > 20 else ""))
        lines.append("    全部作业结束后再次执行: python vaspflow.py sym " + master.name)
    lines.append("")
    lines.append(" 说明: 本报告由 `vaspflow sym` 自动生成/更新；子目录里的输入/输出文件保持不动。")
    lines.append("=" * 118)
    lines.append(f"[REPORT_STATUS] {'COMPLETE' if all_done else 'INCOMPLETE'}")
    return "\n".join(lines) + "\n"


def _report_is_current(report: Path, rows) -> bool:
    """报告存在、标记 COMPLETE、所有当前子目录都在报告里，且报告不早于最新计算输出。"""
    if not _has_content(report) or not rows or not all(r["finished"] for r in rows):
        return False
    try:
        text = report.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return False
    m = STATUS_RE.search(text)
    if not m or m.group(1).upper() != "COMPLETE":
        return False
    if any(r["name"] not in text for r in rows):
        return False
    latest = max((r["mtime"] or 0.0) for r in rows)
    try:
        if report.stat().st_mtime < latest:
            return False
    except OSError:
        return False
    return True


def write_report(master):
    """扫描母目录并写出/更新 SYM_REPORT.txt；完成后同时复制 STABLE_CONTCAR。

    返回 dict(path, all_done, rows, best)。
    """
    master = Path(master)
    rows = scan_results(master)
    all_done = bool(rows) and all(r["finished"] for r in rows)
    best = None
    stable_ok = False
    ranked = _ranked(rows)
    if all_done and ranked:
        best = ranked[0]
        contcar = best["dir"] / "CONTCAR"
        if _has_content(contcar):
            try:
                shutil.copy2(contcar, master / STABLE_NAME)
                stable_ok = True
            except Exception:
                stable_ok = False
    text = _build_report(master, rows, all_done, best, stable_ok)
    path = master / REPORT_NAME
    tmp = master / (REPORT_NAME + ".tmp")
    tmp.write_text(text, encoding="utf-8")
    tmp.replace(path)
    return {"path": path, "all_done": all_done, "rows": rows, "best": best,
            "stable_ok": stable_ok}


def _f_lmaxmix_warnings(rows):
    """列出含 f 元素但 INCAR 的 LMAXMIX 缺失/<6 的子目录（多为旧版本生成的 INCAR）。"""
    bad = []
    for r in rows:
        d = Path(r["dir"])
        pos = d / "POSCAR"
        els = []
        try:
            _cell, els, _cnt, _cart = core.read_poscar_geometry(pos)
        except Exception:
            els = []
        if not core.has_f_block(els or []):
            continue
        val = None
        try:
            for raw in (d / "INCAR").read_text(encoding="utf-8", errors="ignore").splitlines():
                clean = raw.replace("\xa0", " ").split("#")[0].split("!")[0]
                if "=" in clean:
                    k, v = clean.split("=", 1)
                    if k.strip().upper() == "LMAXMIX":
                        val = v.strip().split()[0] if v.strip() else None
        except OSError:
            pass
        try:
            lv = int(float(val)) if val is not None else 4
        except (TypeError, ValueError):
            lv = 4
        if lv < 6:
            bad.append((r["name"], val if val is not None else "缺失"))
    return bad


def _print_f_lmaxmix_warnings(rows):
    bad = _f_lmaxmix_warnings(rows)
    if not bad:
        return
    print("\n[!] 以下含 f 区元素的子目录 INCAR 中 LMAXMIX 缺失或 < 6（很可能是旧版本生成的 INCAR）：")
    for name, val in bad:
        print(f"    • {name}: LMAXMIX = {val}")
    print("    f 元素必须设置 LMAXMIX = 6（否则可能出现 EDDDAV/ZHEGV 失败或 SCF 不收敛）。")
    print("    请在这些目录的 INCAR 中补上/改为 LMAXMIX = 6 后重新提交；"
          "可用 python vaspflow.py check <目录> 复查。")


def announce_after_creation(master):
    """sym 造样完成后的报告写入（初始通常为 INCOMPLETE）。"""
    master = Path(master)
    if not has_calc_subdirs(master):
        return None
    try:
        res = write_report(master)
    except Exception as e:                                  # noqa: BLE001
        print(f"  [!] 生成 sym 报告失败: {e!r}")
        return None
    _print_f_lmaxmix_warnings(res["rows"])
    n = len(res["rows"])
    done = sum(1 for r in res["rows"] if r["finished"])
    if res["all_done"]:
        print(f"\n  [√] 报告已生成: {res['path'].resolve()}（计算已完成，含最稳定结构）")
    else:
        print(f"\n  [√] 报告已生成: {res['path'].resolve()}（当前完成 {done}/{n}；"
              f"全部计算结束后再次执行 `python vaspflow.py sym {master.name}` 更新最终报告）")
    return res["path"]


def check_existing_sym_folder(master):
    """检测已有 sym 目录的计算状态与报告，必要时生成/更新报告。"""
    master = Path(master)
    rows = scan_results(master)
    if not rows:
        print(f"[-] 目录 {master} 已存在，但未发现构型子目录（需含 INCAR/POSCAR 等输入或 VASP 输出）。")
        return
    _print_f_lmaxmix_warnings(rows)
    n = len(rows)
    done = sum(1 for r in rows if r["finished"])
    all_done = done == n
    report = master / REPORT_NAME
    if all_done and _report_is_current(report, rows):
        print(f"\n[√] 检测到目录 {master} 的计算任务与报告都已完成：")
        print(report.read_text(encoding="utf-8", errors="ignore"))
        print(f"[√] 报告文件: {report.resolve()}")
        return
    if all_done:
        res = write_report(master)
        print(f"\n[√] 检测到目录 {master} 的计算任务已完成；已生成报告: {res['path'].resolve()}")
        print(res["path"].read_text(encoding="utf-8", errors="ignore"))
        return
    res = write_report(master)
    print(f"\n[*] 目录 {master} 的计算尚未全部完成（{done}/{n} 已结束）；已更新进度报告: {res['path'].resolve()}")
    print(f"    全部作业结束后再次执行: python vaspflow.py sym {master.name}")
    print(f"    报告文件: {res['path'].resolve()}")
