# -*- coding: utf-8 -*-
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


def parse_poscar_elements(poscar_path="POSCAR"):
    poscar_p = Path(poscar_path)
    if not poscar_p.exists():
        return None, None

    with open(poscar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [line.strip() for line in f if line.strip()]

    line5_parts = lines[5].split()
    if line5_parts[0].isalpha():
        elements = line5_parts
        counts = [int(x) for x in lines[6].split()]
    else:
        counts = [int(x) for x in line5_parts]
        elements = [f"X{i+1}" for i in range(len(counts))]

    atom_map = {el: [] for el in elements}
    current_idx = 1
    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag = f"{el}{local_i}"
            atom_map[el].append({'global_idx': current_idx, 'tag': tag, 'elem': el})
            current_idx += 1

    return elements, atom_map


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    elements, _ = parse_poscar_elements(poscar_p)
    if not elements:
        return hubbard_map

    ldau_active = False
    lda_l_list, lda_u_list = [], []

    with open(incar_p, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            clean = line.split('#')[0].split('!')[0].split(';')[0].strip()
            if not clean or '=' not in clean:
                continue

            tag_part, val_part = clean.split('=', 1)
            tag_part = tag_part.strip().upper()

            if tag_part == 'LDAU':
                val = val_part.strip().upper()
                if val in ['.TRUE.', 'TRUE', '.T.', 'T', '1']:
                    ldau_active = True
            elif tag_part == 'LDAUL':
                # 仅匹配正负整数，自动规避 (Orbitals... 等非数字注释
                raw_ints = re.findall(r'[-+]?\b\d+\b', val_part)
                lda_l_list = [int(x) for x in raw_ints]
            elif tag_part == 'LDAUU':
                # 仅匹配浮点数和整数
                raw_floats = re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)
                lda_u_list = [float(x) for x in raw_floats]

    if ldau_active and len(lda_l_list) == len(elements) and len(lda_u_list) == len(elements):
        for el, l_val, u_val in zip(elements, lda_l_list, lda_u_list):
            hubbard_map[el] = {'LDAUL': l_val, 'LDAUU': u_val}
    return hubbard_map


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


def extract_single_atom_d_dos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)
    src_file = Path(cwd) / "PDOS_USER.dat"
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] 错误: VASPKIT 提取原子 {tag} (#{g_idx}) 失败！")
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


def find_d_orbital_cols(col_names, g_idx, orb_name):
    up_idx, dw_idx = None, None
    target_tag = f"_{g_idx}_"
    orb_keyword_map = {
        'dz2': ['dz2', 'z2'],
        'dx2-y2': ['dx2-y', 'dx2-y2', 'x2-y'],
        'dxy': ['dxy'],
        'dxz': ['dxz'],
        'dyz': ['dyz']
    }
    keywords = orb_keyword_map.get(orb_name, [orb_name])
    for idx, col in enumerate(col_names[1:], 1):
        col_lower = col.lower()
        if target_tag not in col_lower:
            continue
        matched = any(kw in col_lower for kw in keywords)
        if matched:
            if col_lower.startswith("up"):
                up_idx = idx
            elif col_lower.startswith("dw"):
                dw_idx = idx
            elif up_idx is None and dw_idx is None:
                up_idx = idx
    return up_idx, dw_idx


def calc_moments_segmented(energy, dos, emin_occ, emin_cfs, emax_cfs, delta_ef=1.0):
    mask_occ = (energy >= emin_occ) & (energy <= 0.0)
    sub_e_occ = energy[mask_occ]
    sub_dos_occ = np.abs(dos[mask_occ])
    int_occ = integrate_curve(sub_dos_occ, sub_e_occ)
    center_occ = (integrate_curve(sub_e_occ * sub_dos_occ, sub_e_occ) / int_occ) if int_occ > 1e-5 else 0.0

    mask_cfs = (energy >= emin_cfs) & (energy <= emax_cfs)
    sub_e_cfs = energy[mask_cfs]
    sub_dos_cfs = np.abs(dos[mask_cfs])
    int_cfs = integrate_curve(sub_dos_cfs, sub_e_cfs)
    center_cfs = (integrate_curve(sub_e_cfs * sub_dos_cfs, sub_e_cfs) / int_cfs) if int_cfs > 1e-5 else center_occ

    near_mask = (energy >= max(emin_occ, -delta_ef)) & (energy <= 0.0)
    n_near = integrate_curve(np.abs(dos[near_mask]), energy[near_mask]) if np.any(near_mask) else 0.0

    return center_occ, center_cfs, int_occ, n_near


def band_center_sensitivity(energy, dos, emin_base=-10.0):
    windows = [
        (emin_base, 0.0),
        (emin_base + 2.0, 0.0),
        (emin_base + 4.0, 0.0),
        (-5.0, 0.0),
        (-4.0, 0.0),
    ]
    results = {}
    centers = []
    for emin, emax in windows:
        mask = (energy >= emin) & (energy <= emax)
        sub_e = energy[mask]
        sub_dos = np.abs(dos[mask])
        integ = integrate_curve(sub_dos, sub_e)
        c = (integrate_curve(sub_e * sub_dos, sub_e) / integ) if integ > 1e-5 else 0.0
        key = f"[{emin:.1f},0.0]"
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


def classify_eg_filling(n_eg_occ):
    if n_eg_occ < 0.40:
        return "eg << 1 (Very Low)"
    elif n_eg_occ < 0.75:
        return "eg < 1 (Low)"
    elif 0.75 <= n_eg_occ <= 1.35:
        return "eg ~ 1 (Optimal)"
    elif 1.35 < n_eg_occ <= 2.30:
        return "eg ~ 2 (Filled)"
    else:
        return "eg > 2 (High)"


def classify_activity(d_center, d_near, delta_ef):
    density = d_near / max(delta_ef, 0.1)
    if d_center >= -1.5 or density >= 0.50:
        return "Very High"
    elif d_center >= -2.5:
        return "High"
    elif d_center >= -4.0:
        return "Moderate"
    else:
        return "Deep (Inert)"


def check_occupation_magnetism(n_occ_d, n_occ_eg, n_occ_t2g, mag_moment):
    report = {'n_occ_d': n_occ_d, 'mag': mag_moment, 'warnings': []}
    if abs(n_occ_d - round(n_occ_d)) > 0.35:
        report['warnings'].append(f"n_d={n_occ_d:.2f}非整数(共价杂化与RWIGS球截断共同导致)")
    return report


def generate_dbc_reports(results, emin_occ, emin_cfs, emax_cfs, delta_ef, cwd="."):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "DBC_REPORT_TOTAL.txt"
    orb_rpt_path = cwd_path / "DBC_REPORT_ORBITAL.txt"
    sens_rpt_path = cwd_path / "DBC_REPORT_SENSITIVITY.txt"
    near_col_header = f"N_d(EF-{delta_ef:.2f}eV)"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 205 + "\n")
        f.write("                  TRANSITION METAL d-BAND CENTER & eg OCCUPATION REPORT - TOTAL DOS\n")
        f.write(f" Nørskov Occupied Window: [{emin_occ:.2f}, 0.00] eV | CFS Manifold Window: [{emin_cfs:.2f}, {emax_cfs:.2f}] eV (Includes Antibonding eg*)\n")
        f.write("=" * 205 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(occ)':^13} | {'eg-Center(cfs)':^14} | {'t2g-Center(cfs)':^16} | {'10Dq_approx':^12} | "
                f"{'N_d(occ)':^9} | {near_col_header:^14} | {'n_eg(occ)':^10} | {'eg_Filling':^16} | {'Mag':^7} | {'Activity':^11} | {'Stability':^10}\n")
        f.write("-" * 205 + "\n")

        for r in results:
            d_tot = r['total']
            ten_dq_approx = d_tot['eg_center_cfs'] - d_tot['t2g_center_cfs']
            eg_fill = classify_eg_filling(d_tot['eg_occ'])
            act = classify_activity(d_tot['d_center_occ'], d_tot['d_near_ef'], delta_ef)
            maxdiff = r['sensitivity']['variation'].get('max_diff', 0.0)
            stab = "Stable" if maxdiff < 0.4 else ("Moderate" if maxdiff < 0.8 else "Sensitive")

            f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {d_tot['d_center_occ']:^13.3f} | {d_tot['eg_center_cfs']:^14.3f} | "
                    f"{d_tot['t2g_center_cfs']:^16.3f} | {ten_dq_approx:^12.3f} | {d_tot['d_occ']:^9.3f} | "
                    f"{d_tot['d_near_ef']:^14.3f} | {d_tot['eg_occ']:^10.3f} | {eg_fill:^16} | {r['mag']:^7.3f} | "
                    f"{act:^11} | {stab:^10}\n")

        f.write("=" * 205 + "\n")
        f.write(" [EXPLANATION & LIMITATIONS]\n")
        f.write("  1. d-Center(occ)       : First-moment center strictly integrated over occupied valence states [E_min, 0.00 eV] (Nørskov model).\n")
        f.write("  2. eg/t2g-Center(cfs)  : Manifold centers integrated over [E_min_cfs, E_max_cfs] including conduction antibonding eg* states.\n")
        f.write("  3. 10Dq_approx         : eg_center(cfs) - t2g_center(cfs). Represents ligand-field splitting inclusive of hybridization.\n")
        f.write("  4. N_d(occ) & n_eg(occ): Strictly occupied electron counts below Fermi level. Non-integer deviations originate from\n")
        f.write("                           both covalent hybridization and Wigner-Seitz sphere projection cutoff (RWIGS).\n")
        f.write("  5. Stability           : Energy window sensitivity exclusively tested across occupied bands (see DBC_REPORT_SENSITIVITY.txt).\n")
        f.write("=" * 205 + "\n")

    with open(orb_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 165 + "\n")
        f.write("                  d-ORBITAL RESOLVED BAND CENTERS & SPIN SPLITTING\n")
        f.write(f" CFS Window: [{emin_cfs:.2f}, {emax_cfs:.2f}] eV | Occupied d-Window: [{emin_occ:.2f}, 0.00] eV\n")
        f.write("=" * 165 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^5} | {'dz2':^8} | {'dx2-y2':^8} | {'dxy':^8} | {'dxz':^8} | {'dyz':^8} | "
                f"{'eg_cfs':^9} | {'t2g_cfs':^9} | {'d_occ':^9} | {'Δex(d)':^10}\n")
        f.write("-" * 165 + "\n")
        for r in results:
            delta_ex = r['DW']['d_center_occ'] - r['UP']['d_center_occ']
            for spin in ['UP', 'DW']:
                s = r[spin]
                dex = f"{delta_ex:.3f}" if spin == 'DW' else "-"
                f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {spin:^5} | {s['dz2'][1]:^8.3f} | {s['dx2-y2'][1]:^8.3f} | "
                        f"{s['dxy'][1]:^8.3f} | {s['dxz'][1]:^8.3f} | {s['dyz'][1]:^8.3f} | "
                        f"{s['eg_center_cfs']:^9.3f} | {s['t2g_center_cfs']:^9.3f} | {s['d_center_occ']:^9.3f} | {dex:^10}\n")
            f.write("-" * 165 + "\n")
        f.write("=" * 165 + "\n")

    with open(sens_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 125 + "\n")
        f.write("                  OCCUPIED d-BAND CENTER ENERGY-WINDOW SENSITIVITY ANALYSIS\n")
        f.write("=" * 125 + "\n")
        f.write(f"{'Atom':^8} | {'Primary(occ)':^13} | {'Mean':^9} | {'Std':^8} | {'MaxDiff':^9} | {'Min':^9} | {'Max':^9} | {'Stability':^12}\n")
        f.write("-" * 125 + "\n")
        for r in results:
            var = r['sensitivity']['variation']
            primary = r['total']['d_center_occ']
            maxdiff = var.get('max_diff', 0.0)
            stability = "Stable" if maxdiff < 0.4 else ("Moderate" if maxdiff < 0.8 else "Sensitive")
            f.write(f"{r['tag']:^8} | {primary:^13.3f} | {var.get('mean',0):^9.3f} | {var.get('std',0):^8.3f} | "
                    f"{maxdiff:^9.3f} | {var.get('min',0):^9.3f} | {var.get('max',0):^9.3f} | {stability:^12}\n")
        f.write("=" * 125 + "\n")
        f.write(" Note: Stability tested purely on occupied windows [-X, 0.0] eV to evaluate Hammer-Nørskov robustness.\n")
        f.write("=" * 125 + "\n")

    return total_rpt_path, orb_rpt_path, sens_rpt_path


def run_dbc_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW DBC: 过渡金属 d-带中心与前线活性分析（物理完全解耦版）")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"
    incar_f = base_dir / "INCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 缺失 POSCAR 或 DOSCAR！")
        return

    elem_order, atom_map = parse_poscar_elements(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f)

    if hubbard_info:
        print("[+] 成功从 INCAR 识别到 DFT+U 参数:")
        for el, p_data in hubbard_info.items():
            if p_data['LDAUU'] > 0:
                print(f"    • {el:<4s}: U = {p_data['LDAUU']:.2f} eV (l = {p_data['LDAUL']})")

    raw_target = input("\n[?] 请输入目标过渡金属 (如 'Fe' 或 'Fe, Co'): ").strip()
    if not raw_target:
        print("[-] 未输入元素，退出。")
        return

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_target) if x.strip()]
    element_groups = []
    for t in tokens:
        matched = next((k for k in elem_order if k.lower() == t.lower()), None)
        if matched:
            element_groups.append((matched, atom_map[matched]))
        else:
            print(f"[-] 警告: '{t}' 不在 POSCAR 中，已跳过")

    if not element_groups:
        print("[-] 无有效目标原子，退出。")
        return

    # 阶段一：提取 PDOS
    atom_file_tasks = []
    for el, atoms in element_groups:
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        for a in atoms:
            g_idx, tag = a['global_idx'], a['tag']
            dest = el_folder / f"{tag}_pdos.dat"
            atom_file_tasks.append((g_idx, tag, dest))
            if dest.exists() and dest.stat().st_size > 0:
                continue
            extract_single_atom_d_dos(g_idx, tag, dest, cwd=base_dir)

    # 阶段二：配置能量窗口
    actual_min, actual_max = -10.0, 6.0
    for _, _, dat in atom_file_tasks:
        if dat.exists():
            e, _, _ = parse_pdos_file(dat)
            if e is not None and len(e) > 0:
                actual_min, actual_max = float(np.min(e)), float(np.max(e))
                break

    rec_emin_occ = max(-10.0, actual_min)
    rec_emin_cfs = -2.50
    rec_emax_cfs = min(6.0, actual_max)

    print("\n" + "=" * 90)
    print(" 💡 【能带积分区间选型指引】:")
    print(f"    1. 催化价电子已占 d-Center 固化在 [{rec_emin_occ:.2f}, 0.00] eV (Nørskov 纯占有态理论)")
    print(f"    2. 晶体场 10Dq 流形重心推荐窗口 [{rec_emin_cfs:.2f}, {rec_emax_cfs:.2f}] eV (覆盖导带反键态并避开深能级成键带)")
    print("=" * 90)

    e_occ_in = input(f"  [?] 价带 d-Center 下限 (eV, 回车默认 {rec_emin_occ:.2f}): ").strip()
    emin_occ = float(e_occ_in) if e_occ_in else rec_emin_occ
    e_cfs_min_in = input(f"  [?] CFS 裂分下限 (eV, 回车默认 {rec_emin_cfs:.2f}): ").strip()
    emin_cfs = float(e_cfs_min_in) if e_cfs_min_in else rec_emin_cfs
    e_cfs_max_in = input(f"  [?] CFS 裂分上限 (eV, 必须覆盖导带, 回车默认 {rec_emax_cfs:.2f}): ").strip()
    emax_cfs = float(e_cfs_max_in) if e_cfs_max_in else rec_emax_cfs
    delta_ef_in = input("  [?] 前线活性窗口 ΔE (eV, 回车默认 1.0 eV): ").strip()
    delta_ef = float(delta_ef_in) if delta_ef_in else 1.0

    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    results = []

    for g_idx, tag, dat_file in atom_file_tasks:
        if not dat_file.exists():
            continue
        energy, col_names, data = parse_pdos_file(dat_file)
        if energy is None:
            continue

        atom_mag = mag_moments.get(g_idx, 0.0)
        atom_res = {'tag': tag, 'global_idx': g_idx, 'mag': atom_mag, 'total': {}, 'UP': {}, 'DW': {}}
        dos_dict = {'UP': {}, 'DW': {}, 'TOTAL': {}}

        for orb in d_orbitals:
            up_col, dw_col = find_d_orbital_cols(col_names, g_idx, orb)
            dos_up = np.abs(data[:, up_col]) if up_col is not None else np.zeros_like(energy)
            dos_dw = np.abs(data[:, dw_col]) if dw_col is not None else np.zeros_like(energy)
            dos_tot = dos_up + dos_dw
            dos_dict['UP'][orb] = dos_up
            dos_dict['DW'][orb] = dos_dw
            dos_dict['TOTAL'][orb] = dos_tot

            for spin_key, dos in [('total', dos_tot), ('UP', dos_up), ('DW', dos_dw)]:
                c_occ, c_cfs, int_occ, _ = calc_moments_segmented(energy, dos, emin_occ, emin_cfs, emax_cfs, delta_ef)
                atom_res[spin_key][orb] = (c_occ, c_cfs, int_occ)

        for spin_key in ['total', 'UP', 'DW']:
            target = dos_dict['TOTAL'] if spin_key == 'total' else dos_dict[spin_key]
            eg_dos = target['dz2'] + target['dx2-y2']
            t2g_dos = target['dxy'] + target['dxz'] + target['dyz']
            all_d = eg_dos + t2g_dos

            _, eg_cfs, eg_occ, _ = calc_moments_segmented(energy, eg_dos, emin_occ, emin_cfs, emax_cfs, delta_ef)
            _, t2g_cfs, t2g_occ, _ = calc_moments_segmented(energy, t2g_dos, emin_occ, emin_cfs, emax_cfs, delta_ef)
            d_occ_c, d_cfs_c, d_occ, d_near = calc_moments_segmented(energy, all_d, emin_occ, emin_cfs, emax_cfs, delta_ef)

            atom_res[spin_key]['eg_center_cfs'] = eg_cfs
            atom_res[spin_key]['t2g_center_cfs'] = t2g_cfs
            atom_res[spin_key]['d_center_occ'] = d_occ_c
            atom_res[spin_key]['d_center_cfs'] = d_cfs_c
            atom_res[spin_key]['eg_occ'] = eg_occ
            atom_res[spin_key]['t2g_occ'] = t2g_occ
            atom_res[spin_key]['d_occ'] = d_occ
            atom_res[spin_key]['d_near_ef'] = d_near

        all_d_tot = dos_dict['TOTAL']['dz2'] + dos_dict['TOTAL']['dx2-y2'] + \
                    dos_dict['TOTAL']['dxy'] + dos_dict['TOTAL']['dxz'] + dos_dict['TOTAL']['dyz']
        sens_results, sens_var = band_center_sensitivity(energy, all_d_tot, emin_base=emin_occ)
        atom_res['sensitivity'] = {'windows': sens_results, 'variation': sens_var}
        atom_res['occ_check'] = check_occupation_magnetism(
            atom_res['total']['d_occ'], atom_res['total']['eg_occ'], atom_res['total']['t2g_occ'], atom_mag
        )
        results.append(atom_res)

    rpt_total, rpt_orb, rpt_sens = generate_dbc_reports(results, emin_occ, emin_cfs, emax_cfs, delta_ef, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 分析大功告成！报告已导出:")
    print(f"    • 总览报告     : {rpt_total.resolve()}")
    print(f"    • 轨道分解报告 : {rpt_orb.resolve()}")
    print(f"    • 敏感性报告   : {rpt_sens.resolve()}")
    print("=" * 90)

    print("\n📋 【计算结果预览 (物理完全解耦版)】")
    print(f"{'Atom':^8} | {'d-Center(occ)':^13} | {'eg(cfs)':^9} | {'t2g(cfs)':^9} | {'10Dq_approx':^12} | {'n_eg(occ)':^10} | {'eg_Filling':^16} | {'Stability':^10}")
    print("-" * 105)
    for r in results[:12]:
        d = r['total']
        ten_dq = d['eg_center_cfs'] - d['t2g_center_cfs']
        eg_fill = classify_eg_filling(d['eg_occ'])
        maxdiff = r['sensitivity']['variation'].get('max_diff', 0.0)
        stab = "Stable" if maxdiff < 0.4 else ("Moderate" if maxdiff < 0.8 else "Sensitive")
        print(f"{r['tag']:^8} | {d['d_center_occ']:^13.3f} | {d['eg_center_cfs']:^9.3f} | {d['t2g_center_cfs']:^9.3f} | "
              f"{ten_dq:^12.3f} | {d['eg_occ']:^10.3f} | {eg_fill:^16} | {stab:^10}")
    print("-" * 105 + "\n")


if __name__ == "__main__":
    run_dbc_workflow(sys.argv[1:])