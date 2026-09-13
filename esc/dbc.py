# -*- coding: utf-8 -*-
"""
VASPFLOW DBC: 过渡金属 d-带中心与前线活性分析
增强版：
1. 能量窗口敏感性分析
2. 轨道占据数 + 磁矩自洽检查（仅提供数据，不自动下结论）
3. 10Dq 明确为带中心近似值
4. 更稳健的 eg 填充描述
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


def parse_poscar_elements(poscar_path="POSCAR"):
    poscar_p = Path(poscar_path)
    if not poscar_p.exists():
        return None, None

    with open(poscar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [line.strip() for line in f if line.strip()]

    scale = float(lines[1].split()[0])
    lattice = np.array([[float(x) for x in lines[i].split()[:3]] for i in range(2, 5)]) * scale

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


def calc_band_center(energy, dos, emin, emax, delta_ef=1.0):
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    integral_dos = integrate_curve(sub_dos, sub_e)

    occ_mask = (sub_e <= 0.0)
    n_occ = integrate_curve(sub_dos[occ_mask], sub_e[occ_mask]) if np.any(occ_mask) else 0.0

    near_mask = (energy >= max(emin, -delta_ef)) & (energy <= min(emax, 0.0))
    n_near_ef = integrate_curve(np.abs(dos[near_mask]), energy[near_mask]) if np.any(near_mask) else 0.0

    if integral_dos < 1e-5:
        return 0.0, 0.0, 0.0, n_near_ef
    center = integrate_curve(sub_e * sub_dos, sub_e) / integral_dos
    return center, integral_dos, n_occ, n_near_ef


def band_center_sensitivity(energy, dos, windows=None):
    """能量窗口敏感性分析"""
    if windows is None:
        windows = [
            (-10.0, 0.0),
            (-8.0, 0.0),
            (-6.0, 2.0),
            (-4.0, 2.0),
            (-2.0, 6.0),
            (-10.0, 6.0),
        ]
    results = {}
    centers = []
    for emin, emax in windows:
        c, _, _, _ = calc_band_center(energy, dos, emin, emax)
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


def classify_eg_filling(n_eg_occ):
    """更稳健的 eg 填充描述（避免硬阈值）"""
    if n_eg_occ < 0.40:
        return "eg << 1 (Very Low)"
    elif n_eg_occ < 0.75:
        return "eg < 1 (Low)"
    elif 0.75 <= n_eg_occ <= 1.35:
        return "eg ~ 1 (Near Optimal)"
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
    """
    占据数 + 磁矩自洽检查。
    只提供诊断信息，不自动决定价态或自旋态。
    """
    report = {
        'n_occ_d': n_occ_d,
        'n_occ_eg': n_occ_eg,
        'n_occ_t2g': n_occ_t2g,
        'mag': mag_moment,
        'warnings': [],
        'notes': []
    }

    # 整数偏离检查
    if abs(n_occ_d - round(n_occ_d)) > 0.35:
        report['warnings'].append(f"n_d={n_occ_d:.2f} 明显偏离整数 → 杂化较强或投影半径影响")

    if abs(n_occ_eg - round(n_occ_eg)) > 0.30:
        report['notes'].append(f"n_eg={n_occ_eg:.2f} 非整数（正常，因杂化）")

    # 磁矩提示
    unpaired_est = abs(mag_moment)
    if unpaired_est > 0.25:
        report['notes'].append(f"磁矩 ≈ {mag_moment:.2f} μB ≈ {unpaired_est:.1f} 未配对电子")

    # 粗略自旋倾向提示（仅参考）
    if n_occ_d > 4.5 and unpaired_est < 1.3:
        report['notes'].append("磁矩较小，可能偏向 Low-Spin 或强共价（需人工确认）")
    elif unpaired_est > 2.8:
        report['notes'].append("磁矩较大，可能偏向 High-Spin（需人工确认）")

    return report


def generate_dbc_reports(results, emin, emax, delta_ef, cwd="."):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "DBC_REPORT_TOTAL.txt"
    orb_rpt_path = cwd_path / "DBC_REPORT_ORBITAL.txt"
    sens_rpt_path = cwd_path / "DBC_REPORT_SENSITIVITY.txt"

    near_col_header = f"N_d(EF-{delta_ef:.2f}eV)"

    # 1. TOTAL 报告
    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 200 + "\n")
        f.write("                  TRANSITION METAL d-BAND CENTER & eg OCCUPATION REPORT - TOTAL DOS\n")
        f.write(f" Primary Window: [{emin:.3f}, {emax:.3f}] eV | Front-Line: [{-delta_ef:.2f}, 0.00] eV\n")
        f.write("=" * 200 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'d-Center':^10} | {'eg-Center':^10} | {'t2g-Center':^11} | {'10Dq_approx':^12} | "
                f"{'N_d(occ)':^9} | {near_col_header:^14} | {'n_eg':^8} | {'eg_Filling':^18} | {'Mag':^7} | {'Activity':^12} | {'Occ_Note':^20}\n")
        f.write("-" * 200 + "\n")

        for r in results:
            d_tot = r['total']
            ten_dq_approx = d_tot['eg_center'] - d_tot['t2g_center']
            eg_fill = classify_eg_filling(d_tot['eg_occ'])
            act = classify_activity(d_tot['d_center'], d_tot['d_near_ef'], delta_ef)
            occ_note = "; ".join(r['occ_check']['warnings'][:1]) if r['occ_check']['warnings'] else "OK"

            f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {d_tot['d_center']:^10.3f} | {d_tot['eg_center']:^10.3f} | "
                    f"{d_tot['t2g_center']:^11.3f} | {ten_dq_approx:^12.3f} | {d_tot['d_occ']:^9.3f} | "
                    f"{d_tot['d_near_ef']:^14.3f} | {d_tot['eg_occ']:^8.3f} | {eg_fill:^18} | {r['mag']:^7.3f} | "
                    f"{act:^12} | {occ_note:^20}\n")

        f.write("=" * 200 + "\n")
        f.write(" [EXPLANATION & LIMITATIONS]\n")
        f.write("  1. d/eg/t2g-Center     : First-moment centers within the primary energy window.\n")
        f.write("  2. 10Dq_approx         : eg_center - t2g_center. INCLUDES hybridization shifts.\n")
        f.write("                         This is NOT pure spectroscopic crystal-field 10Dq.\n")
        f.write("  3. N_d / n_eg          : Integrated occupation below E_F. Affected by projector radius & hybridization.\n")
        f.write("  4. eg_Filling          : Qualitative descriptor only. Do not treat as exact integer filling.\n")
        f.write("  5. Occ_Note            : Flags significant deviation from integer occupation (strong hybridization).\n")
        f.write("  6. Sensitivity report  : See DBC_REPORT_SENSITIVITY.txt for window dependence.\n")
        f.write("=" * 200 + "\n")

    # 2. 轨道分解报告
    with open(orb_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 160 + "\n")
        f.write("                  d-ORBITAL RESOLVED BAND CENTERS & SPIN SPLITTING\n")
        f.write(f" Window: [{emin:.3f}, {emax:.3f}] eV\n")
        f.write("=" * 160 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^5} | {'dz2':^8} | {'dx2-y2':^8} | {'dxy':^8} | {'dxz':^8} | {'dyz':^8} | "
                f"{'eg_c':^9} | {'t2g_c':^9} | {'d_c':^9} | {'Δex(d)':^10}\n")
        f.write("-" * 160 + "\n")
        for r in results:
            delta_ex = r['DW']['d_center'] - r['UP']['d_center']
            for spin in ['UP', 'DW']:
                s = r[spin]
                dex = f"{delta_ex:.3f}" if spin == 'DW' else "-"
                f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {spin:^5} | {s['dz2'][0]:^8.3f} | {s['dx2-y2'][0]:^8.3f} | "
                        f"{s['dxy'][0]:^8.3f} | {s['dxz'][0]:^8.3f} | {s['dyz'][0]:^8.3f} | "
                        f"{s['eg_center']:^9.3f} | {s['t2g_center']:^9.3f} | {s['d_center']:^9.3f} | {dex:^10}\n")
            f.write("-" * 160 + "\n")
        f.write("=" * 160 + "\n")

    # 3. 敏感性报告
    with open(sens_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 120 + "\n")
        f.write("                  d-BAND CENTER ENERGY-WINDOW SENSITIVITY ANALYSIS\n")
        f.write("=" * 120 + "\n")
        f.write(f"{'Atom':^8} | {'Primary':^10} | {'Mean':^9} | {'Std':^8} | {'MaxDiff':^9} | {'Min':^9} | {'Max':^9} | {'Stability':^12}\n")
        f.write("-" * 120 + "\n")
        for r in results:
            sens = r.get('sensitivity', {})
            var = sens.get('variation', {})
            primary = r['total']['d_center']
            std = var.get('std', 0.0)
            maxdiff = var.get('max_diff', 0.0)
            stability = "Stable" if maxdiff < 0.6 else ("Moderate" if maxdiff < 1.2 else "Sensitive")
            f.write(f"{r['tag']:^8} | {primary:^10.3f} | {var.get('mean',0):^9.3f} | {std:^8.3f} | "
                    f"{maxdiff:^9.3f} | {var.get('min',0):^9.3f} | {var.get('max',0):^9.3f} | {stability:^12}\n")
        f.write("=" * 120 + "\n")
        f.write(" Stability: MaxDiff < 0.6 eV → Stable; 0.6–1.2 → Moderate; >1.2 → Sensitive to window choice.\n")
        f.write(" If Sensitive, carefully justify the energy window used for conclusions.\n")
        f.write("=" * 120 + "\n")

    return total_rpt_path, orb_rpt_path, sens_rpt_path


def run_dbc_workflow(args=None):
    """增强版 DBC：能量窗口敏感性 + 占据/磁矩检查"""
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW DBC: 过渡金属 d-带中心分析（增强版）")
    print("    · 能量窗口敏感性  · 占据数+磁矩自洽检查  · 10Dq 明确为近似值")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 缺失 POSCAR 或 DOSCAR！")
        return

    elem_order, atom_map = parse_poscar_elements(poscar_f)
    print("\n[+] 检测到的元素:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个原子")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)
    if mag_moments:
        print(f"[+] 从 OUTCAR 读取到 {len(mag_moments)} 个原子磁矩")
    else:
        print("[-] 未检测到磁矩信息，将默认为 0")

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

    total_atoms = sum(len(a) for _, a in element_groups)
    print(f"[√] 锁定 {total_atoms} 个目标原子")

    # 阶段一：提取 PDOS
    print("\n" + "=" * 90)
    print(" 🚀 [阶段一] 提取并归档 d-DOS 文件")
    print("=" * 90)

    atom_file_tasks = []
    for el, atoms in element_groups:
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        for a in atoms:
            g_idx, tag = a['global_idx'], a['tag']
            dest = el_folder / f"{tag}_pdos.dat"
            atom_file_tasks.append((g_idx, tag, dest))
            if dest.exists() and dest.stat().st_size > 0:
                print(f"  [o] 已存在: {dest.name}")
                continue
            if extract_single_atom_d_dos(g_idx, tag, dest, cwd=base_dir):
                print(f"  [√] 生成: {dest.name}")
            else:
                print(f"  [-] 失败: {tag}")

    # 阶段二：能量窗口
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 配置能量窗口")
    print("=" * 90)

    actual_min, actual_max = -10.0, 6.0
    for _, _, dat in atom_file_tasks:
        if dat.exists():
            e, _, _ = parse_pdos_file(dat)
            if e is not None and len(e) > 0:
                actual_min = float(np.min(e))
                actual_max = float(np.max(e))
                break

    rec_emin = max(-10.0, actual_min)
    rec_emax = min(6.0, actual_max)

    print(" 💡 积分原则:")
    print("    · eg* 反键态常位于导带，建议 E_max 覆盖到 +5~+6 eV")
    print("    · 本脚本会额外进行多窗口敏感性分析")
    print(f"    · 能谱范围: [{actual_min:.2f}, {actual_max:.2f}] eV")

    emin_in = input(f"  [?] E_min (回车默认 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] E_max (回车默认 {rec_emax:.2f}): ").strip()
    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    delta_ef_in = input("  [?] 前线窗口 ΔE (回车默认 1.0 eV): ").strip()
    delta_ef = float(delta_ef_in) if delta_ef_in else 1.0

    print(f"\n  [+] 主窗口: [{emin:.2f}, {emax:.2f}] eV | 前线: [{-delta_ef:.2f}, 0.00] eV")

    # 计算
    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    results = []

    for g_idx, tag, dat_file in atom_file_tasks:
        if not dat_file.exists():
            continue
        energy, col_names, data = parse_pdos_file(dat_file)
        if energy is None:
            continue

        atom_mag = mag_moments.get(g_idx, 0.0)
        atom_res = {'tag': tag, 'global_idx': g_idx, 'mag': atom_mag,
                    'total': {}, 'UP': {}, 'DW': {}}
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
                c, integ, n_occ, _ = calc_band_center(energy, dos, emin, emax, delta_ef)
                atom_res[spin_key][orb] = (c, integ, n_occ)

        # 汇总 eg / t2g / all-d
        for spin_key in ['total', 'UP', 'DW']:
            target = dos_dict['TOTAL'] if spin_key == 'total' else dos_dict[spin_key]
            eg_dos = target['dz2'] + target['dx2-y2']
            t2g_dos = target['dxy'] + target['dxz'] + target['dyz']
            all_d = eg_dos + t2g_dos

            eg_c, _, eg_occ, _ = calc_band_center(energy, eg_dos, emin, emax, delta_ef)
            t2g_c, _, t2g_occ, _ = calc_band_center(energy, t2g_dos, emin, emax, delta_ef)
            d_c, _, d_occ, d_near = calc_band_center(energy, all_d, emin, emax, delta_ef)

            atom_res[spin_key]['eg_center'] = eg_c
            atom_res[spin_key]['t2g_center'] = t2g_c
            atom_res[spin_key]['d_center'] = d_c
            atom_res[spin_key]['eg_occ'] = eg_occ
            atom_res[spin_key]['t2g_occ'] = t2g_occ
            atom_res[spin_key]['d_occ'] = d_occ
            atom_res[spin_key]['d_near_ef'] = d_near

        # 敏感性分析（对 total d）
        all_d_dos = dos_dict['TOTAL']['dz2'] + dos_dict['TOTAL']['dx2-y2'] + \
                    dos_dict['TOTAL']['dxy'] + dos_dict['TOTAL']['dxz'] + dos_dict['TOTAL']['dyz']
        sens_results, sens_var = band_center_sensitivity(energy, all_d_dos)
        atom_res['sensitivity'] = {'windows': sens_results, 'variation': sens_var}

        # 占据 + 磁矩检查
        atom_res['occ_check'] = check_occupation_magnetism(
            atom_res['total']['d_occ'],
            atom_res['total']['eg_occ'],
            atom_res['total']['t2g_occ'],
            atom_mag
        )

        results.append(atom_res)

    rpt_total, rpt_orb, rpt_sens = generate_dbc_reports(results, emin, emax, delta_ef, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 分析完成！报告已生成:")
    print(f"    • 总览报告     : {rpt_total.resolve()}")
    print(f"    • 轨道分解报告 : {rpt_orb.resolve()}")
    print(f"    • 敏感性报告   : {rpt_sens.resolve()}")
    print("=" * 90)

    # 终端预览
    print("\n📋 【主窗口结果预览】")
    print(f"{'Atom':^8} | {'d-Center':^10} | {'10Dq_approx':^12} | {'N_d':^8} | {'n_eg':^8} | {'eg_Filling':^18} | {'Mag':^7} | {'Stability':^10}")
    print("-" * 110)
    for r in results[:12]:
        d = r['total']
        ten_dq = d['eg_center'] - d['t2g_center']
        eg_fill = classify_eg_filling(d['eg_occ'])
        maxdiff = r['sensitivity']['variation'].get('max_diff', 0)
        stab = "Stable" if maxdiff < 0.6 else ("Moderate" if maxdiff < 1.2 else "Sensitive")
        print(f"{r['tag']:^8} | {d['d_center']:^10.3f} | {ten_dq:^12.3f} | {d['d_occ']:^8.3f} | "
              f"{d['eg_occ']:^8.3f} | {eg_fill:^18} | {r['mag']:^7.3f} | {stab:^10}")
    if len(results) > 12:
        print(f"{'...':^110} (共 {len(results)} 个位点)")
    print("-" * 110)
    print("注：10Dq_approx 含杂化效应；Stability 来自多窗口敏感性分析。\n")


if __name__ == "__main__":
    run_dbc_workflow(sys.argv[1:])