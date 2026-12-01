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


DIPOL_STEP_WARN = 3.0      # eV：偶极阶跃超过这个值多半不是单纯偶极


def vacuum_levels(tdir: Path, axis_idx=2, flat_tol=0.02, min_width=2.0):
    """找出真空区里的**所有**平台，按离表面由近到远返回。

    非对称 slab 开 LDIPOL 后，真空里会有一个由板极矩引起的**电势阶跃**，
    于是出现两个平台：

        [slab] | 平台①（吸附物这一侧） ─阶跃─ 平台②（对侧/裸面）

    两者都对应真实表面，差值是 slab 的偶极矩（≈两侧功函数之差）。
    取哪一侧取决于要报告哪个表面 —— 必须取平台，不能取平均值。

    返回 (levels, note)，levels 是 [(z_center, V), …]（按 z 从小到大）。
    """
    got = planar_profile(tdir, axis_idx)
    if got is None:
        return None, "LOCPOT 或 POSCAR 读取失败"
    z, prof, zmax, L, _zatom = got
    length = len(prof)
    # 只看原子最高点之上的真空区
    start = min(max(zmax + 0.1 * (L - zmax), 0.0), L)
    if L - start < 1.0:
        return None, f"真空区太薄（{L - start:.2f} Å）"

    a0 = max(0, min(int(np.floor(start / L * length)), length - 2))
    seg = prof[a0:]
    zseg = z[a0:]
    if len(seg) < 8:
        return None, "真空区采样点太少"

    # 把曲线切成"平坦段"，合并过短的段
    flat = np.abs(np.gradient(seg, zseg)) < flat_tol      # eV/Å
    segments = []
    k = 0
    while k < len(flat):
        if not flat[k]:
            k += 1
            continue
        j = k
        while j + 1 < len(flat) and flat[j + 1]:
            j += 1
        width = float(zseg[j] - zseg[k])
        if width >= min_width:
            segments.append((k, j, float(np.mean(seg[k:j + 1])),
                             float(0.5 * (zseg[k] + zseg[j]))))
        k = j + 1

    if not segments:
        return None, f"真空区没有找到平坦平台（{L - start:.1f} Å 内）"

    levels = [(zc, value) for _k, _j, value, zc in segments]
    note = "平台 " + ", ".join(f"{zc:.1f}Å→{value:.3f}eV" for zc, value in levels)
    return levels, note


def vacuum_level(tdir: Path, axis_idx=2):
    """取**紧贴表面**的那个平台（吸附物一侧）作为真空能级。

    返回 (V_vac, note)。非对称 slab 请优先用 vacuum_levels() 看两侧。
    """
    levels, note = vacuum_levels(tdir, axis_idx)
    if levels is None:
        return None, note
    zc, value = levels[0]
    extra = f"；共 {len(levels)} 个平台" if len(levels) > 1 else ""
    return value, f"{note}（取最靠近表面的平台，z={zc:.1f} Å）{extra}"


def run_wf_report_workflow(args=None):
    """wf report [容器目录] —— 汇总各子目录 wf/ 的功函数，生成报表。"""
    args = list(args or [])
    root = Path(".")
    dir_name = None
    use_far = False
    side_chosen = False    # 命令行没指定 -> 有多平台时交互问一次
    for a in args:
        if a in ("--far", "--back"):
            use_far, side_chosen = True, True
        elif a in ("--near", "--front"):
            use_far, side_chosen = False, True
        elif a.startswith("--dir="):
            dir_name = a.split("=", 1)[1].strip().rstrip("/")
        elif a == "--sol":
            dir_name = "wf_sol"
        elif a == "--pbe":
            dir_name = "wf"
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 📊 VASPFLOW WF REPORT: 功函数汇总  ➡️  {root.resolve()}")
    if side_chosen and use_far:
        print("[*] 使用**对侧**（远离吸附物那一面）的真空平台")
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

    # 第一遍：读出每个构型的 E_Fermi 与真空平台（含不支持的情况）
    entries = []
    for d in series:
        tdir = d / dir_name
        if not tdir.exists():
            entries.append({"name": d.name, "state": "未做 wf 计算"})
            continue
        e_fermi = _read_fermi(tdir / "OUTCAR")
        if e_fermi is None:
            entries.append({"name": d.name, "state": "wf 未算完（无 E-fermi）"})
            continue
        # 真空轴：从 wf/POSCAR 重新检测
        cell, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
        axis_idx = 2
        if cell is not None and cart is not None:
            axis_idx, _name, _gap = detect_vacuum_axis(cell, cart)
        levels, note = vacuum_levels(tdir, axis_idx)
        entries.append({
            "name": d.name, "dir": d, "state": None,
            "e_fermi": e_fermi, "levels": levels, "note": note,
        })

    # 第二遍前：若真空里有多个平台（非对称 slab + LDIPOL 阶跃），问一次取哪一侧
    multi = [e for e in entries if e.get("levels") and len(e["levels"]) > 1]
    if multi and not side_chosen:
        sample = multi[0]
        print(f"\n[*] 检测到真空里有 {len(sample['levels'])} 个平台（非对称 slab 的偶极阶跃）：")
        for index, (zc, value) in enumerate(sample["levels"], start=1):
            if index == 1:
                tag = "近表（吸附物这一侧）"
            elif index == len(sample["levels"]):
                tag = "对侧（远离吸附物的那一面）"
            else:
                tag = "中间平台"
            print(f"      [{index}] {tag}：z ≈ {zc:5.1f} Å，V = {value:.3f} eV")
        _dv = sample["levels"][-1][1] - sample["levels"][0][1]
        print(f"      两侧差 ΔΦ = {_dv:+.3f} eV（= 两侧功函数之差，也就是极板矩）")
        if abs(_dv) > DIPOL_STEP_WARN:
            print("      ⚠ 阶跃偏大：正常在 1.5 eV 以内。可能体系带净电荷、"
                  "cell 里混入第二块 slab，或真空轴判错 —— 先查 NELECT 与结构。")
        raw = input("  [?] 功函数取哪一侧 (1=近表 / 2=对侧, 回车默认 1): ").strip() or "1"
        side = "far" if raw in ("2", "far", "对侧") else "near"
        print(f"  [√] 取{'对侧' if side == 'far' else '近表'}平台"
              f"（{len(multi)}/{len(entries)} 个构型有多个平台）")
    else:
        side = "far" if use_far else "near"

    # 第三遍：按选择算功函数
    rows = []
    for entry in entries:
        name = entry["name"]
        if entry["state"] is not None:
            rows.append((name, None, None, None, entry["state"]))
            continue
        e_fermi = entry["e_fermi"]
        levels = entry["levels"]
        note = entry["note"]
        if not levels:
            rows.append((name, e_fermi, None, None, note))
            continue
        e_vac = (levels[-1] if side == "far" else levels[0])[1]
        if len(levels) > 1:
            _dv = levels[-1][1] - levels[0][1]
            note += (f"；ΔΦ(对侧−近表) = {_dv:+.3f} eV"
                     + "（取" + ("对侧" if side == "far" else "近表") + "平台）")
            if abs(_dv) > DIPOL_STEP_WARN:
                note += ("  ⚠ 阶跃过大：正常偶极阶跃多在 1.5 eV 以内，"
                         "请检查体系是否带净电荷、cell 里是否混入了第二块 slab")
        # 标注母计算是否收敛（不收敛也照常出功函数，只是备注里写明）
        try:
            if inspect_calc_dir(entry["dir"])["state"] != STATE_OK:
                note = "弛豫未收敛；" + note
        except Exception:
            pass
        rows.append((name, e_fermi, e_vac, e_vac - e_fermi, note))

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
