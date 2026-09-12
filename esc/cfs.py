# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path


def integrate_curve(y, x):
    """兼容 NumPy 2.0+ (trapezoid) 与低版本 (trapz) 的梯形积分算法"""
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

    element_order = elements
    atom_map = {el: [] for el in elements}

    current_idx = 1
    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag = f"{el}{local_i}"
            atom_map[el].append((current_idx, tag))
            current_idx += 1

    return element_order, atom_map


def parse_outcar_last_magnetic_moments(outcar_path="OUTCAR"):
    """
    解析 OUTCAR，提取自洽收敛最后一组的各个原子总磁矩 (tot)
    返回: {原子序号(int): 磁矩值(float)}
    """
    outcar_p = Path(outcar_path)
    if not outcar_p.exists():
        return {}

    mag_dict = {}
    with open(outcar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    block_indices = []
    for i, line in enumerate(lines):
        if "magnetization (x)" in line:
            block_indices.append(i)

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
                ion_idx = int(parts[0])
                tot_mag = float(parts[-1])
                mag_dict[ion_idx] = tot_mag
            except ValueError:
                continue

    return mag_dict


def extract_single_atom_pdos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"

    res = subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)

    src_file = Path(cwd) / "PDOS_USER.dat"
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] 错误: VASPKIT 提取原子 {tag} (#{g_idx}) 失败，未检测到 PDOS_USER.dat！")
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
        print(f"[-] 错误: 文件 {dat_path.name} 中未解析到表头信息！")
        return None, None, None

    col_names = re.split(r'\s+', header.lstrip('#').strip())
    raw_data = np.loadtxt(dat_path, comments='#')
    energy = raw_data[:, 0]
    return energy, col_names, raw_data


def calc_band_center(energy, dos, emin, emax):
    """
    计算能带重心与费米能级以下已占电子积分
    返回: (重心能量 center, 积分总面积 integral_dos, 费米能级以下已占电子数 n_occ)
    """
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])

    integral_dos = integrate_curve(sub_dos, sub_e)

    occ_mask = (sub_e <= 0.0)
    if np.any(occ_mask):
        n_occ = integrate_curve(sub_dos[occ_mask], sub_e[occ_mask])
    else:
        n_occ = 0.0

    if integral_dos < 1e-4:
        return 0.0, 0.0, 0.0

    center = integrate_curve(sub_e * sub_dos, sub_e) / integral_dos
    return center, integral_dos, n_occ


def find_orbital_cols(col_names, g_idx, orb_name):
    """精准匹配当前原子序号和轨道名称的自旋列号 (UP/DW)"""
    up_idx = None
    dw_idx = None

    for idx, col in enumerate(col_names[1:], 1):
        clean_col = col.lower().replace('-', '')

        if f"_{g_idx}_" not in clean_col:
            continue

        matched = False
        if orb_name == 'dx2-y2':
            matched = any(k in clean_col for k in ['dx2y', 'dx2', 'x2y', 'x2'])
        else:
            clean_target = orb_name.lower().replace('-', '')
            matched = clean_target in clean_col

        if matched:
            if clean_col.startswith("up"):
                up_idx = idx
            elif clean_col.startswith("dw"):
                dw_idx = idx
            elif not up_idx and not dw_idx:
                up_idx = idx

    return up_idx, dw_idx


def deduce_cfse_analytical(tag, delta_10dq, p_val, mag, state_str, total_d_occ):
    """
    推导标准 CFSE 以及单位 d 电子平均稳定化能 CFSE/d:
    CFSE = (-0.4 * n_t2g + 0.6 * n_eg) * 10Dq + delta_npair * P
    CFSE_per_d = CFSE / n_d
    """
    elem_match = re.match(r'([A-Za-z]+)', tag)
    elem = elem_match.group(1).capitalize() if elem_match else ""

    valence_dict = {
        'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7,
        'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12
    }

    if elem in valence_dict:
        total_valence = valence_dict[elem]
        if total_d_occ >= 6.5 or (elem == 'Co' and abs(mag) > 2.2):
            ox_state = 2
        else:
            ox_state = 2 if total_d_occ > (total_valence - 2.5) else 3
        n_d = max(1, min(9, total_valence - ox_state))
    else:
        n_d = int(np.clip(np.round(total_d_occ), 1, 9))

    base_pairs = max(0, n_d - 5)

    if state_str == "Low-Spin":
        n_t2g = min(6, n_d)
        n_eg = max(0, n_d - 6)
        actual_pairs = max(0, n_t2g - 3) + max(0, n_eg - 2)
    else:  # High-Spin
        if n_d <= 3:
            n_t2g, n_eg = n_d, 0
        elif n_d <= 5:
            n_t2g, n_eg = 3, n_d - 3
        elif n_d <= 7:
            n_t2g, n_eg = 3 + (n_d - 5), 2
        else:
            n_t2g, n_eg = 6, n_d - 6
        actual_pairs = max(0, n_t2g - 3) + max(0, n_eg - 2)

    delta_npair = max(0, actual_pairs - base_pairs)

    cfse = (-0.4 * n_t2g + 0.6 * n_eg) * delta_10dq + delta_npair * p_val
    cfse_per_d = cfse / float(n_d) if n_d > 0 else 0.0

    return cfse, cfse_per_d, n_d, n_t2g, n_eg, delta_npair


def generate_reports(results, emin, emax, cwd="."):
    """
    生成两个规范报告:
    1. CFS_REPORT_TOTAL.txt: 最右侧包含 Mag(mu_B)、CFSE(eV) 与 CFSE/d(eV)
    2. CFS_REPORT_SPIN.txt: 详细自旋分解版
    """
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "CFS_REPORT_TOTAL.txt"
    spin_rpt_path = cwd_path / "CFS_REPORT_SPIN.txt"

    # 1. 导出 CFS_REPORT_TOTAL.txt
    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 148 + "\n")
        f.write("                                       CRYSTAL FIELD SPLITTING (CFS / 10Dq) REPORT - TOTAL DOS\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 148 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'eg Center':^12} | {'t2g Center':^12} | {'10Dq(Oh, eV)':^14} | {'P(avg, eV)':^11} | {'Condition':^11} | {'Spin State':^12} | {'Mag(mu_B)':^11} | {'CFSE(eV)':^10} | {'CFSE/d(eV)':^11}\n")
        f.write("-" * 148 + "\n")

        for r in results:
            tag = r['tag']
            g_idx = r['global_idx']
            tot = r['total']
            s_up = r['UP']
            s_dw = r['DW']
            mag_val = r.get('mag', 0.0)

            p_t2g = s_dw['t2g_center'] - s_up['t2g_center']
            p_eg = s_dw['eg_center'] - s_up['eg_center']
            p_avg = (p_t2g * 3.0 + p_eg * 2.0) / 5.0

            delta_eval = s_dw['10Dq_Oh']
            cond_str = "10Dq < P" if delta_eval < p_t2g else "10Dq > P"
            state_str = "High-Spin" if delta_eval < p_t2g else "Low-Spin"

            total_d_occ = tot['n_occ_t2g'] + tot['n_occ_eg']
            cfse_val, cfse_per_d, _, _, _, _ = deduce_cfse_analytical(
                tag, delta_eval, p_avg, mag_val, state_str, total_d_occ
            )

            r['cfse'] = cfse_val
            r['cfse_per_d'] = cfse_per_d
            r['cond_str'] = cond_str
            r['state_str'] = state_str
            r['p_avg'] = p_avg

            c_eg = f"{tot['eg_center']:.4f}"
            c_t2g = f"{tot['t2g_center']:.4f}"
            c_10dq = f"{tot['10Dq_Oh']:.4f}"
            s_pavg = f"{p_avg:.4f}"
            s_mag = f"{mag_val:8.4f}"
            s_cfse = f"{cfse_val:8.4f}"
            s_cfse_d = f"{cfse_per_d:8.4f}"

            f.write(f"{tag:^8} | {g_idx:^6d} | {c_eg:^12} | {c_t2g:^12} | {c_10dq:^14} | {s_pavg:^11} | {cond_str:^11} | {state_str:^12} | {s_mag:^11} | {s_cfse:^10} | {s_cfse_d:^11}\n")
        f.write("=" * 148 + "\n")
        f.write(" [NOTE ON REVISED CFSE FORMULA]\n")
        f.write("  1. CFSE(Oh) = (-0.4 * n_t2g + 0.6 * n_eg) * 10Dq + delta_npair * P\n")
        f.write("  2. CFSE/d   = CFSE(Oh) / n_d (Average crystal field stabilization energy per d-electron)\n")
        f.write("=" * 148 + "\n")

    # 2. 导出 CFS_REPORT_SPIN.txt
    with open(spin_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 160 + "\n")
        f.write("                      CRYSTAL FIELD SPLITTING (CFS / 10Dq) & SPIN-PAIRING ENERGY (P) REPORT\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 160 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^6} | {'dz2':^9} | {'dx2-y2':^9} | {'dxy':^9} | {'dxz':^9} | {'dyz':^9} | {'eg Center':^10} | {'t2g Center':^10} | {'10Dq(Oh, eV)':^12} | {'P(t2g, eV)':^11} | {'P(eg, eV)':^11} | {'Condition':^11} | {'Spin State':^12}\n")
        f.write("-" * 160 + "\n")

        for r in results:
            tag = r['tag']
            g_idx = r['global_idx']
            s_up = r['UP']
            s_dw = r['DW']

            p_t2g = s_dw['t2g_center'] - s_up['t2g_center']
            p_eg = s_dw['eg_center'] - s_up['eg_center']
            cond_str = r['cond_str']
            verdict = r['state_str']

            for spin in ['UP', 'DW']:
                s_data = r[spin]
                c_dz2 = f"{s_data['dz2'][0]:.4f}"
                c_dx2 = f"{s_data['dx2-y2'][0]:.4f}"
                c_dxy = f"{s_data['dxy'][0]:.4f}"
                c_dxz = f"{s_data['dxz'][0]:.4f}"
                c_dyz = f"{s_data['dyz'][0]:.4f}"
                c_eg = f"{s_data['eg_center']:.4f}"
                c_t2g = f"{s_data['t2g_center']:.4f}"
                c_10dq = f"{s_data['10Dq_Oh']:.4f}"

                if spin == 'DW':
                    s_pt2g = f"{p_t2g:8.4f}"
                    s_peg = f"{p_eg:8.4f}"
                    s_cond = f"{cond_str:^11}"
                    s_state = f"{verdict:^12}"
                else:
                    s_pt2g = f"{'-':^11}"
                    s_peg = f"{'-':^11}"
                    s_cond = f"{'-':^11}"
                    s_state = f"{'-':^12}"

                f.write(f"{tag:^8} | {g_idx:^6d} | {spin:^6} | {c_dz2:^9} | {c_dx2:^9} | {c_dxy:^9} | {c_dxz:^9} | {c_dyz:^9} | {c_eg:^10} | {c_t2g:^10} | {c_10dq:^12} | {s_pt2g:^11} | {s_peg:^11} | {s_cond:^11} | {s_state:^12}\n")
            f.write("-" * 160 + "\n")
        f.write("=" * 160 + "\n")

    return total_rpt_path, spin_rpt_path


def run_cfs_workflow(args=None):
    """🚀 VASPFLOW CFS: 过渡金属晶体场分裂能、自旋成对能、局域磁矩与平均稳定化能自动化解析工作流"""
    base_dir = Path(".")

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 晶体场分裂能 (CFS / 10Dq) 与稳定化能 (CFSE) 自动化分析")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists():
        print("[-] 错误: 当前目录下未检测到 POSCAR，无法进行原子拓扑映射！")
        return
    if not doscar_f.exists():
        print("[-] 错误: 当前目录下未检测到 DOSCAR，无法提取态密度！")
        return

    elem_order, atom_map = parse_poscar_elements(poscar_f)
    print("\n[+] 当前体系内检测到的元素及其原子总量:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个原子 (范围: {el}1 ~ {el}{len(atom_map[el])})")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)
    if mag_moments:
        print(f"[+] 成功从 OUTCAR 中捕获到 {len(mag_moments)} 个原子的最终收敛局域磁矩！")
    else:
        print("[-] 提示: 未在 OUTCAR 中检测到磁矩信息，磁矩列将默认为 0.0000。")

    raw_target_in = input("\n[?] 请输入待计算的目标过渡金属元素 (多个用逗号或空格隔开, 如 'Fe' 或 'Fe, Co'): ").strip()
    if not raw_target_in:
        print("[-] 未输入任何元素，流程退出。")
        return

    target_elements = [x.strip() for x in re.split(r'[,;\s]+', raw_target_in) if x.strip()]

    element_groups = []
    for el in target_elements:
        matched_el = next((k for k in elem_order if k.lower() == el.lower()), None)
        if matched_el:
            element_groups.append((matched_el, atom_map[matched_el]))
        else:
            print(f"[-] 警告: 元素 '{el}' 不在当前 POSCAR 结构中，已跳过。")

    if not element_groups:
        print("[-] 未匹配到任何合规的目标原子，流程退出。")
        return

    total_atom_count = sum(len(atoms) for _, atoms in element_groups)
    print(f"\n[√] 成功锁定待计算目标元素，共计包含 {total_atom_count} 个原子。")

    # 阶段一：生成与归档
    print("\n" + "=" * 90)
    print(" 🚀 [阶段一] 开始批量生成并归档各原子独立 PDOS 文件...")
    print("=" * 90)

    atom_file_tasks = []
    for el, atoms in element_groups:
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        print(f"\n📁 正在构建元素 【{el}】 的 PDOS 资产仓库: ./{el_folder.name}/")

        for g_idx, tag in atoms:
            dest_file = el_folder / f"{tag}_pdos.dat"
            atom_file_tasks.append((g_idx, tag, dest_file))

            if dest_file.exists() and dest_file.stat().st_size > 0:
                print(f"  [o] 检测到已存在: {dest_file.name}，跳过调用。")
                continue

            success = extract_single_atom_pdos(g_idx, tag, dest_file, cwd=base_dir)
            if success:
                print(f"  [√] 已成功生成并归档: {el_folder.name}/{dest_file.name}")
            else:
                print(f"  [-] 警告: {tag} 生成失败，请排查！")

    print("\n" + "-" * 90)
    print(f"[√] 🎉 阶段一完成: 所有 {len(atom_file_tasks)} 个原子的独立 PDOS 文件均已归档完毕！")
    print("-" * 90)

    # 阶段二：计算重心与成对能
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 正在计算各轨道重心、晶体场分裂能、成对能及平均稳定化能...")
    print("=" * 90)

    actual_min = -10.0
    actual_max = 6.0
    for _, _, dat_file in atom_file_tasks:
        if dat_file.exists():
            test_energy, _, _ = parse_pdos_file(dat_file)
            if test_energy is not None and len(test_energy) > 0:
                actual_min = float(np.min(test_energy))
                actual_max = float(np.max(test_energy))
                break

    rec_emin = max(-10.0, actual_min)
    rec_emax = min(6.0, actual_max)

    print(f"\n[积分能量区间设置 (相对于 Fermi Level = 0 eV)]")
    print(f"  💡 推荐窗口: [{rec_emin:.2f}, {rec_emax:.2f}] eV (已排除深层半芯态噪声)")
    emin_in = input(f"  [?] 能量下限 E_min (eV, 回车默认 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] 能量上限 E_max (eV, 回车默认 {rec_emax:.2f}): ").strip()

    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    print(f"  [+] 能量积分窗口已锁定: [{emin:.2f}, {emax:.2f}] eV")

    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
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

        for orb in orbitals:
            up_col, dw_col = find_orbital_cols(col_names, g_idx, orb)

            dos_up = np.abs(data[:, up_col]) if up_col is not None else np.zeros_like(energy)
            dos_dw = np.abs(data[:, dw_col]) if dw_col is not None else np.zeros_like(energy)
            dos_tot = dos_up + dos_dw

            dos_dict['UP'][orb] = dos_up
            dos_dict['DW'][orb] = dos_dw
            dos_dict['TOTAL'][orb] = dos_tot

            c_tot, int_tot, n_tot = calc_band_center(energy, dos_tot, emin, emax)
            c_up, int_up, n_up = calc_band_center(energy, dos_up, emin, emax)
            c_dw, int_dw, n_dw = calc_band_center(energy, dos_dw, emin, emax)

            atom_res['total'][orb] = (c_tot, int_tot, n_tot)
            atom_res['UP'][orb] = (c_up, int_up, n_up)
            atom_res['DW'][orb] = (c_dw, int_dw, n_dw)

        for spin_key in ['total', 'UP', 'DW']:
            target_dos = dos_dict['TOTAL'] if spin_key == 'total' else dos_dict[spin_key]

            eg_dos = target_dos['dz2'] + target_dos['dx2-y2']
            t2g_dos = target_dos['dxy'] + target_dos['dxz'] + target_dos['dyz']

            eg_center, eg_int, n_occ_eg = calc_band_center(energy, eg_dos, emin, emax)
            t2g_center, t2g_int, n_occ_t2g = calc_band_center(energy, t2g_dos, emin, emax)

            delta_10dq = eg_center - t2g_center

            atom_res[spin_key]['eg_center'] = eg_center
            atom_res[spin_key]['t2g_center'] = t2g_center
            atom_res[spin_key]['10Dq_Oh'] = delta_10dq
            atom_res[spin_key]['n_occ_eg'] = n_occ_eg
            atom_res[spin_key]['n_occ_t2g'] = n_occ_t2g

        results.append(atom_res)

    rpt_total, rpt_spin = generate_reports(results, emin, emax, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 批量分析大功告成！结构化报告已导出至当前同级目录:")
    print(f"    • 总态密度报告 (Total Spin)                    : {rpt_total.resolve()}")
    print(f"    • 自旋分解 & 成对能判定报告 (Spin & Pairing P) : {rpt_spin.resolve()}")
    print("=" * 90)

    # 终端预览：展示完整的 CFSE 与 CFSE/d 列
    print("\n📋 【计算结果预览 (Total DOS 紧凑展示)】:")
    print(f"{'Atom':^8} | {'Line#':^6} | {'eg Center':^12} | {'t2g Center':^12} | {'10Dq(Oh, eV)':^14} | {'P(avg, eV)':^11} | {'Condition':^11} | {'Spin State':^12} | {'Mag(mu_B)':^11} | {'CFSE(eV)':^10} | {'CFSE/d(eV)':^11}")
    print("-" * 139)
    for r in results[:10]:
        tag = r['tag']
        g_idx = r['global_idx']
        tot = r['total']
        mag_val = r.get('mag', 0.0)
        p_avg = r.get('p_avg', 0.0)
        cond_str = r.get('cond_str', "")
        state_str = r.get('state_str', "")
        cfse_val = r.get('cfse', 0.0)
        cfse_per_d = r.get('cfse_per_d', 0.0)

        print(f"{tag:^8} | {g_idx:^6d} | {tot['eg_center']:^12.4f} | {tot['t2g_center']:^12.4f} | {tot['10Dq_Oh']:^14.4f} | {p_avg:^11.4f} | {cond_str:^11} | {state_str:^12} | {mag_val:^11.4f} | {cfse_val:^10.4f} | {cfse_per_d:^11.4f}")
    if len(results) > 10:
        print(f"{'...':^139} (共 {len(results)} 个位点，完整对比详见 CFS_REPORT_TOTAL.txt)")
    print("-" * 139 + "\n")


if __name__ == "__main__":
    run_cfs_workflow(sys.argv[1:])