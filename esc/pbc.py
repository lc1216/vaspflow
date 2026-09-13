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


def parse_poscar_full(poscar_path="POSCAR"):
    """
    鲁棒解析 POSCAR：
    自动兼容 Selective dynamics、Direct/Cartesian 大小写、无元素符号的旧版格式以及缩放因子
    """
    poscar_p = Path(poscar_path)
    if not poscar_p.exists():
        return None, None, None, None

    with open(poscar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [line.strip() for line in f if line.strip()]

    scale = float(lines[1].split()[0])
    lattice = np.array([[float(x) for x in lines[i].split()[:3]] for i in range(2, 5)]) * scale

    # 判断第 6 行是元素名称还是原子数目 (VASP 5+ vs VASP 4)
    line5_parts = lines[5].split()
    if line5_parts[0].isalpha():
        elements = line5_parts
        counts = [int(x) for x in lines[6].split()]
        check_start_idx = 7
    else:
        counts = [int(x) for x in line5_parts]
        elements = [f"X{i+1}" for i in range(len(counts))]
        check_start_idx = 6

    # 动态跳过可能存在的 'Selective dynamics' 行并抓取坐标模式 (Direct 或 Cartesian)
    is_direct = True
    coord_start = check_start_idx
    for idx in range(check_start_idx, len(lines)):
        first_word = lines[idx].split()[0].lower()
        if first_word.startswith('s'):  # Selective dynamics
            continue
        elif first_word.startswith('d'):  # Direct
            is_direct = True
            coord_start = idx + 1
            break
        elif first_word.startswith('c') or first_word.startswith('k'):  # Cartesian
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
            # 仅截取前三列浮点数，自动过滤后面的 'T T T' 等 Selective 标志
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
    if is_direct:
        cart_coords = np.dot(coords, lattice)
    else:
        cart_coords = coords * scale

    for el in elements:
        for item in atom_map[el]:
            item['cart_coord'] = cart_coords[item['global_idx'] - 1]

    return lattice, elements, atom_map, cart_coords


def parse_outcar_last_magnetic_moments(outcar_path="OUTCAR"):
    """解析 OUTCAR 提取自洽收敛最后一组各个原子的总磁矩 (tot)"""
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


def pbc_distance(coord1, coord2, lattice):
    """计算带三维周期性边界条件 (PBC) 的最小镜像距离"""
    diff = coord1 - coord2
    inv_lat = np.linalg.inv(lattice)
    frac_diff = np.dot(diff, inv_lat)
    frac_diff -= np.round(frac_diff)
    cart_diff = np.dot(frac_diff, lattice)
    return np.linalg.norm(cart_diff)


def detect_cn_pairs(atom_map, lattice, max_dist=1.35):
    """
    通过距离拓扑自动寻找相互配对成键的 C-N 基团 (常规 CN 三键约 1.15 Å, 阈值设 1.35 Å)
    """
    if 'C' not in atom_map or 'N' not in atom_map:
        return []

    c_atoms = atom_map['C']
    n_atoms = atom_map['N']

    cn_pairs = []
    used_n = set()

    for c in c_atoms:
        best_n = None
        min_d = 999.0
        for n in n_atoms:
            d = pbc_distance(c['cart_coord'], n['cart_coord'], lattice)
            if d < min_d:
                min_d = d
                best_n = n

        if best_n is not None and min_d <= max_dist:
            used_n.add(best_n['global_idx'])
            cn_pairs.append({
                'tag': f"{c['tag']}-{best_n['tag']}",
                'line_label': f"{c['global_idx']}-{best_n['global_idx']}",
                'c_info': c,
                'n_info': best_n,
                'dist': min_d
            })

    return cn_pairs


def extract_single_atom_p_dos(g_idx, tag, dest_file, cwd="."):
    """调用 VASPKIT 115 提取单个原子的 px, py, pz 轨道投影"""
    orbitals = ['px', 'py', 'pz']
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


def find_p_orbital_cols(col_names, g_idx, orb_name):
    """精准匹配指定全局原子编号对应 px, py, pz 的 UP 和 DW 列号"""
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


def merge_cn_pdos_file(c_file, n_file, out_file, c_idx, n_idx, tag_str, line_label):
    """
    将 C 和 N 的独立 PDOS 合并为基团级别的 C_N_pdos.dat 文件
    """
    e_c, cols_c, data_c = parse_pdos_file(c_file)
    e_n, cols_n, data_n = parse_pdos_file(n_file)

    if e_c is None or e_n is None:
        return None

    # 构建合并后的列头
    # 标准列: Energy, px_up, px_dw, py_up, py_dw, pz_up, pz_dw
    header = f"# Energy    {tag_str}_px_up    {tag_str}_px_dw    {tag_str}_py_up    {tag_str}_py_dw    {tag_str}_pz_up    {tag_str}_pz_dw\n"
    
    merged_matrix = [e_c]
    p_orbitals = ['px', 'py', 'pz']
    
    for orb in p_orbitals:
        c_up, c_dw = find_p_orbital_cols(cols_c, c_idx, orb)
        n_up, n_dw = find_p_orbital_cols(cols_n, n_idx, orb)

        dos_c_up = np.abs(data_c[:, c_up]) if c_up is not None else np.zeros_like(e_c)
        dos_n_up = np.abs(data_n[:, n_up]) if n_up is not None else np.zeros_like(e_c)
        merged_up = dos_c_up + dos_n_up

        dos_c_dw = np.abs(data_c[:, c_dw]) if c_dw is not None else np.zeros_like(e_c)
        dos_n_dw = np.abs(data_n[:, n_dw]) if n_dw is not None else np.zeros_like(e_c)
        merged_dw = dos_c_dw + dos_n_dw

        merged_matrix.append(merged_up)
        merged_matrix.append(merged_dw)

    merged_data = np.column_stack(merged_matrix)

    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(f"# Group: {tag_str} (Atoms: {line_label})\n")
        f.write(header)
        np.savetxt(f, merged_data, fmt="%.6f", delimiter="    ")

    return out_file


def calc_p_band_center(energy, dos, emin, emax, delta_ef):
    """
    计算特定区间的能带重心，以及费米面下方 [E_F - delta_ef, E_F] 的已占电子积分
    """
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])

    integral_dos = integrate_curve(sub_dos, sub_e)

    near_mask = (energy >= max(emin, -delta_ef)) & (energy <= min(emax, 0.0))
    if np.any(near_mask):
        n_near_ef = integrate_curve(np.abs(dos[near_mask]), energy[near_mask])
    else:
        n_near_ef = 0.0

    if integral_dos < 1e-4:
        return 0.0, 0.0, n_near_ef

    center = integrate_curve(sub_e * sub_dos, sub_e) / integral_dos
    return center, integral_dos, n_near_ef


def generate_pbc_reports(results, emin, emax, delta_ef, cwd="."):
    """生成汇总报告 TOTAL 与明细报告 ORBITAL"""
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "PBC_REPORT_TOTAL.txt"
    orb_rpt_path = cwd_path / "PBC_REPORT_ORBITAL.txt"

    near_col_header = f"N_p(EF-{delta_ef:.2f}eV, e)"

    # 1. TOTAL 汇总表
    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 126 + "\n")
        f.write("                   LIGAND / GROUP p-BAND CENTER & ANIONIC REDOX ACTIVITY REPORT - TOTAL DOS\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write(f" Front-Line Energy Window : [{-delta_ef:.4f}, 0.0000] eV directly beneath E_F\n")
        f.write("=" * 126 + "\n")
        f.write(f"{'Target/Group':^14} | {'Line# (x-y)':^13} | {'p-Center(eV)':^14} | {'N_p (int, e)':^14} | {near_col_header:^20} | {'Mag(mu_B)':^11} | {'Redox Lability':^16}\n")
        f.write("-" * 126 + "\n")

        for r in results:
            tag = r['tag']
            line_lbl = r['line_label']
            p_tot = r['total']
            mag_val = r.get('mag', 0.0)

            p_center = p_tot['p_center']
            p_int = p_tot['p_int']
            p_near = p_tot['p_near_ef']

            if p_center >= -2.0 or (p_near / max(delta_ef, 0.1)) >= 0.40:
                lability = "High (Active)"
            elif p_center >= -3.5:
                lability = "Moderate"
            else:
                lability = "Low (Inert)"

            f.write(f"{tag:^14} | {line_lbl:^13} | {p_center:^14.4f} | {p_int:^14.4f} | {p_near:^20.4f} | {mag_val:^11.4f} | {lability:^16}\n")
        f.write("=" * 126 + "\n")
        f.write(" [EXPLANATION OF DESCRIPTORS]\n")
        f.write("  1. Target/Group         : Single ligand or bonded multi-atomic cluster (e.g. C1-N25).\n")
        f.write("  2. Line# (x-y)          : Direct corresponding line numbers in POSCAR structure file.\n")
        f.write("  3. p-Center(eV)         : First moment energy center of valence p-electrons relative to E_F (0.0 eV).\n")
        f.write(f"  4. {near_col_header:<20} : Integrated p-state density directly beneath E_F ([-{delta_ef:.2f}, 0.0] eV).\n")
        f.write("  5. Redox Lability       : Qualitative assessment based on band center proximity to Fermi Level.\n")
        f.write("=" * 126 + "\n")

    # 2. ORBITAL 明细表
    with open(orb_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 142 + "\n")
        f.write("                  LIGAND / GROUP p-ORBITAL RESOLVED BAND CENTERS & SPIN SPLITTING REPORT\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 142 + "\n")
        f.write(f"{'Target/Group':^14} | {'Line#':^11} | {'Spin':^6} | {'px Center':^12} | {'py Center':^12} | {'pz Center':^12} | {'p-Band Center':^15} | {'Delta_ex(p, eV)':^16}\n")
        f.write("-" * 142 + "\n")

        for r in results:
            tag = r['tag']
            line_lbl = r['line_label']
            s_up = r['UP']
            s_dw = r['DW']

            delta_ex_p = s_dw['p_center'] - s_up['p_center']

            for spin in ['UP', 'DW']:
                s_data = r[spin]
                c_px = f"{s_data['px'][0]:.4f}"
                c_py = f"{s_data['py'][0]:.4f}"
                c_pz = f"{s_data['pz'][0]:.4f}"
                c_p = f"{s_data['p_center']:.4f}"

                s_dex = f"{delta_ex_p:10.4f}" if spin == 'DW' else f"{'-':^16}"
                f.write(f"{tag:^14} | {line_lbl:^11} | {spin:^6} | {c_px:^12} | {c_py:^12} | {c_pz:^12} | {c_p:^15} | {s_dex:^16}\n")
            f.write("-" * 142 + "\n")
        f.write("=" * 142 + "\n")

    return total_rpt_path, orb_rpt_path


def run_pbc_workflow(args=None):
    """🚀 VASPFLOW PBC: 配体及分子基团 (如 CN) p-带中心与阴离子活性全自动分析引擎"""
    base_dir = Path(".")

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 配体及基团 p-带中心 (p-Band Center) 与阴离子活性自动化分析")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 当前目录下缺失 POSCAR 或 DOSCAR，无法执行态密度拓扑提取！")
        return

    lattice, elem_order, atom_map, cart_coords = parse_poscar_full(poscar_f)
    print("\n[+] 当前体系检测到的元素及其原子总量:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个原子 (范围: {el}1 ~ {el}{len(atom_map[el])})")

    # 自动识别 CN 成键基团
    cn_pairs = detect_cn_pairs(atom_map, lattice, max_dist=1.35)
    if cn_pairs:
        print(f"    🔗 拓扑网络检测: 成功识别到 {len(cn_pairs)} 对成键的 【CN】 分子基团 (d_C-N <= 1.35 Å)")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)

    # 交互输入支持单个元素与基团
    print("\n[可选输入示例]: 'C, N' (单原子) | 'CN' (基团整体) | 'C, N, CN' (全面对比)")
    raw_target_in = input("[?] 请输入待计算的目标 (回车默认 'CN' 若存在, 否则 'C, N'): ").strip()
    
    if not raw_target_in:
        raw_target_in = 'CN' if cn_pairs else ', '.join([e for e in ['C', 'N', 'O', 'S'] if e in elem_order])

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_target_in) if x.strip()]

    calc_singles = []
    calc_groups = []

    for t in tokens:
        if t.upper() in ['CN', 'C-N', 'NC']:
            if not cn_pairs:
                print("[-] 警告: 当前体系内未检测到配对成键的 C-N 基团，已跳过该项。")
            else:
                calc_groups.append(('CN', cn_pairs))
        else:
            matched_el = next((k for k in elem_order if k.lower() == t.lower()), None)
            if matched_el:
                calc_singles.append((matched_el, atom_map[matched_el]))
            else:
                print(f"[-] 警告: 元素 '{t}' 不在当前 POSCAR 中，已跳过。")

    if not calc_singles and not calc_groups:
        print("[-] 未匹配到任何计算目标，流程退出。")
        return

    # 阶段一：提取单原子基础 PDOS
    print("\n" + "=" * 90)
    print(" 🚀 [阶段一] 正在批量生成与归档各单原子独立 p-DOS 文件...")
    print("=" * 90)

    # 汇总所有需要抽取的单原子集合（包括 CN 基团内涉及到的原子）
    needed_single_atoms = {}
    for el, atoms in calc_singles:
        for a in atoms:
            needed_single_atoms[a['global_idx']] = (a['tag'], el, a)

    for g_type, pairs in calc_groups:
        if g_type == 'CN':
            for p in pairs:
                needed_single_atoms[p['c_info']['global_idx']] = (p['c_info']['tag'], 'C', p['c_info'])
                needed_single_atoms[p['n_info']['global_idx']] = (p['n_info']['tag'], 'N', p['n_info'])

    single_file_lookup = {}
    for g_idx, (tag, el, a_info) in needed_single_atoms.items():
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        dest_file = el_folder / f"{tag}_pdos.dat"
        single_file_lookup[g_idx] = dest_file

        if dest_file.exists() and dest_file.stat().st_size > 0:
            continue

        success = extract_single_atom_p_dos(g_idx, tag, dest_file, cwd=base_dir)
        if success:
            print(f"  [√] 成功归档单原子: {el_folder.name}/{dest_file.name}")
        else:
            print(f"  [-] 警告: 原子 {tag} 提取失败！")

    # 阶段二：生成 CN 基团合并文件到 C_N_pdos
    tasks_to_compute = []

    # 注册单原子任务
    for el, atoms in calc_singles:
        for a in atoms:
            tasks_to_compute.append({
                'type': 'single',
                'tag': a['tag'],
                'line_label': str(a['global_idx']),
                'file': single_file_lookup[a['global_idx']],
                'global_idx': a['global_idx'],
                'mag': mag_moments.get(a['global_idx'], 0.0)
            })

    # 注册并执行基团合并任务
    for g_type, pairs in calc_groups:
        if g_type == 'CN':
            cn_folder = base_dir / "C_N_pdos"
            cn_folder.mkdir(parents=True, exist_ok=True)
            print(f"\n📁 正在构建成键基团 【C-N】 的独立资产仓库: ./{cn_folder.name}/")

            for p in pairs:
                c_idx = p['c_info']['global_idx']
                n_idx = p['n_info']['global_idx']
                c_tag = p['c_info']['tag']
                n_tag = p['n_info']['tag']
                
                group_tag = f"{c_tag}-{n_tag}"
                group_file_name = f"{c_tag}_{n_tag}_pdos.dat"
                group_dest_file = cn_folder / group_file_name

                # 合并写入
                merge_cn_pdos_file(
                    single_file_lookup[c_idx],
                    single_file_lookup[n_idx],
                    group_dest_file,
                    c_idx,
                    n_idx,
                    group_tag,
                    p['line_label']
                )

                # 基团总磁矩 = C 磁矩 + N 磁矩
                group_mag = mag_moments.get(c_idx, 0.0) + mag_moments.get(n_idx, 0.0)

                tasks_to_compute.append({
                    'type': 'group',
                    'tag': group_tag,
                    'line_label': p['line_label'],
                    'file': group_dest_file,
                    'global_idx': f"{c_idx}-{n_idx}",
                    'mag': group_mag
                })
                print(f"  [√] 成功熔炼配对基团: {cn_folder.name}/{group_file_name} (键长: {p['dist']:.3f} Å)")

    print("\n" + "-" * 90)
    print(f"[√] 🎉 阶段一 & 资产构建完成: 共计准备好 {len(tasks_to_compute)} 个分析目标！")
    print("-" * 90)

    # 阶段三：配置积分区间并统一计算
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 正在配置积分区间并计算能带重心与前线活性态密度...")
    print("=" * 90)

    actual_min = -12.0
    for task in tasks_to_compute:
        if task['file'].exists():
            test_energy, _, _ = parse_pdos_file(task['file'])
            if test_energy is not None and len(test_energy) > 0:
                actual_min = float(np.min(test_energy))
                break

    rec_emin = max(-10.0, actual_min)
    rec_emax = 0.0

    print(f"\n[1. p 带总能带重心积分区间设置 (相对于 Fermi Level = 0 eV)]")
    print(f"  💡 推荐窗口: [{rec_emin:.2f}, {rec_emax:.2f}] eV (价带占有态有效区间)")
    emin_in = input(f"  [?] 能量下限 E_min (eV, 回车默认 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] 能量上限 E_max (eV, 回车默认 {rec_emax:.2f}): ").strip()

    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    print(f"\n[2. 费米面下方前线活性价电子区间设置]")
    print(f"  💡 定义考察区间为 [E_F - ΔE, E_F] (即费米能级下方多少 eV 内的积分)")
    delta_ef_in = input("  [?] 请输入考察能量窗口宽度 ΔE (eV, 回车默认 1.0 eV): ").strip()
    delta_ef = float(delta_ef_in) if delta_ef_in else 1.0

    p_orbitals = ['px', 'py', 'pz']
    results = []

    for task in tasks_to_compute:
        dat_file = task['file']
        if not dat_file.exists():
            continue

        energy, col_names, data = parse_pdos_file(dat_file)
        if energy is None:
            continue

        res_entry = {
            'tag': task['tag'],
            'line_label': task['line_label'],
            'mag': task['mag'],
            'total': {},
            'UP': {},
            'DW': {}
        }

        dos_dict = {'UP': {}, 'DW': {}, 'TOTAL': {}}

        # 解析单原子或基团列
        if task['type'] == 'single':
            g_num = task['global_idx']
            for orb in p_orbitals:
                up_c, dw_c = find_p_orbital_cols(col_names, g_num, orb)
                dos_up = np.abs(data[:, up_c]) if up_c is not None else np.zeros_like(energy)
                dos_dw = np.abs(data[:, dw_c]) if dw_c is not None else np.zeros_like(energy)
                dos_dict['UP'][orb] = dos_up
                dos_dict['DW'][orb] = dos_dw
                dos_dict['TOTAL'][orb] = dos_up + dos_dw
        else:
            # 基团合并格式为固定的 6 列
            col_map = {'px': (1, 2), 'py': (3, 4), 'pz': (5, 6)}
            for orb in p_orbitals:
                up_c, dw_c = col_map[orb]
                dos_up = np.abs(data[:, up_c])
                dos_dw = np.abs(data[:, dw_c])
                dos_dict['UP'][orb] = dos_up
                dos_dict['DW'][orb] = dos_dw
                dos_dict['TOTAL'][orb] = dos_up + dos_dw

        for orb in p_orbitals:
            c_tot, int_tot, n_tot = calc_p_band_center(energy, dos_dict['TOTAL'][orb], emin, emax, delta_ef)
            c_up, int_up, n_up = calc_p_band_center(energy, dos_dict['UP'][orb], emin, emax, delta_ef)
            c_dw, int_dw, n_dw = calc_p_band_center(energy, dos_dict['DW'][orb], emin, emax, delta_ef)

            res_entry['total'][orb] = (c_tot, int_tot, n_tot)
            res_entry['UP'][orb] = (c_up, int_up, n_up)
            res_entry['DW'][orb] = (c_dw, int_dw, n_dw)

        # 汇总全 p 轨道 (px + py + pz)
        for spin_key in ['total', 'UP', 'DW']:
            target_dos = dos_dict['TOTAL'] if spin_key == 'total' else dos_dict[spin_key]
            all_p_dos = target_dos['px'] + target_dos['py'] + target_dos['pz']

            p_center, p_int, p_near_ef = calc_p_band_center(energy, all_p_dos, emin, emax, delta_ef)
            res_entry[spin_key]['p_center'] = p_center
            res_entry[spin_key]['p_int'] = p_int
            res_entry[spin_key]['p_near_ef'] = p_near_ef

        results.append(res_entry)

    rpt_total, rpt_orb = generate_pbc_reports(results, emin, emax, delta_ef, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 批量分析大功告成！两份结构化报告已导出至当前同级目录:")
    print(f"    • 配体/基团总 p 带中心报告 : {rpt_total.resolve()}")
    print(f"    • 轨道分解与自旋裂分报告   : {rpt_orb.resolve()}")
    print("=" * 90)

    # 终端预览
    near_col_header = f"N_p(EF-{delta_ef:.2f}eV, e)"
    print("\n📋 【计算结果预览 (Total DOS 紧凑展示)】:")
    print(f"{'Target/Group':^14} | {'Line# (x-y)':^13} | {'p-Center(eV)':^14} | {'N_p (int, e)':^14} | {near_col_header:^20} | {'Mag(mu_B)':^11}")
    print("-" * 100)
    for r in results[:12]:
        p_tot = r['total']
        print(f"{r['tag']:^14} | {r['line_label']:^13} | {p_tot['p_center']:^14.4f} | {p_tot['p_int']:^14.4f} | {p_tot['p_near_ef']:^20.4f} | {r.get('mag', 0.0):^11.4f}")
    if len(results) > 12:
        print(f"{'...':^100} (共 {len(results)} 个位点/基团，完整明细见 PBC_REPORT_TOTAL.txt)")
    print("-" * 100 + "\n")


if __name__ == "__main__":
    run_pbc_workflow(sys.argv[1:])