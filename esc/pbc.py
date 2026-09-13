# -*- coding: utf-8 -*-
"""
VASPFLOW PBC: 配体及聚阴离子 p-带中心与阴离子活性分析
增强版：
1. 取消强制 E_max=0，允许自由选择并给出物理指导
2. 增加能量窗口敏感性分析
3. 报告中明确局限性与使用建议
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
    start_row = last_idx + 4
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
    with open(dat_path, 'r', encoding='utf-8', errors='ignore') as f:
        header = None
        for line in f:
            if line.strip().startswith("#Energy") or line.strip().startswith("# Energy"):
                header = line.strip()
                break
    if not header:
        return None, None, None
    col_names = re.split(r'\s+', header.lstrip('#').strip())
    raw_data = np.loadtxt(dat_path, comments='#')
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


def calc_p_band_center(energy, dos, emin, emax, delta_ef=1.0):
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    integral = integrate_curve(sub_dos, sub_e)

    near_mask = (energy >= max(emin, -delta_ef)) & (energy <= min(emax, 0.0))
    n_near = integrate_curve(np.abs(dos[near_mask]), energy[near_mask]) if np.any(near_mask) else 0.0

    if integral < 1e-4:
        return 0.0, 0.0, n_near
    center = integrate_curve(sub_e * sub_dos, sub_e) / integral
    return center, integral, n_near


def band_center_sensitivity(energy, dos, windows=None):
    """p-带中心能量窗口敏感性分析"""
    if windows is None:
        windows = [
            (-10.0, 0.0),
            (-8.0, 0.0),
            (-6.0, 0.0),
            (-4.0, 0.0),
            (-10.0, 2.0),
            (-6.0, 2.0),
        ]
    results = {}
    centers = []
    for emin, emax in windows:
        c, _, _ = calc_p_band_center(energy, dos, emin, emax)
        key = f"[{emin:.1f},{emax:.1f}]"
        results[key] = c
        centers.append(c)
    centers = np.array(centers)
    variation = {
        'mean': float(np.mean(centers)),
        'std': float(np.std(centers)),
        'max_diff': float(np.max(centers) - np.min(centers)),
        'min': float(np.min(centers)),
        'max': float(np.max(centers))
    }
    return results, variation


def generate_pbc_reports(results, emin, emax, delta_ef, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "PBC_REPORT_TOTAL.txt"
    orb_rpt = cwd_path / "PBC_REPORT_ORBITAL.txt"
    sens_rpt = cwd_path / "PBC_REPORT_SENSITIVITY.txt"

    near_header = f"N_p(EF-{delta_ef:.2f}eV)"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 145 + "\n")
        f.write("                   LIGAND / POLYANION p-BAND CENTER & ANIONIC REDOX REPORT\n")
        f.write(f" Primary Window: [{emin:.3f}, {emax:.3f}] eV | Front-Line: [{-delta_ef:.2f}, 0.00] eV\n")
        f.write("=" * 145 + "\n")
        f.write(f"{'Target/Group':^16} | {'Line#':^14} | {'p-Center':^10} | {'N_p(int)':^10} | {near_header:^14} | "
                f"{'Mag':^8} | {'Lability':^14} | {'Stability':^10}\n")
        f.write("-" * 145 + "\n")
        for r in results:
            p = r['total']
            if p['p_center'] >= -2.0 or (p['p_near_ef'] / max(delta_ef, 0.1)) >= 0.40:
                lab = "High (Active)"
            elif p['p_center'] >= -3.5:
                lab = "Moderate"
            else:
                lab = "Low (Inert)"
            maxdiff = r.get('sensitivity', {}).get('variation', {}).get('max_diff', 0.0)
            stab = "Stable" if maxdiff < 0.5 else ("Moderate" if maxdiff < 1.0 else "Sensitive")
            f.write(f"{r['tag']:^16} | {r['line_label']:^14} | {p['p_center']:^10.3f} | {p['p_int']:^10.3f} | "
                    f"{p['p_near_ef']:^14.3f} | {r.get('mag',0):^8.3f} | {lab:^14} | {stab:^10}\n")
        f.write("=" * 145 + "\n")
        f.write(" [EXPLANATION & LIMITATIONS]\n")
        f.write("  1. p-Center          : First-moment of p-states in the chosen window.\n")
        f.write("  2. Default E_max=0.0 : Recommended for pure anionic-redox (occupied states only).\n")
        f.write("  3. Higher E_max      : May be used for covalent groups (CN, PO4...) if antibonding\n")
        f.write("                         ligand states above E_F are intentionally included.\n")
        f.write("  4. Stability         : From multi-window sensitivity (see SENSITIVITY report).\n")
        f.write("  5. Lability          : Qualitative ranking based on center position + near-EF density.\n")
        f.write("=" * 145 + "\n")

    with open(orb_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 140 + "\n")
        f.write("                  p-ORBITAL RESOLVED CENTERS & SPIN SPLITTING\n")
        f.write(f" Window: [{emin:.3f}, {emax:.3f}] eV\n")
        f.write("=" * 140 + "\n")
        f.write(f"{'Target/Group':^16} | {'Line#':^12} | {'Spin':^5} | {'px':^9} | {'py':^9} | {'pz':^9} | "
                f"{'p-Center':^10} | {'Δex(p)':^10}\n")
        f.write("-" * 140 + "\n")
        for r in results:
            delta_ex = r['DW']['p_center'] - r['UP']['p_center']
            for spin in ['UP', 'DW']:
                s = r[spin]
                dex = f"{delta_ex:.3f}" if spin == 'DW' else "-"
                f.write(f"{r['tag']:^16} | {r['line_label']:^12} | {spin:^5} | {s['px'][0]:^9.3f} | "
                        f"{s['py'][0]:^9.3f} | {s['pz'][0]:^9.3f} | {s['p_center']:^10.3f} | {dex:^10}\n")
            f.write("-" * 140 + "\n")
        f.write("=" * 140 + "\n")

    with open(sens_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 110 + "\n")
        f.write("                  p-BAND CENTER ENERGY-WINDOW SENSITIVITY\n")
        f.write("=" * 110 + "\n")
        f.write(f"{'Target/Group':^16} | {'Primary':^10} | {'Mean':^9} | {'Std':^8} | {'MaxDiff':^9} | "
                f"{'Min':^9} | {'Max':^9} | {'Stability':^10}\n")
        f.write("-" * 110 + "\n")
        for r in results:
            var = r.get('sensitivity', {}).get('variation', {})
            primary = r['total']['p_center']
            maxdiff = var.get('max_diff', 0.0)
            stab = "Stable" if maxdiff < 0.5 else ("Moderate" if maxdiff < 1.0 else "Sensitive")
            f.write(f"{r['tag']:^16} | {primary:^10.3f} | {var.get('mean',0):^9.3f} | {var.get('std',0):^8.3f} | "
                    f"{maxdiff:^9.3f} | {var.get('min',0):^9.3f} | {var.get('max',0):^9.3f} | {stab:^10}\n")
        f.write("=" * 110 + "\n")
        f.write(" MaxDiff < 0.5 eV → Stable; 0.5–1.0 → Moderate; >1.0 → Sensitive to window.\n")
        f.write("=" * 110 + "\n")

    return total_rpt, orb_rpt, sens_rpt


def run_pbc_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW PBC: 配体/聚阴离子 p-带中心分析（增强版）")
    print("    · 自由能量窗口  · 敏感性分析  · 清晰物理指导")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 缺失 POSCAR 或 DOSCAR！")
        return

    lattice, elem_order, atom_map, _ = parse_poscar_full(poscar_f)
    print("\n[+] 元素统计:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个")

    detected = detect_polyanion_groups(atom_map, lattice)
    if detected:
        print("\n    🔗 识别到的成键/聚阴离子基团:")
        for gname, glist in detected.items():
            print(f"       • {gname}: {len(glist)} 个 (平均键长 {glist[0]['avg_dist']:.3f} Å)")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)

    hints = list(detected.keys()) if detected else []
    hints += [e for e in ['C', 'N', 'O', 'S', 'P', 'F', 'Cl'] if e in elem_order]
    default_str = ", ".join(hints[:3]) if hints else "O"
    print(f"\n[示例] 单原子 'O, N' | 基团 'CN, PO' | 混合 'C, N, CN'")
    raw = input(f"[?] 目标 (回车默认 '{default_str}'): ").strip() or default_str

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
            else:
                print(f"[-] '{t}' 无法识别，跳过")

    if not calc_singles and not calc_groups:
        print("[-] 无有效目标。")
        return

    # 提取单原子 p-DOS
    print("\n" + "=" * 90)
    print(" 🚀 提取/归档单原子 p-DOS")
    print("=" * 90)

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
        if extract_single_atom_p_dos(g_idx, tag, dest, cwd=base_dir):
            print(f"  [√] {dest.name}")
        else:
            print(f"  [-] {tag} 失败")

    # 基团融合 + 任务列表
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
        print(f"\n📁 融合基团 [{gtype}] → ./{gfolder.name}/")
        for g in groups:
            dest = gfolder / f"{g['tag']}_pdos.dat"
            entries = [(a['global_idx'], single_files[a['global_idx']]) for a in g['constituents']]
            merge_group_pdos_file(entries, dest, g['tag'], g['line_label'])
            gmag = sum(mag_moments.get(a['global_idx'], 0.0) for a in g['constituents'])
            tasks.append({
                'type': 'group', 'tag': g['tag'], 'line_label': g['line_label'],
                'file': dest, 'global_idx': g['line_label'], 'mag': gmag
            })
            print(f"  [√] {dest.name} (R_avg={g['avg_dist']:.3f} Å)")

    print(f"\n[√] 共准备 {len(tasks)} 个分析目标")

    # 能量窗口配置（已取消强制）
    print("\n" + "=" * 90)
    print(" 📊 配置 p-带中心能量窗口")
    print("=" * 90)
    print(" 💡 原则:")
    print("    1. 阴离子氧化还原分析 → 推荐 E_max = 0.0（只统计已占价带）")
    print("    2. 强共价基团（CN、PO4 等）若需包含反键态 → 可适当提高 E_max")
    print("    3. 本脚本会额外进行多窗口敏感性分析")

    actual_min = -12.0
    for t in tasks:
        if t['file'].exists():
            e, _, _ = parse_pdos_file(t['file'])
            if e is not None and len(e) > 0:
                actual_min = float(np.min(e))
                break
    rec_emin = max(-10.0, actual_min)

    emin_in = input(f"  [?] E_min (回车默认 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] E_max (回车默认 0.00；需要反键态时可提高): ").strip()
    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else 0.0

    delta_in = input("  [?] 前线窗口 ΔE (回车默认 1.0): ").strip()
    delta_ef = float(delta_in) if delta_in else 1.0

    print(f"\n  [+] 主窗口: [{emin:.2f}, {emax:.2f}] eV | 前线: [{-delta_ef:.2f}, 0.00] eV")

    # 计算
    p_orbs = ['px', 'py', 'pz']
    results = []

    for task in tasks:
        if not task['file'].exists():
            continue
        energy, col_names, data = parse_pdos_file(task['file'])
        if energy is None:
            continue

        res = {'tag': task['tag'], 'line_label': task['line_label'], 'mag': task['mag'],
               'total': {}, 'UP': {}, 'DW': {}}
        dos_dict = {'UP': {}, 'DW': {}, 'TOTAL': {}}

        if task['type'] == 'single':
            gnum = task['global_idx']
            for orb in p_orbs:
                u_c, d_c = find_p_orbital_cols(col_names, gnum, orb)
                dos_up = np.abs(data[:, u_c]) if u_c is not None else np.zeros_like(energy)
                dos_dw = np.abs(data[:, d_c]) if d_c is not None else np.zeros_like(energy)
                dos_dict['UP'][orb] = dos_up
                dos_dict['DW'][orb] = dos_dw
                dos_dict['TOTAL'][orb] = dos_up + dos_dw
        else:
            col_map = {'px': (1, 2), 'py': (3, 4), 'pz': (5, 6)}
            for orb in p_orbs:
                u_c, d_c = col_map[orb]
                dos_up = np.abs(data[:, u_c])
                dos_dw = np.abs(data[:, d_c])
                dos_dict['UP'][orb] = dos_up
                dos_dict['DW'][orb] = dos_dw
                dos_dict['TOTAL'][orb] = dos_up + dos_dw

        for orb in p_orbs:
            for sk, dkey in [('total', 'TOTAL'), ('UP', 'UP'), ('DW', 'DW')]:
                c, integ, nnear = calc_p_band_center(energy, dos_dict[dkey][orb], emin, emax, delta_ef)
                res[sk][orb] = (c, integ, nnear)

        for sk in ['total', 'UP', 'DW']:
            target = dos_dict['TOTAL'] if sk == 'total' else dos_dict[sk]
            all_p = target['px'] + target['py'] + target['pz']
            pc, pint, pnear = calc_p_band_center(energy, all_p, emin, emax, delta_ef)
            res[sk]['p_center'] = pc
            res[sk]['p_int'] = pint
            res[sk]['p_near_ef'] = pnear

        # 敏感性分析
        all_p_dos = dos_dict['TOTAL']['px'] + dos_dict['TOTAL']['py'] + dos_dict['TOTAL']['pz']
        sens_res, sens_var = band_center_sensitivity(energy, all_p_dos)
        res['sensitivity'] = {'windows': sens_res, 'variation': sens_var}

        results.append(res)

    rpt_tot, rpt_orb, rpt_sens = generate_pbc_reports(results, emin, emax, delta_ef, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 完成！报告已生成:")
    print(f"    • 总览     : {rpt_tot.resolve()}")
    print(f"    • 轨道分解 : {rpt_orb.resolve()}")
    print(f"    • 敏感性   : {rpt_sens.resolve()}")
    print("=" * 90)

    print("\n📋 【预览】")
    print(f"{'Target/Group':^16} | {'p-Center':^10} | {'N_p':^9} | {'Near-EF':^10} | {'Lability':^14} | {'Stability':^10}")
    print("-" * 90)
    for r in results[:12]:
        p = r['total']
        maxdiff = r['sensitivity']['variation'].get('max_diff', 0)
        stab = "Stable" if maxdiff < 0.5 else ("Moderate" if maxdiff < 1.0 else "Sensitive")
        if p['p_center'] >= -2.0 or (p['p_near_ef'] / max(delta_ef, 0.1)) >= 0.40:
            lab = "High (Active)"
        elif p['p_center'] >= -3.5:
            lab = "Moderate"
        else:
            lab = "Low (Inert)"
        print(f"{r['tag']:^16} | {p['p_center']:^10.3f} | {p['p_int']:^9.3f} | {p['p_near_ef']:^10.3f} | "
              f"{lab:^14} | {stab:^10}")
    if len(results) > 12:
        print(f"{'...':^90} (共 {len(results)} 个)")
    print("-" * 90)
    print("注：默认 E_max=0 适合阴离子氧化还原；敏感性见独立报告。\n")


if __name__ == "__main__":
    run_pbc_workflow(sys.argv[1:])