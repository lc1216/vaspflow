# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path


def integrate_curve(y, x):
    """梯形数值积分算法"""
    if hasattr(np, 'trapezoid'):
        return np.trapezoid(y, x)
    return np.trapz(y, x)


def parse_poscar_elements(poscar_path="POSCAR"):
    """解析 POSCAR 提取元素顺序及原子拓扑映射表"""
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
    """解析 OUTCAR 提取各个原子的总磁矩"""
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
                ion_idx = int(parts[0])
                tot_mag = float(parts[-1])
                mag_dict[ion_idx] = tot_mag
            except ValueError:
                continue

    return mag_dict


def extract_single_atom_pdos(g_idx, tag, dest_file, cwd="."):
    """调用 VASPKIT 115 提取单个金属原子的 dz2, dx2-y2, dxy, dxz, dyz 轨道投影"""
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"

    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)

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
    """匹配指定原子 d 轨道列号，兼容 dx2-y 截断格式"""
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


def calc_tetragonal_distortion_parameters(e_dx2y2, e_dz2, e_dxy, e_dxz, e_dyz):
    """
    四方畸变场 (D4h 对称性) 晶体场参数解析求解:
    Delta_eg  = e(dx2-y2) - e(dz2)          = 4 * D_s + 5 * D_t
    Delta_t2g = e(dxy) - 0.5 * (e(dxz)+e(dyz)) = 3 * D_s - 5 * D_t
    """
    delta_eg = e_dx2y2 - e_dz2
    delta_t2g = e_dxy - 0.5 * (e_dxz + e_dyz)

    d_s = (delta_eg + delta_t2g) / 7.0
    d_t = (delta_eg - 4.0 * d_s) / 5.0

    if delta_eg > 0.05:
        mode = "Elongation (z-out)"
    elif delta_eg < -0.05:
        mode = "Compression (z-in)"
    else:
        mode = "Ideal Oh"

    return delta_eg, delta_t2g, d_s, d_t, mode


def generate_reports(results, emin, emax, cwd="."):
    """生成两份规范 CFS 报告"""
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "CFS_REPORT_TOTAL.txt"
    spin_rpt_path = cwd_path / "CFS_REPORT_SPIN.txt"

    # 1. 导出 CFS_REPORT_TOTAL.txt
    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 188 + "\n")
        f.write("                                       CRYSTAL FIELD SPLITTING (CFS / 10Dq) & TETRAGONAL DISTORTION REPORT - TOTAL DOS\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 188 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'eg Center':^11} | {'t2g Center':^11} | {'10Dq(Oh, eV)':^13} | {'P(avg, eV)':^11} | {'Delta_eg(eV)':^12} | {'Ds(eV)':^9} | {'Dt(eV)':^9} | {'Distortion Mode':^19} | {'Condition':^11} | {'Spin State':^12} | {'Mag(mu_B)':^10} | {'CFSE(eV)':^10} | {'CFSE/d(eV)':^11}\n")
        f.write("-" * 188 + "\n")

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

            e_dx2y2 = tot['dx2-y2'][0]
            e_dz2 = tot['dz2'][0]
            e_dxy = tot['dxy'][0]
            e_dxz = tot['dxz'][0]
            e_dyz = tot['dyz'][0]
            delta_eg, delta_t2g, d_s, d_t, dist_mode = calc_tetragonal_distortion_parameters(
                e_dx2y2, e_dz2, e_dxy, e_dxz, e_dyz
            )

            r['cfse'] = cfse_val
            r['cfse_per_d'] = cfse_per_d
            r['cond_str'] = cond_str
            r['state_str'] = state_str
            r['p_avg'] = p_avg
            r['delta_eg'] = delta_eg
            r['d_s'] = d_s
            r['d_t'] = d_t
            r['dist_mode'] = dist_mode

            c_eg = f"{tot['eg_center']:.4f}"
            c_t2g = f"{tot['t2g_center']:.4f}"
            c_10dq = f"{tot['10Dq_Oh']:.4f}"
            s_pavg = f"{p_avg:.4f}"
            s_deg = f"{delta_eg:8.4f}"
            s_ds = f"{d_s:7.4f}"
            s_dt = f"{d_t:7.4f}"
            s_mag = f"{mag_val:8.4f}"
            s_cfse = f"{cfse_val:8.4f}"
            s_cfse_d = f"{cfse_per_d:8.4f}"

            f.write(f"{tag:^8} | {g_idx:^6d} | {c_eg:^11} | {c_t2g:^11} | {c_10dq:^13} | {s_pavg:^11} | {s_deg:^12} | {s_ds:^9} | {s_dt:^9} | {dist_mode:^19} | {cond_str:^11} | {state_str:^12} | {s_mag:^10} | {s_cfse:^10} | {s_cfse_d:^11}\n")
        f.write("=" * 188 + "\n")
        f.write(" [EXPLANATION OF PHYSICAL DESCRIPTORS]\n")
        f.write("  1. eg Center & t2g Center: First-moment energy centers of the octahedral d-manifolds relative to E_F (0.0 eV).\n")
        f.write("  2. 10Dq(Oh, eV)          : Octahedral crystal field splitting energy = eg_center - t2g_center.\n")
        f.write("  3. P(avg, eV)            : Average spin-pairing energy derived from exchange splitting across t2g and eg manifolds.\n")
        f.write("  4. Tetragonal Distortion : Delta_eg = e(dx2-y2) - e(dz2) = 4*Ds + 5*Dt; Dt = (Delta_eg - 4*Ds)/5.\n")
        f.write("                             Elongation (z-out): Delta_eg > 0.05 eV; Compression (z-in): Delta_eg < -0.05 eV.\n")
        f.write("  5. CFSE & CFSE/d         : Standard crystal field stabilization energy and average value normalized per d-electron.\n")
        f.write("=" * 188 + "\n")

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
    """🚀 VASPFLOW CFS: 过渡金属晶体场分裂能、轨道能带重心、四方畸变参数与稳定化能自动化解析引擎"""
    base_dir = Path(".")

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 晶体场分裂 (CFS / 10Dq)、四方畸变 (Ds, Dt) 与稳定化能 (CFSE) 自动化分析")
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

    # 阶段二：配置积分区间并输出体系选型指南
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 正在配置晶体场分裂能 (10Dq / CFS) 与四方畸变积分能量区间")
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

    print(" 💡 【晶体场分裂能 (CFS / 10Dq) 积分原则与体系选型】:")
    print("    1. 导带延伸必要性: eg 轨道属于强 σ 反键态，主峰位于导带 (E > 0 eV)。E_max 必须延伸覆盖导带 (+5 ~ +6 eV)，")
    print("       若将 E_max 截断在 0 eV，导带反键峰丢失将导致 eg 虚假下沉并出现 10Dq < 0 的严重轨道倒置反常！")
    print("    2. 下限 E_min 选型建议:")
    print("       • 常规弱共价八面体 (氧化物/氟化物): 采用默认 [-10.00, +6.00] eV 即可完整覆盖")
    print("       • 强共价/低自旋配合物 (如 PBA 氰基桥 Fe-C): 推荐将 E_min 提高至 [-2.50 ~ -2.00] eV，")
    print("         排除深层 (-6 ~ -3 eV) 配体强成键带对金属重心的牵引，使计算完全聚焦于局域本征晶体场裂分")
    print(f"    3. 能谱有效探测范围: [{actual_min:.2f}, {actual_max:.2f}] eV")
    print("    --------------------------------------------------------------------------------------")

    emin_in = input(f"  [?] CFS 能量下限 E_min (eV, 常规弱共价默认 {rec_emin:.2f}, PBA强共价建议 -2.50): ").strip()
    emax_in = input(f"  [?] CFS 能量上限 E_max (eV, 必须覆盖导带反键区, 回车默认 {rec_emax:.2f}): ").strip()

    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    print(f"\n  [+] 晶体场分析能量窗口已锁定 : [{emin:.2f}, {emax:.2f}] eV")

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
    print(f"    • 总态密度与四方畸变综合报告 (Total Spin)      : {rpt_total.resolve()}")
    print(f"    • 自旋分解 & 成对能判定报告 (Spin & Pairing P) : {rpt_spin.resolve()}")
    print("=" * 90)

    # 终端预览
    print("\n📋 【计算结果预览 (Total DOS 紧凑展示)】:")
    print(f"{'Atom':^8} | {'Line#':^6} | {'eg Center':^11} | {'t2g Center':^11} | {'10Dq(eV)':^10} | {'P(avg)':^9} | {'Delta_eg':^10} | {'Ds(eV)':^8} | {'Dt(eV)':^8} | {'Distortion Mode':^19} | {'CFSE(eV)':^10}")
    print("-" * 148)
    for r in results[:10]:
        tot = r['total']
        print(f"{r['tag']:^8} | {r['global_idx']:^6d} | {tot['eg_center']:^11.4f} | {tot['t2g_center']:^11.4f} | {tot['10Dq_Oh']:^10.4f} | {r['p_avg']:^9.4f} | {r['delta_eg']:^10.4f} | {r['d_s']:^8.4f} | {r['d_t']:^8.4f} | {r['dist_mode']:^19} | {r['cfse']:^10.4f}")
    if len(results) > 10:
        print(f"{'...':^148} (共 {len(results)} 个位点，完整对比详见 CFS_REPORT_TOTAL.txt)")
    print("-" * 148 + "\n")


if __name__ == "__main__":
    run_cfs_workflow(sys.argv[1:])