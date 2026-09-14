# -*- coding: utf-8 -*-
"""
VASPFLOW BCA: 过渡金属 d - 配体 p 能带中心耦合分析引擎
支持多金属与多配体自由组合与交叉配对分析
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
        return None, None, {}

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
    tag_to_global = {}
    current_idx = 1
    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag_local = f"{el}{local_i}"
            tag_global = f"{el}{current_idx}"
            atom_map[el].append({'global_idx': current_idx, 'tag': tag_local, 'elem': el})
            tag_to_global[tag_local] = current_idx
            tag_to_global[tag_global] = current_idx
            tag_to_global[str(current_idx)] = current_idx
            current_idx += 1

    return elements, atom_map, tag_to_global


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    elements, _, _ = parse_poscar_full(poscar_p)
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
                raw_ints = re.findall(r'[-+]?\b\d+\b', val_part)
                lda_l_list = [int(x) for x in raw_ints]
            elif tag_part == 'LDAUU':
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


def extract_single_atom_dos(g_idx, tag, dest_file, orbitals, cwd="."):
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


def find_orbital_cols(col_names, g_idx, orb_name):
    up_idx, dw_idx = None, None
    target_tag = f"_{g_idx}_"
    orb_keyword_map = {
        'dz2': ['dz2', 'z2'],
        'dx2-y2': ['dx2-y', 'dx2-y2', 'x2-y'],
        'dxy': ['dxy'],
        'dxz': ['dxz'],
        'dyz': ['dyz'],
        'px': ['px'],
        'py': ['py'],
        'pz': ['pz'],
        'tot': ['tot']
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


def calc_occupied_band_center(energy, dos, emin_occ):
    mask = (energy >= emin_occ) & (energy <= 0.0)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    int_occ = integrate_curve(sub_dos, sub_e)
    center = (integrate_curve(sub_e * sub_dos, sub_e) / int_occ) if int_occ > 1e-5 else 0.0
    return center, int_occ


def generate_bca_reports(results, emin_occ, cwd="."):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "BCA_REPORT_TOTAL.txt"
    spin_rpt_path = cwd_path / "BCA_REPORT_SPIN.txt"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 175 + "\n")
        f.write("                 BAND CENTER COUPLING ANALYSIS (BCA): TM d-BAND & LIGAND p-BAND REPORT\n")
        f.write(f" Occupied Window: [{emin_occ:.2f}, 0.00] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 175 + "\n")
        f.write(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(occ)':^13} | {'p-Center(occ)':^13} | {'Delta(d-p)':^11} | "
                f"{'N_d(occ)':^10} | {'N_p(occ)':^10} | {'TM-Mag(mu_B)':^12} | {'Coupling Character':^22}\n")
        f.write("-" * 175 + "\n")

        for r in results:
            delta_dp = r['d_center_occ'] - r['p_center_occ']
            char = "Strong Covalent" if abs(delta_dp) < 2.0 else ("Moderate" if abs(delta_dp) < 3.5 else "Ionic / Weak")
            f.write(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center_occ']:^13.3f} | {r['p_center_occ']:^13.3f} | {delta_dp:^11.3f} | "
                    f"{r['d_occ']:^10.3f} | {r['p_occ']:^10.3f} | {r['tm_mag']:^12.3f} | {char:^22}\n")

        f.write("=" * 175 + "\n")
        f.write(" [PHYSICAL DESCRIPTORS]\n")
        f.write("  1. Delta(d-p) = d-Center(occ) - p-Center(occ). Dictates ligand-to-metal charge transfer and covalent hybridization.\n")
        f.write("  2. Energy integration is strictly restricted to occupied states below Fermi level ([E_min, 0.00] eV).\n")
        f.write("=" * 175 + "\n")

    with open(spin_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 175 + "\n")
        f.write("                   SPIN-RESOLVED d-BAND & p-BAND CENTERS\n")
        f.write(f" Occupied Window: [{emin_occ:.2f}, 0.00] eV\n")
        f.write("=" * 175 + "\n")
        f.write(f"{'TM-Site':^10} | {'Ligand':^10} | {'Spin':^6} | {'d-Center(occ)':^13} | {'p-Center(occ)':^13} | {'Delta(d-p)':^11} | "
                f"{'N_d(occ)':^10} | {'N_p(occ)':^10}\n")
        f.write("-" * 175 + "\n")

        for r in results:
            for spin in ['UP', 'DW']:
                s_data = r[spin]
                delta_dp_s = s_data['d_center'] - s_data['p_center']
                f.write(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {spin:^6} | {s_data['d_center']:^13.3f} | {s_data['p_center']:^13.3f} | {delta_dp_s:^11.3f} | "
                        f"{s_data['d_occ']:^10.3f} | {s_data['p_occ']:^10.3f}\n")
            f.write("-" * 175 + "\n")
        f.write("=" * 175 + "\n")

    return total_rpt_path, spin_rpt_path


def run_bca_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW BCA: 过渡金属 d - 配体 p 能带中心耦合分析")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"
    incar_f = base_dir / "INCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 当前目录下缺失 POSCAR 或 DOSCAR！")
        return

    elem_order, atom_map, tag_to_global = parse_poscar_full(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f) if outcar_f.exists() else {}
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f)

    if hubbard_info:
        print("[+] 成功从本地 INCAR 中识别到 DFT+U 参数:")
        for el, info in hubbard_info.items():
            if info['LDAUU'] > 0:
                print(f"    • {el:<4s}: U = {info['LDAUU']:.2f} eV (l = {info['LDAUL']})")

    tm_input = input("\n[?] 请输入中心过渡金属元素 (支持多个，如 'Fe' 或 'Fe, Co'): ").strip()
    lig_input = input("[?] 请输入配位结合的配体阴离子元素 (支持多个，如 'C' 或 'C, N', 'O'): ").strip()

    if not tm_input or not lig_input:
        print("[-] 输入无效，流程退出。")
        return

    # 正则分词，兼容逗号、空格与分号
    tm_tokens = [x.strip() for x in re.split(r'[,;\s]+', tm_input) if x.strip()]
    lig_tokens = [x.strip() for x in re.split(r'[,;\s]+', lig_input) if x.strip()]

    tm_elements = []
    for t in tm_tokens:
        m = next((k for k in elem_order if k.lower() == t.lower()), None)
        if m:
            tm_elements.append(m)
        else:
            print(f"[-] 警告: 过渡金属 '{t}' 不在 POSCAR 中，已跳过。")

    lig_elements = []
    for l in lig_tokens:
        m = next((k for k in elem_order if k.lower() == l.lower()), None)
        if m:
            lig_elements.append(m)
        else:
            print(f"[-] 警告: 配体元素 '{l}' 不在 POSCAR 中，已跳过。")

    if not tm_elements or not lig_elements:
        print("[-] 错误: 未能在 POSCAR 中匹配到有效的过渡金属或配体元素！")
        return

    print(f"\n[+] 成功锁定分析组:")
    print(f"    • 过渡金属: {', '.join(tm_elements)}")
    print(f"    • 配体阴离子: {', '.join(lig_elements)}")

    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    p_orbitals = ['px', 'py', 'pz']

    # 提取所有指定金属的 d 态密度
    for tm in tm_elements:
        tm_folder = base_dir / f"{tm}_pdos"
        tm_folder.mkdir(parents=True, exist_ok=True)
        for a in atom_map[tm]:
            dest = tm_folder / f"{a['tag']}_pdos.dat"
            if not dest.exists() or dest.stat().st_size == 0:
                extract_single_atom_dos(a['global_idx'], a['tag'], dest, d_orbitals, cwd=base_dir)

    # 提取所有指定配体的 p 态密度
    for lig in lig_elements:
        lig_folder = base_dir / f"{lig}_pdos"
        lig_folder.mkdir(parents=True, exist_ok=True)
        for a in atom_map[lig]:
            dest = lig_folder / f"{a['tag']}_pdos.dat"
            if not dest.exists() or dest.stat().st_size == 0:
                extract_single_atom_dos(a['global_idx'], a['tag'], dest, p_orbitals, cwd=base_dir)

    # 探测可用能量下限
    actual_min = -10.0
    for tm in tm_elements:
        first_a = atom_map[tm][0]
        dat = base_dir / f"{tm}_pdos" / f"{first_a['tag']}_pdos.dat"
        if dat.exists():
            e, _, _ = parse_pdos_file(dat)
            if e is not None and len(e) > 0:
                actual_min = max(-10.0, float(np.min(e)))
                break

    e_occ_in = input(f"\n  [?] 价带已占态积分下限 E_min (eV, 回车默认 {actual_min:.2f}): ").strip()
    emin_occ = float(e_occ_in) if e_occ_in else actual_min

    # 分配配对关系（若输入数量相同则 1 对 1 配对，否则进行全组合交叉分析）
    coupling_pairs = []
    if len(tm_elements) == len(lig_elements) and len(tm_elements) > 1:
        print("\n[?] 检测到金属与配体输入数量相同，请选择配对模式:")
        print(f"    1. 顺序一对一分析 (如 {tm_elements[0]}-{lig_elements[0]}, {tm_elements[1]}-{lig_elements[1]})")
        print(f"    2. 全组合交叉分析 (每个金属都分别与所有配体耦合)")
        c_mode = input("    请选择模式 (回车默认 1): ").strip()
        if c_mode == '2':
            for tm in tm_elements:
                for lig in lig_elements:
                    coupling_pairs.append((tm, lig))
        else:
            for tm, lig in zip(tm_elements, lig_elements):
                coupling_pairs.append((tm, lig))
    else:
        for tm in tm_elements:
            for lig in lig_elements:
                coupling_pairs.append((tm, lig))

    # 计算各配体的平均 p-Band Center
    lig_stats = {}
    for lig in lig_elements:
        lig_folder = base_dir / f"{lig}_pdos"
        lig_p_centers = {'UP': [], 'DW': [], 'TOTAL': []}
        lig_p_occs = {'UP': [], 'DW': [], 'TOTAL': []}

        for a in atom_map[lig]:
            dat = lig_folder / f"{a['tag']}_pdos.dat"
            if not dat.exists():
                continue
            energy, col_names, data = parse_pdos_file(dat)
            if energy is None:
                continue

            p_up_tot = np.zeros_like(energy)
            p_dw_tot = np.zeros_like(energy)

            for orb in p_orbitals:
                u_c, d_c = find_orbital_cols(col_names, a['global_idx'], orb)
                if u_c is not None:
                    p_up_tot += np.abs(data[:, u_c])
                if d_c is not None:
                    p_dw_tot += np.abs(data[:, d_c])

            p_all_tot = p_up_tot + p_dw_tot

            c_up, n_up = calc_occupied_band_center(energy, p_up_tot, emin_occ)
            c_dw, n_dw = calc_occupied_band_center(energy, p_dw_tot, emin_occ)
            c_tot, n_tot = calc_occupied_band_center(energy, p_all_tot, emin_occ)

            lig_p_centers['UP'].append(c_up)
            lig_p_centers['DW'].append(c_dw)
            lig_p_centers['TOTAL'].append(c_tot)
            lig_p_occs['UP'].append(n_up)
            lig_p_occs['DW'].append(n_dw)
            lig_p_occs['TOTAL'].append(n_tot)

        lig_stats[lig] = {
            'c_up': float(np.mean(lig_p_centers['UP'])) if lig_p_centers['UP'] else 0.0,
            'c_dw': float(np.mean(lig_p_centers['DW'])) if lig_p_centers['DW'] else 0.0,
            'c_tot': float(np.mean(lig_p_centers['TOTAL'])) if lig_p_centers['TOTAL'] else 0.0,
            'n_up': float(np.mean(lig_p_occs['UP'])) if lig_p_occs['UP'] else 0.0,
            'n_dw': float(np.mean(lig_p_occs['DW'])) if lig_p_occs['DW'] else 0.0,
            'n_tot': float(np.mean(lig_p_occs['TOTAL'])) if lig_p_occs['TOTAL'] else 0.0,
        }

    results = []
    for tm, lig in coupling_pairs:
        tm_folder = base_dir / f"{tm}_pdos"
        l_stat = lig_stats[lig]

        for a in atom_map[tm]:
            dat = tm_folder / f"{a['tag']}_pdos.dat"
            if not dat.exists():
                continue
            energy, col_names, data = parse_pdos_file(dat)
            if energy is None:
                continue

            d_up_tot = np.zeros_like(energy)
            d_dw_tot = np.zeros_like(energy)

            for orb in d_orbitals:
                u_c, d_c = find_orbital_cols(col_names, a['global_idx'], orb)
                if u_c is not None:
                    d_up_tot += np.abs(data[:, u_c])
                if d_c is not None:
                    d_dw_tot += np.abs(data[:, d_c])

            d_all_tot = d_up_tot + d_dw_tot

            c_d_up, n_d_up = calc_occupied_band_center(energy, d_up_tot, emin_occ)
            c_d_dw, n_d_dw = calc_occupied_band_center(energy, d_dw_tot, emin_occ)
            c_d_tot, n_d_tot = calc_occupied_band_center(energy, d_all_tot, emin_occ)

            mag = mag_moments.get(a['global_idx'], 0.0)

            results.append({
                'tm_tag': a['tag'],
                'lig_tag': f"<{lig}>_mean",
                'tm_mag': mag,
                'd_center_occ': c_d_tot,
                'p_center_occ': l_stat['c_tot'],
                'd_occ': n_d_tot,
                'p_occ': l_stat['n_tot'],
                'UP': {
                    'd_center': c_d_up,
                    'p_center': l_stat['c_up'],
                    'd_occ': n_d_up,
                    'p_occ': l_stat['n_up']
                },
                'DW': {
                    'd_center': c_d_dw,
                    'p_center': l_stat['c_dw'],
                    'd_occ': n_d_dw,
                    'p_occ': l_stat['n_dw']
                }
            })

    rpt_total, rpt_spin = generate_bca_reports(results, emin_occ, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 分析大功告成！报告已导出:")
    print(f"    • 总览报告     : {rpt_total.resolve()}")
    print(f"    • 自旋分解报告 : {rpt_spin.resolve()}")
    print("=" * 90)

    print("\n📋 【计算结果预览】")
    print(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(occ)':^13} | {'p-Center(occ)':^13} | {'Delta(d-p)':^11} | {'TM-Mag(mu_B)':^12}")
    print("-" * 80)
    for r in results[:16]:
        delta_dp = r['d_center_occ'] - r['p_center_occ']
        print(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center_occ']:^13.3f} | {r['p_center_occ']:^13.3f} | {delta_dp:^11.3f} | {r['tm_mag']:^12.3f}")
    if len(results) > 16:
        print(f"{'...':^80} (共 {len(results)} 条耦合数据，完整明细详见 BCA_REPORT_TOTAL.txt)")
    print("-" * 80 + "\n")


if __name__ == "__main__":
    run_bca_workflow(sys.argv[1:])