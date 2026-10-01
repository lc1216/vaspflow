# -*- coding: utf-8 -*-
"""
VASPFLOW PBC: 配体/聚阴离子 p-带中心与阴离子活性分析引擎
专用于配体 p 轨道，支持基于平谷认定标准 (态密度阈值 + 最小能宽) 自适应划分物理能区并分块输出报告
"""

import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path


def integrate_curve(y, x):
    if hasattr(np, 'trapezoid'):
        return np.trapezoid(y, x)
    return np.trapz(y, x)


def parse_poscar_full(poscar_path="POSCAR"):
    poscar_p = Path(poscar_path)
    if not poscar_p.exists():
        return None, None, None, None

    with open(poscar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [line.strip() for line in f if line.strip()]

    scale = float(lines[1].split()[0])
    lattice = np.array([[float(x) for x in lines[i].split()[:3]] for i in range(2, 5)]) * scale

    line5_parts = lines[5].split()
    if line5_parts[0].isalpha():
        elements = line5_parts
        counts = [int(x) for x in lines[6].split()]
        check_start_idx = 7
    else:
        counts = [int(x) for x in line5_parts]
        elements = [f"X{i+1}" for i in range(len(counts))]
        check_start_idx = 6

    is_direct = True
    coord_start = check_start_idx
    for idx in range(check_start_idx, len(lines)):
        first_word = lines[idx].split()[0].lower()
        if first_word.startswith('s'):
            continue
        elif first_word.startswith('d'):
            is_direct = True
            coord_start = idx + 1
            break
        elif first_word.startswith('c') or first_word.startswith('k'):
            is_direct = False
            coord_start = idx + 1
            break

    atom_map = {el: [] for el in elements}
    coords = []
    current_idx = 1
    row_idx = coord_start

    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag = f"{el}{local_i}"
            c_parts = [float(x) for x in lines[row_idx].split()[:3]]
            row_idx += 1
            atom_map[el].append({
                'global_idx': current_idx,
                'local_idx': local_i,
                'tag': tag,
                'elem': el,
                'coord_raw': np.array(c_parts)
            })
            coords.append(c_parts)
            current_idx += 1

    coords = np.array(coords)
    cart_coords = np.dot(coords, lattice) if is_direct else coords * scale

    for el in elements:
        for item in atom_map[el]:
            item['cart_coord'] = cart_coords[item['global_idx'] - 1]

    return lattice, elements, atom_map, cart_coords


def parse_outcar_last_magnetic_moments(outcar_path="OUTCAR"):
    outcar_p = Path(outcar_path)
    if not outcar_p.exists():
        return {}
    mag_dict = {}
    with open(outcar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    block_indices = [i for i, line in enumerate(lines) if "magnetization (x)" in line]
    if not block_indices:
        return {}
    last_idx = block_indices[-1]
    # 从表头往下找第一条数据行（以原子序号开头），不再假定固定偏移 4 行：
    # 若 OUTCAR 表头没有空行，固定偏移会正好落在 "-----" 规则行上并立即 break，
    # 使所有磁矩静默变成 0.0。
    start_row = last_idx + 1
    while start_row < len(lines):
        _s = lines[start_row].strip()
        if _s and not _s.startswith("---") and _s.split()[0].isdigit():
            break
        start_row += 1
    for line in lines[start_row:]:
        line_str = line.strip()
        if not line_str or line_str.startswith("---") or line_str.startswith("tot") or "total charge" in line_str:
            break
        parts = line_str.split()
        if len(parts) >= 5:
            try:
                mag_dict[int(parts[0])] = float(parts[-1])
            except ValueError:
                continue
    return mag_dict


def pbc_distance(coord1, coord2, lattice):
    diff = coord1 - coord2
    inv_lat = np.linalg.inv(lattice)
    frac_diff = np.dot(diff, inv_lat)
    frac_diff -= np.round(frac_diff)
    cart_diff = np.dot(frac_diff, lattice)
    return float(np.linalg.norm(cart_diff))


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
                        d = pbc_distance(c['cart_coord'], l['cart_coord'], lattice)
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
                        d = pbc_distance(c['cart_coord'], l['cart_coord'], lattice)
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
    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)
    src_file = Path(cwd) / "PDOS_USER.dat"
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] VASPKIT 提取 {tag} (#{g_idx}) 失败！")
        return False
    shutil.copy2(src_file, dest_file)
    return True


def parse_pdos_file(dat_path):
    # 先做存在性/有效性检查：旧实现在调用方未校验文件时直接 open()，
    # 提取失败会抛 FileNotFoundError 打断整个流程，而不是被 "energy is None" 跳过。
    dat_path = Path(dat_path)
    if not dat_path.exists() or dat_path.stat().st_size == 0:
        return None, None, None
    try:
        with open(dat_path, 'r', encoding='utf-8', errors='ignore') as f:
            header = None
            for line in f:
                if line.strip().startswith("#Energy") or line.strip().startswith("# Energy"):
                    header = line.strip()
                    break
        if not header:
            return None, None, None
        col_names = re.split(r'\s+', header.lstrip('#').strip())
        raw_data = np.loadtxt(dat_path, comments='#', ndmin=2)
    except Exception:
        return None, None, None
    if raw_data.size == 0 or raw_data.shape[0] == 0:
        return None, None, None
    return raw_data[:, 0], col_names, raw_data


def find_p_orbital_cols(col_names, g_idx, orb_name):
    up_idx, dw_idx = None, None
    for idx, col in enumerate(col_names[1:], 1):
        clean_col = col.lower().replace('-', '')
        if f"_{g_idx}_" not in clean_col:
            continue
        if orb_name.lower() in clean_col:
            if clean_col.startswith("up"):
                up_idx = idx
            elif clean_col.startswith("dw"):
                dw_idx = idx
            elif not up_idx and not dw_idx:
                up_idx = idx
    return up_idx, dw_idx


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
            u_c, d_c = find_p_orbital_cols(cols, g_idx, orb)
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


def calc_band_moments(energy, dos, e_min, e_max):
    mask = (energy >= e_min) & (energy <= e_max)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    integral = integrate_curve(sub_dos, sub_e)
    if integral < 1e-4:
        return 0.0, 0.0
    center = integrate_curve(sub_e * sub_dos, sub_e) / integral
    return center, integral


def detect_zero_dos_midpoints(energy, total_dos, tol=0.05, min_gap_width=0.15):
    is_zero = (total_dos <= tol)
    zero_regions = []
    in_gap = False
    start_idx = 0

    for i, z in enumerate(is_zero):
        if z and not in_gap:
            in_gap = True
            start_idx = i
        elif not z and in_gap:
            in_gap = False
            e_start = energy[start_idx]
            e_end = energy[i - 1]
            if (e_end - e_start) >= min_gap_width:
                zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0, float(np.min(total_dos[start_idx:i]))))

    if in_gap:
        e_start = energy[start_idx]
        e_end = energy[-1]
        if (e_end - e_start) >= min_gap_width:
            zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0, float(np.min(total_dos[start_idx:]))))

    return zero_regions


def construct_p_subband_windows(energy, total_dos, tol=0.05, min_gap_width=0.15):
    zero_regions = detect_zero_dos_midpoints(energy, total_dos, tol=tol, min_gap_width=min_gap_width)
    valleys = [r[2] for r in zero_regions]
    e_min_total = float(np.min(energy))

    deep_zeros = [r for r in zero_regions if r[1] < -5.0]
    val_bottom = deep_zeros[-1][2] if deep_zeros else max(-10.0, e_min_total)

    internal_val_valleys = [v for v in valleys if -3.8 < v < -1.5]

    windows = []
    windows.append({
        'label': 'Full Occupied p-Band (完整已占据 p-带)',
        'type': 'p-Full',
        'e_min': val_bottom,
        'e_max': 0.00
    })

    if internal_val_valleys:
        split_pt = internal_val_valleys[0]
        windows.append({
            'label': f'Frontier p-Band (前线高活性态，截断于平谷中点 {split_pt:.2f} eV)',
            'type': 'p-Frontier',
            'e_min': split_pt,
            'e_max': 0.00
        })
        windows.append({
            'label': f'Deep p-Bonding Band (深层配位成键骨架带)',
            'type': 'p-Deep',
            'e_min': val_bottom,
            'e_max': split_pt
        })

    return windows, zero_regions


def generate_pbc_dynamic_reports(window_results, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "PBC_REPORT_TOTAL.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 165 + "\n")
        f.write("              LIGAND / POLYANION p-BAND CENTER REPORT (ZERO-DOS SUB-BAND PARTITION)\n")
        f.write("=" * 165 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 165 + "\n")
            f.write(f"  [REGION]: {info['label']}\n")
            f.write(f"  [WINDOW]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV (Zero-DOS Midpoint Boundary)\n")
            f.write("#" * 165 + "\n")
            f.write(f"{'Target/Group':^16} | {'Line#':^14} | {'p-Center(eV)':^14} | {'N_p(int)':^12} | {'Mag':^8} | {'Redox Lability':^25}\n")
            f.write("-" * 165 + "\n")

            for r in res:
                pc = r['p_center']
                if pc >= -1.60:
                    lab = "High (Active / Frontier)"
                elif pc >= -2.80:
                    lab = "Moderate"
                else:
                    lab = "Deep / Inert"
                f.write(f"{r['tag']:^16} | {r['line_label']:^14} | {pc:^14.3f} | {r['p_int']:^12.3f} | {r.get('mag',0):^8.3f} | {lab:^25}\n")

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

    lattice, elem_order, atom_map, _ = parse_poscar_full(poscar_f)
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
                u_c, d_c = find_p_orbital_cols(col_names, t['global_idx'], orb)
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

    auto_windows, zero_regions = construct_p_subband_windows(common_energy, sum_total_dos, tol=tol, min_gap_width=min_gap_width)

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙】:")
    for idx, r in enumerate(zero_regions, 1):
        print(f"    [{idx}] 区间: [{r[0]:.3f}, {r[1]:.3f}] eV (跨度 {r[1]-r[0]:.3f} eV, 谷底极小 {r[3]:.4f})  -->  中点: {r[2]:.3f} eV")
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

    rpt_path = generate_pbc_dynamic_reports(window_results, cwd=base_dir)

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