# -*- coding: utf-8 -*-
"""
VASPFLOW PBC: 配体/聚阴离子 p-带中心分析引擎

分析完整已占据 p 带的一阶矩（标准 p-band center）。窗口构造与积分内核来自
esc/pdos_common.py，与 dbc/bca 共用同一份实现。
"""

import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path
from external import run_vaspkit

from .pdos_common import (
    has_content as _has_content,
    integrate_curve,
    parse_outcar_last_magnetic_moments,
    parse_pdos_file,
    find_orbital_cols,
    detect_zero_dos_midpoints,
    construct_band_windows,
    valley_diagnostics,
    calc_band_moments,
    resolve_energy_reference,
    format_reference,
    active_window_params,
    parse_param_overrides,
    format_window_params,
    read_poscar_full,
    mic_distance,
)


def detect_polyanion_groups(atom_map, lattice):
    poly_rules = [
        ('C', 'N', 1.35, 'CN'),
        ('P', 'O', 1.78, 'PO'),
        ('S', 'O', 1.65, 'SO'),
        ('B', 'O', 1.60, 'BO'),
        ('Si', 'O', 1.80, 'SiO')
    ]
    detected_groups = {}
    for central_el, ligand_el, cutoff, group_name in poly_rules:
        if central_el in atom_map and ligand_el in atom_map:
            groups_found = []
            c_atoms = atom_map[central_el]
            l_atoms = atom_map[ligand_el]
            if group_name == 'CN':
                for c in c_atoms:
                    best_l, min_d = None, 999.0
                    for l in l_atoms:
                        d = mic_distance(c['cart_coord'], l['cart_coord'], lattice)
                        if d < min_d:
                            min_d, best_l = d, l
                    if best_l is not None and min_d <= cutoff:
                        groups_found.append({
                            'tag': f"{c['tag']}-{best_l['tag']}",
                            'line_label': f"{c['global_idx']}-{best_l['global_idx']}",
                            'center': c,
                            'constituents': [c, best_l],
                            'avg_dist': min_d,
                            'group_type': 'CN'
                        })
            else:
                for c in c_atoms:
                    bonded = []
                    for l in l_atoms:
                        d = mic_distance(c['cart_coord'], l['cart_coord'], lattice)
                        if d <= cutoff:
                            bonded.append((l, d))
                    if bonded:
                        bonded.sort(key=lambda x: x[1])
                        lig_objs = [x[0] for x in bonded]
                        groups_found.append({
                            'tag': f"{c['tag']}-{group_name}_{len(bonded)}",
                            'line_label': f"{c['global_idx']}-(" + ",".join(str(x['global_idx']) for x in lig_objs) + ")",
                            'center': c,
                            'constituents': [c] + lig_objs,
                            'avg_dist': float(np.mean([x[1] for x in bonded])),
                            'group_type': group_name
                        })
            if groups_found:
                detected_groups[group_name] = groups_found
    return detected_groups


def extract_single_atom_p_dos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['px', 'py', 'pz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    src_file = Path(cwd) / "PDOS_USER.dat"
    if src_file.exists():
        src_file.unlink()
    ok, msg = run_vaspkit(cwd, input_str)
    if not ok:
        print(f"[-] VASPKIT 提取 {tag} (#{g_idx}) 失败: {msg}")
        return False
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] VASPKIT 提取 {tag} (#{g_idx}) 失败！")
        return False
    shutil.copy2(src_file, dest_file)
    return True


def merge_group_pdos_file(constituent_entries, out_file, tag_str, line_label):
    if not constituent_entries:
        return None
    first_idx, first_file = constituent_entries[0]
    e_base, _, _ = parse_pdos_file(first_file)
    if e_base is None:
        return None

    p_orbitals = ['px', 'py', 'pz']
    summed = {orb: {'up': np.zeros_like(e_base), 'dw': np.zeros_like(e_base)} for orb in p_orbitals}

    for g_idx, fpath in constituent_entries:
        e, cols, data = parse_pdos_file(fpath)
        if e is None:
            continue
        for orb in p_orbitals:
            u_c, d_c = find_orbital_cols(cols, g_idx, orb)
            if u_c is not None:
                summed[orb]['up'] += np.abs(data[:, u_c])
            if d_c is not None:
                summed[orb]['dw'] += np.abs(data[:, d_c])

    header = f"# Energy    {tag_str}_px_up    {tag_str}_px_dw    {tag_str}_py_up    {tag_str}_py_dw    {tag_str}_pz_up    {tag_str}_pz_dw\n"
    cols = [e_base]
    for orb in p_orbitals:
        cols.append(summed[orb]['up'])
        cols.append(summed[orb]['dw'])
    merged = np.column_stack(cols)

    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(f"# Group: {tag_str} (Atoms: {line_label})\n")
        f.write(header)
        np.savetxt(f, merged, fmt="%.6f", delimiter="    ")
    return out_file


def generate_pbc_dynamic_reports(window_results, cwd=".", ref_info=None, win_params=None):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "PBC_REPORT_TOTAL.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 165 + "\n")
        f.write("                    LIGAND / POLYANION p-BAND CENTER REPORT\n")
        f.write("=" * 165 + "\n")
        f.write(" [能量轴参考系]\n")
        f.write((format_reference(ref_info) if ref_info else "    (未做能量轴参考系判定)") + "\n")
        f.write("-" * 165 + "\n")
        f.write((format_window_params(win_params) if win_params else "    (未提供窗口参数)") + "\n")
        f.write("=" * 165 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 165 + "\n")
            f.write(f"  [REGION]: {info['label']}\n")
            f.write(f"  [WINDOW]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV (Zero-DOS Midpoint Boundary)\n")
            f.write("#" * 165 + "\n")
            f.write(f"{'Target/Group':^16} | {'Line#':^14} | {'p-Center(eV)':^14} | {'N_p(int)':^12} | {'Mag':^8}\n")
            f.write("-" * 165 + "\n")

            for r in res:
                # 不再按绝对能量阈值给 p 带中心贴"活性 / 惰性"标签：
                # 绝对能量只有相对费米能才有意义，且这类阈值是体系相关的经验数，
                # 不是普适判据。此处只如实给出 p 带中心与积分量。
                f.write(f"{r['tag']:^16} | {r['line_label']:^14} | {r['p_center']:^14.3f} | "
                        f"{r['p_int']:^12.3f} | {r.get('mag',0):^8.3f}\n")

            f.write("-" * 165 + "\n")

        f.write("\n" + "=" * 165 + "\n")
        f.write(" Note: Boundaries are strictly auto-detected from DOS zero-valleys to isolate genuine physical sub-bands.\n")
        f.write("=" * 165 + "\n")

    return total_rpt


def run_pbc_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW PBC: 配体/聚阴离子 p-带中心与动态平谷自适应分析")
    print("=" * 95)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 缺失 POSCAR 或 DOSCAR！")
        return

    # POSCAR 解析走共享内核（全仓唯一实现）
    geom = read_poscar_full(poscar_f)
    if geom is None:
        print("[-] 错误: 无法解析 POSCAR（文件缺失或格式异常）。")
        return
    lattice, elem_order, atom_map = geom['lattice'], geom['elements'], geom['atom_map']
    print("\n[+] 元素统计:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个")

    detected = detect_polyanion_groups(atom_map, lattice)
    if detected:
        print("\n    🔗 识别到的成键/聚阴离子基团:")
        for gname, glist in detected.items():
            print(f"       • 【{gname}】: {len(glist)} 个 (平均键长 {glist[0]['avg_dist']:.3f} Å)")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)

    hints = list(detected.keys()) if detected else []
    hints += [e for e in ['C', 'N', 'O', 'S', 'P', 'F', 'Cl'] if e in elem_order]
    default_str = ", ".join(hints[:3]) if hints else "O"
    raw = input(f"\n[?] 请输入计算目标 (回车默认 '{default_str}'): ").strip() or default_str

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw) if x.strip()]
    calc_singles, calc_groups = [], []

    for t in tokens:
        t_up = t.upper().replace('-', '')
        matched_g = next((k for k in detected if k.upper() == t_up), None)
        if matched_g:
            calc_groups.append((matched_g, detected[matched_g]))
        else:
            matched_el = next((k for k in elem_order if k.lower() == t.lower()), None)
            if matched_el:
                calc_singles.append((matched_el, atom_map[matched_el]))

    if not calc_singles and not calc_groups:
        print("[-] 无有效目标。")
        return

    needed = {}
    for el, atoms in calc_singles:
        for a in atoms:
            needed[a['global_idx']] = (a['tag'], el, a)
    for _, groups in calc_groups:
        for g in groups:
            for a in g['constituents']:
                needed[a['global_idx']] = (a['tag'], a['elem'], a)

    single_files = {}
    for g_idx, (tag, el, _) in needed.items():
        folder = base_dir / f"{el}_pdos"
        folder.mkdir(exist_ok=True)
        dest = folder / f"{tag}_pdos.dat"
        single_files[g_idx] = dest
        if dest.exists() and dest.stat().st_size > 0:
            continue
        extract_single_atom_p_dos(g_idx, tag, dest, cwd=base_dir)

    tasks = []
    for el, atoms in calc_singles:
        for a in atoms:
            tasks.append({
                'type': 'single', 'tag': a['tag'], 'line_label': str(a['global_idx']),
                'file': single_files[a['global_idx']], 'global_idx': a['global_idx'],
                'mag': mag_moments.get(a['global_idx'], 0.0)
            })

    for gtype, groups in calc_groups:
        gfolder = base_dir / (f"{gtype}_pdos" if "_" in gtype else f"{gtype[0]}_{gtype[1:]}_pdos")
        gfolder.mkdir(exist_ok=True)
        for g in groups:
            dest = gfolder / f"{g['tag']}_pdos.dat"
            entries = [(a['global_idx'], single_files[a['global_idx']]) for a in g['constituents']]
            merge_group_pdos_file(entries, dest, g['tag'], g['line_label'])
            gmag = sum(mag_moments.get(a['global_idx'], 0.0) for a in g['constituents'])
            tasks.append({
                'type': 'group', 'tag': g['tag'], 'line_label': g['line_label'],
                'file': dest, 'global_idx': g['line_label'], 'mag': gmag
            })

    p_orbs = ['px', 'py', 'pz']
    target_data_cache = []
    sum_total_dos = None
    common_energy = None

    for t in tasks:
        energy, col_names, data = parse_pdos_file(t['file'])
        if energy is None:
            continue
        if common_energy is None:
            common_energy = energy
            sum_total_dos = np.zeros_like(energy)

        tot_p = np.zeros_like(energy)
        if t['type'] == 'single':
            for orb in p_orbs:
                u_c, d_c = find_orbital_cols(col_names, t['global_idx'], orb)
                if u_c is not None: tot_p += np.abs(data[:, u_c])
                if d_c is not None: tot_p += np.abs(data[:, d_c])
        else:
            col_map = {'px': (1, 2), 'py': (3, 4), 'pz': (5, 6)}
            for orb in p_orbs:
                u_c, d_c = col_map[orb]
                tot_p += np.abs(data[:, u_c]) + np.abs(data[:, d_c])

        target_data_cache.append({'tag': t['tag'], 'line_label': t['line_label'], 'mag': t['mag'], 'dos': tot_p})
        sum_total_dos += tot_p

    # 若所有任务都被跳过（文件缺失或缺少 #Energy 表头），sum_total_dos/common_energy
    # 仍是 None；旧实现在这里 len(None) 直接 TypeError，后面还会把 None 传给 np.min。
    if common_energy is None or sum_total_dos is None:
        print("[-] 错误: 未能解析到任何有效的 PDOS 数据（文件缺失或缺少 #Energy 表头），流程中止。")
        return

    # 能量轴参考系判定：窗口上界硬编码 0.00 eV 隐含"已减费米能"，这里显式校验而不是默默假设
    ref = resolve_energy_reference(common_energy, sum_total_dos,
                                   outcar_path=base_dir / "OUTCAR",
                                   doscar_path=base_dir / "DOSCAR")
    print("\n" + "=" * 95)
    print(" 🧭 【能量轴参考系判定】")
    print(format_reference(ref))
    print("=" * 95)
    if ref['shift']:
        common_energy = common_energy + ref['shift']
        print(f"  [*] 已把能量轴平移 {ref['shift']:+.4f} eV，后续窗口统一按 E − E_F = 0 划定。")

    max_d = float(np.max(sum_total_dos)) if len(sum_total_dos) > 0 else 1.0
    rec_tol = max(0.05, round(max_d * 0.008, 4))
    rec_width = 0.15

    print("\n" + "=" * 95)
    print(" 🔍 【平谷判定标准控制 (Zero-DOS Valley Parameter Control)】:")
    print(f"    • 当前配体综合态密度最大峰值: {max_d:.2f} states/eV")
    print(f"    • 推荐平谷判定态密度阈值    : {rec_tol:.4f} states/eV (约占峰高 0.8%)")
    print(f"    • 推荐平谷最小连续能量宽度  : {rec_width:.2f} eV")
    print("=" * 95)

    tol_in = input(f"  [?] 输入平谷判定态密度阈值 (states/eV, 回车默认 {rec_tol:.4f}): ").strip()
    tol = float(tol_in) if tol_in else rec_tol

    width_in = input(f"  [?] 输入平谷最小连续能量宽度 (eV, 回车默认 {rec_width:.2f}): ").strip()
    min_gap_width = float(width_in) if width_in else rec_width

    par_in = input("  [?] 其余窗口参数 (格式 k=v,k=v；直接回车用默认): ").strip()
    win_params = active_window_params(parse_param_overrides(par_in))
    print(format_window_params(win_params, indent="      "))

    auto_windows, zero_regions = construct_band_windows(
        common_energy, sum_total_dos, tol=tol, min_gap_width=min_gap_width,
        full_label='Full Occupied p-Band (完整已占据 p-带)', full_type='p-Full',
        cond_label=None,          # pbc 只分析价带侧
        params=win_params,
    )

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙（仅作诊断，不参与切窗）】:")
    print(valley_diagnostics(zero_regions))
    print("=" * 95)

    print("\n📋 自动规划的子带积分方案:")
    for i, w in enumerate(auto_windows, 1):
        print(f"    方案 {i}: {w['label']:<60} | [{w['e_min']:.2f}, {w['e_max']:.2f}] eV")

    raw_user = input("\n[?] 直接回车执行全部物理子带分段计算，或输入自定义范围 (如 '-2.5, 0.0'): ").strip()
    if raw_user:
        try:
            parts = [float(x) for x in re.split(r'[,;\s]+', raw_user) if x]
            active_windows = [{'label': f'User [{parts[0]:.2f}, {parts[1]:.2f}] eV', 'type': 'User', 'e_min': parts[0], 'e_max': parts[1]}]
        except Exception:
            active_windows = auto_windows
    else:
        active_windows = auto_windows

    window_results = []
    for win in active_windows:
        w_min, w_max = win['e_min'], win['e_max']
        sub_res = []
        for d in target_data_cache:
            pc, pint = calc_band_moments(common_energy, d['dos'], w_min, w_max)
            sub_res.append({'tag': d['tag'], 'line_label': d['line_label'], 'mag': d['mag'], 'p_center': pc, 'p_int': pint})
        window_results.append({'info': win, 'results': sub_res})

    rpt_path = generate_pbc_dynamic_reports(window_results, cwd=base_dir, ref_info=ref,
                                            win_params=win_params)

    print("\n" + "=" * 95)
    print(f"[√] 分析大功告成！报告已导出至: {rpt_path.resolve()}")
    print("=" * 95)

    for win in window_results:
        info = win['info']
        res = win['results']
        print("\n" + "-" * 95)
        print(f" 📌 区域: {info['label']}  |  窗口: [{info['e_min']:.3f}, {info['e_max']:.3f}] eV")
        print("-" * 95)
        print(f"{'Target/Group':^16} | {'Line#':^14} | {'p-Center(eV)':^14} | {'N_p(int)':^12} | {'Mag':^8}")
        print("-" * 95)
        for r in res[:8]:
            print(f"{r['tag']:^16} | {r['line_label']:^14} | {r['p_center']:^14.3f} | {r['p_int']:^12.3f} | {r.get('mag',0):^8.3f}")
        if len(res) > 8:
            print(f"{'...':^95} (共 {len(res)} 条数据，完整见 PBC_REPORT_TOTAL.txt)")
    print("-" * 95 + "\n")


if __name__ == "__main__":
    run_pbc_workflow(sys.argv[1:])
