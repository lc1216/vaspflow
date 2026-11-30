# -*- coding: utf-8 -*-
"""wf report —— 扫描各子目录的 wf/，算功函数并出 CSV/Markdown 报表。

功函数 = E_vacuum(LOCPOT 平面平均真空平台) - E_Fermi(OUTCAR 的 E-fermi)
"""
import re
from pathlib import Path

import numpy as np

from .wf import read_poscar_geometry, detect_vacuum_axis
from conv.status import inspect_dir as inspect_calc_dir, STATE_OK


def _structure_of(d: Path):
    """优先 CONTCAR，其次 POSCAR。**不要求弛豫收敛** —— 只要 CONTCAR 存在就用它。"""
    for name in ("CONTCAR", "POSCAR"):
        p = d / name
        if p.exists() and p.stat().st_size > 0:
            return p
    return None


def _find_series(root: Path, depth=1):
    """收集含 CONTCAR/POSCAR 的子目录。"""
    out = []
    try:
        subs = sorted([p for p in root.iterdir() if p.is_dir()])
    except OSError:
        return out
    for d in subs:
        if d.name.startswith(".") or d.name in ("wf", "dos", "elf", "bader", "parchg"):
            continue
        if _structure_of(d) is not None:
            out.append(d)
        elif depth > 1:
            for dd in d.iterdir():
                if dd.is_dir() and _structure_of(dd) is not None:
                    out.append(dd)
    return out


def _read_fermi(outcar: Path):
    if not outcar.exists():
        return None
    try:
        txt = outcar.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    m = re.findall(r"E-fermi\s*:\s*(-?[\d\.]+)", txt)
    return float(m[-1]) if m else None


def read_locpot(locpot: Path):
    """解析 LOCPOT，返回 (grid, data_1d, cell)。只取第一个数据集（自旋极化时有两个）。"""
    try:
        lines = locpot.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None
    if len(lines) < 9:
        return None
    try:
        scale = float(lines[1])
        cell = np.array([[float(x) for x in lines[i].split()[:3]] for i in (2, 3, 4)]) * scale
    except (ValueError, IndexError):
        return None

    idx = 5
    parts = lines[idx].split()
    if parts and parts[0].isalpha():
        counts = [int(x) for x in lines[idx + 1].split()]
        idx += 2
    else:
        counts = [int(x) for x in parts]
        idx += 1
    natoms = sum(counts)
    if lines[idx].strip()[:1].isalpha():
        idx += 1
    idx += 1 + natoms                    # 坐标类型行 + 原子坐标
    if idx < len(lines) and re.fullmatch(r"\s*\d+\s*", lines[idx] or ""):
        idx += 1                         # 自旋分量行（"1"）

    while idx < len(lines) and not re.fullmatch(r"\s*\d+\s+\d+\s+\d+\s*", lines[idx]):
        idx += 1
    if idx >= len(lines):
        return None
    nx, ny, nz = (int(x) for x in lines[idx].split()[:3])
    idx += 1

    tokens = " ".join(lines[idx:]).split()
    need = nx * ny * nz
    try:
        data = np.array(tokens[:need], dtype=float)
    except ValueError:
        return None
    if data.size < need:
        return None
    return (nx, ny, nz), data, cell


def planar_profile(tdir: Path, axis_idx=2):
    """返回 (z 坐标数组 Å, 平面平均势数组 eV, 原子最高点 zmax, 晶胞长度 L)。"""
    parsed = read_locpot(tdir / "LOCPOT")
    if parsed is None:
        return None
    (nx, ny, nz), data, _cell = parsed
    vol = data.reshape(nz, ny, nx)       # VASP 写入顺序：x 最快，其次 y，最后 z
    if axis_idx == 2:
        prof = vol.mean(axis=(1, 2)); length = nz
    elif axis_idx == 1:
        prof = vol.mean(axis=(0, 2)); length = ny
    else:
        prof = vol.mean(axis=(0, 1)); length = nx

    cell2, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
    if cart is None or cell2 is None:
        return None
    L = float(np.linalg.norm(cell2[axis_idx]))
    zmax = float(cart[:, axis_idx].max())
    z = np.linspace(0.0, L, length, endpoint=False)
    return z, prof, zmax, L, cart[:, axis_idx]


def vacuum_level(tdir: Path, axis_idx=2):
    """从 LOCPOT 提取真空能级（平面平均在真空中段的平台值）。"""
    got = planar_profile(tdir, axis_idx)
    if got is None:
        return None, "LOCPOT 或 POSCAR 读取失败"
    _z, prof, zmax, L, _zatom = got
    length = len(prof)
    # 真空区间在原子最高点之上；取其上 20%~80% 作为平台
    lo = min(max(zmax + 0.15 * (L - zmax), 0.0), L)
    hi = L
    if hi - lo < 1.0:
        return None, f"真空区太薄（{hi-lo:.2f} Å）"
    a = int(np.floor(lo / L * length))
    b = int(np.ceil(hi / L * length))
    a = max(0, min(a, length - 2)); b = max(a + 1, min(b, length))
    seg = prof[a:b]
    q1, q3 = int(len(seg) * 0.2), max(int(len(seg) * 0.8), 1)
    plat = seg[q1:q3] if len(seg[q1:q3]) > 0 else seg
    return float(plat.mean()), f"平台 {a}-{b} of {length}"


def run_wf_report_workflow(args=None):
    """wf report [容器目录] —— 汇总各子目录 wf/ 的功函数，生成报表。"""
    args = list(args or [])
    root = Path(".")
    dir_name = None
    for a in args:
        if a.startswith("--dir="):
            dir_name = a.split("=", 1)[1].strip().rstrip("/")
        elif a == "--sol":
            dir_name = "wf_sol"
        elif a == "--pbe":
            dir_name = "wf"
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 📊 VASPFLOW WF REPORT: 功函数汇总  ➡️  {root.resolve()}")
    print("=" * 92)

    series = _find_series(root, 1)
    if not series:
        print("[-] 没有找到含 CONTCAR/POSCAR 的子目录")
        return 1

    # 子目录名：wf（PBE）还是 wf_sol（PBEsol）—— 都存在时让用户选
    if dir_name is None:
        # 收集所有 wf* 子目录名（wf / wf_sol / wf_novdw / wf_sol_novdw ...）
        names = {}
        for d in series:
            for sub in d.iterdir() if d.is_dir() else []:
                if sub.is_dir() and (sub.name == "wf" or sub.name.startswith("wf_")):
                    names[sub.name] = names.get(sub.name, 0) + 1
        cand = sorted(names, key=lambda n: (-names[n], n))
        if len(cand) > 1:
            print("\n[*] 发现多种功函数目录：")
            for i, n in enumerate(cand, 1):
                tag = ""
                if "sol" in n:
                    tag += " PBEsol"
                if "novdw" in n:
                    tag += " 无色散"
                print(f"      [{i}] {n:<16s} {names[n]:>3d} 个{tag}")
            raw = input(f"  [?] 汇总哪一种 (序号或名字, 回车默认 {cand[0]}): ").strip() or cand[0]
            if raw.isdigit() and 1 <= int(raw) <= len(cand):
                dir_name = cand[int(raw) - 1]
            elif raw in names:
                dir_name = raw
            else:
                print(f"  [!] 无法识别 {raw}，用 {cand[0]}")
                dir_name = cand[0]
        elif cand:
            dir_name = cand[0]
        else:
            dir_name = "wf"
    print(f"[*] 汇总目录: <构型>/{dir_name}/")

    rows = []
    for d in series:
        tdir = d / dir_name
        if not tdir.exists():
            rows.append((d.name, None, None, None, "未做 wf 计算"))
            continue
        e_fermi = _read_fermi(tdir / "OUTCAR")
        if e_fermi is None:
            rows.append((d.name, None, None, None, "wf 未算完（无 E-fermi）"))
            continue
        # 真空轴：从 wf/POSCAR 重新检测
        cell, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
        axis_idx = 2
        if cell is not None and cart is not None:
            axis_idx, _name, _gap = detect_vacuum_axis(cell, cart)
        e_vac, note = vacuum_level(tdir, axis_idx)
        # 标注母计算是否收敛（不收敛也照常出功函数，只是备注里写明）
        try:
            if inspect_calc_dir(d)["state"] != STATE_OK:
                note = "弛豫未收敛；" + note
        except Exception:
            pass
        if e_vac is None:
            rows.append((d.name, e_fermi, None, None, note))
            continue
        rows.append((d.name, e_fermi, e_vac, e_vac - e_fermi, note))

    ok = [r for r in rows if r[3] is not None]
    print(f"\n  构型              E_Fermi(eV)   E_vac(eV)    功函数(eV)   备注")
    print(f"  {'-'*16} {'-'*12} {'-'*11} {'-'*11}  {'-'*24}")
    for name, ef, ev, wf_, note in rows:
        f1 = f"{ef:>12.4f}" if ef is not None else f"{'-':>12}"
        f2 = f"{ev:>11.4f}" if ev is not None else f"{'-':>11}"
        f3 = f"{wf_:>11.4f}" if wf_ is not None else f"{'-':>11}"
        print(f"  {name:<16} {f1} {f2} {f3}  {note}")

    print(f"\n  成功 {len(ok)}/{len(rows)}")
    if ok:
        vals = [r[3] for r in ok]
        print(f"  功函数区间: {min(vals):.3f} ~ {max(vals):.3f} eV   "
              f"平均 {sum(vals)/len(vals):.3f} eV")

    # 输出报表
    csv_path = root / "wf_report.csv"
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("config,E_fermi_eV,E_vac_eV,work_function_eV,note\n")
        for name, ef, ev, wf_, note in rows:
            f.write(f"{name},"
                    f"{'' if ef is None else f'{ef:.6f}'},"
                    f"{'' if ev is None else f'{ev:.6f}'},"
                    f"{'' if wf_ is None else f'{wf_:.6f}'},"
                    f"{note}\n")
    print(f"\n[√] CSV 报表: {csv_path}")

    md_path = root / "wf_report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 表面功函数汇总\n\n")
        f.write(f"- 目录: `{root.resolve()}`\n")
        f.write(f"- 成功: {len(ok)}/{len(rows)}\n")
        if ok:
            vals = [r[3] for r in ok]
            f.write(f"- 区间: {min(vals):.3f} ~ {max(vals):.3f} eV，"
                    f"平均 {sum(vals)/len(vals):.3f} eV\n\n")
        f.write("| 构型 | E_Fermi (eV) | E_vacuum (eV) | 功函数 (eV) | 备注 |\n")
        f.write("|---|---|---|---|---|\n")
        for name, ef, ev, wf_, note in rows:
            f.write(f"| {name} | "
                    f"{'' if ef is None else f'{ef:.4f}'} | "
                    f"{'' if ev is None else f'{ev:.4f}'} | "
                    f"{'' if wf_ is None else f'{wf_:.4f}'} | {note} |\n")
    print(f"[√] Markdown 报表: {md_path}")

    print("=" * 92)
    return 0 if len(ok) == len(rows) else 1
