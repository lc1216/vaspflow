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


def parse_poscar_full(poscar_path="POSCAR"):
    """
    解析 POSCAR 结构：
    自动兼容 Selective dynamics、Direct/Cartesian、元素行/原子数行以及晶格缩放
    """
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
    """解析 OUTCAR 提取自洽收敛最后一组各个原子的总磁矩"""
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
    return float(np.linalg.norm(cart_diff))


def detect_polyanion_groups(atom_map, lattice):
    """
    通用聚阴离子与共价配对基团拓扑识别引擎：
    支持 CN (氰基)、PO (磷酸根/焦磷酸根)、SO (硫酸根)、BO (硼酸根)、SiO (硅酸根)
    """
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
                    best_l = None
                    min_d = 999.0
                    for l in l_atoms:
                        d = pbc_distance(c['cart_coord'], l['cart_coord'], lattice)
                        if d < min_d:
                            min_d = d
                            best_l = l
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
                    bonded_ligs = []
                    for l in l_atoms:
                        d = pbc_distance(c['cart_coord'], l['cart_coord'], lattice)
                        if d <= cutoff:
                            bonded_ligs.append((l, d))
                    if bonded_ligs:
                        bonded_ligs.sort(key=lambda x: x[1])
                        lig_objs = [x[0] for x in bonded_ligs]
                        groups_found.append({
                            'tag': f"{c['tag']}-{group_name}_{len(bonded_ligs)}",
                            'line_label': f"{c['global_idx']}-(" + ",".join(str(x['global_idx']) for x in lig_objs) + ")",
                            'center': c,
                            'constituents': [c] + lig_objs,
                            'avg_dist': float(np.mean([x[1] for x in bonded_ligs])),
                            'group_type': group_name
                        })

            if groups_found:
                detected_groups[group_name] = groups_found

    return detected_groups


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


def merge_group_pdos_file(constituent_entries, out_file, tag_str, line_label):
    """
    通用基团/聚阴离子融合：
    累加组内所有原子的独立 p-DOS，生成基团级规范数据文件
    """
    if not constituent_entries:
        return None

    first_idx, first_file = constituent_entries[0]
    e_base, _, _ = parse_pdos_file(first_file)
    if e_base is None:
        return None

    p_orbitals = ['px', 'py', 'pz']
    summed_dos = {
        'px': {'up': np.zeros_like(e_base), 'dw': np.zeros_like(e_base)},
        'py': {'up': np.zeros_like(e_base), 'dw': np.zeros_like(e_base)},
        'pz': {'up': np.zeros_like(e_base), 'dw': np.zeros_like(e_base)}
    }

    for g_idx, fpath in constituent_entries:
        e, cols, data = parse_pdos_file(fpath)
        if e is None:
            continue
        for orb in p_orbitals:
            u_c, d_c = find_p_orbital_cols(cols, g_idx, orb)
            if u_c is not None:
                summed_dos[orb]['up'] += np.abs(data[:, u_c])
            if d_c is not None:
                summed_dos[orb]['dw'] += np.abs(data[:, d_c])

    header = f"# Energy    {tag_str}_px_up    {tag_str}_px_dw    {tag_str}_py_up    {tag_str}_py_dw    {tag_str}_pz_up    {tag_str}_pz_dw\n"
    merged_cols = [e_base]
    for orb in p_orbitals:
        merged_cols.append(summed_dos[orb]['up'])
        merged_cols.append(summed_dos[orb]['dw'])

    merged_data = np.column_stack(merged_cols)

    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(f"# Group: {tag_str} (Atoms: {line_label})\n")
        f.write(header)
        np.savetxt(f, merged_data, fmt="%.6f", delimiter="    ")

    return out_file


def calc_p_band_center(energy, dos, emin, emax, delta_ef):
    """计算特定区间的能带重心与费米面下方已占积分"""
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
        f.write("=" * 132 + "\n")
        f.write("                   LIGAND / POLYANION p-BAND CENTER & ANIONIC REDOX ACTIVITY REPORT - TOTAL DOS\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write(f" Front-Line Energy Window : [{-delta_ef:.4f}, 0.0000] eV directly beneath E_F\n")
        f.write("=" * 132 + "\n")
        f.write(f"{'Target/Group':^16} | {'Line# (x-y)':^15} | {'p-Center(eV)':^14} | {'N_p (int, e)':^14} | {near_col_header:^20} | {'Mag(mu_B)':^11} | {'Redox Lability':^16}\n")
        f.write("-" * 132 + "\n")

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

            f.write(f"{tag:^16} | {line_lbl:^15} | {p_center:^14.4f} | {p_int:^14.4f} | {p_near:^20.4f} | {mag_val:^11.4f} | {lability:^16}\n")
        f.write("=" * 132 + "\n")
        f.write(" [EXPLANATION OF DESCRIPTORS]\n")
        f.write("  1. Target/Group         : Single ligand or polyanion/bonded group (e.g. C1-N25, P1-PO_4, S1-SO_4).\n")
        f.write("  2. Line# (x-y)          : Corresponding POSCAR line numbers.\n")
        f.write("  3. p-Center(eV)         : First moment energy center of valence p-electrons relative to E_F (0.0 eV).\n")
        f.write(f"  4. {near_col_header:<20} : Integrated p-electron density directly beneath E_F ([-{delta_ef:.2f}, 0.0] eV).\n")
        f.write("  5. Redox Lability       : Qualitative assessment based on p-band center proximity to Fermi Level.\n")
        f.write("=" * 132 + "\n")

    # 2. ORBITAL 明细表
    with open(orb_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 148 + "\n")
        f.write("                  LIGAND / POLYANION p-ORBITAL RESOLVED BAND CENTERS & SPIN SPLITTING REPORT\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 148 + "\n")
        f.write(f"{'Target/Group':^16} | {'Line#':^13} | {'Spin':^6} | {'px Center':^12} | {'py Center':^12} | {'pz Center':^12} | {'p-Band Center':^15} | {'Delta_ex(p, eV)':^16}\n")
        f.write("-" * 148 + "\n")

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
                f.write(f"{tag:^16} | {line_lbl:^13} | {spin:^6} | {c_px:^12} | {c_py:^12} | {c_pz:^12} | {c_p:^15} | {s_dex:^16}\n")
            f.write("-" * 148 + "\n")
        f.write("=" * 148 + "\n")

    return total_rpt_path, orb_rpt_path


def run_pbc_workflow(args=None):
    """🚀 VASPFLOW PBC: 配体及聚阴离子基团 p-带中心与阴离子活性全自动分析引擎"""
    base_dir = Path(".")

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 配体及聚阴离子 p-带中心 (p-Band Center) 与阴离子活性自动化分析")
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

    detected_poly_groups = detect_polyanion_groups(atom_map, lattice)
    if detected_poly_groups:
        print("\n    🔗 拓扑网络检测: 成功识别到以下共价成键与聚阴离子基团:")
        for gname, glist in detected_poly_groups.items():
            if gname == 'CN':
                print(f"       • 【CN】 氰基配对基团: {len(glist)} 对 (平均键长: {glist[0]['avg_dist']:.3f} Å)")
            else:
                print(f"       • 【{gname}】 聚阴离子多面体: {len(glist)} 个 (平均键长: {glist[0]['avg_dist']:.3f} Å)")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)

    prompt_hints = []
    if detected_poly_groups:
        prompt_hints.extend(list(detected_poly_groups.keys()))
    default_ligs = [e for e in ['C', 'N', 'O', 'S', 'P', 'F', 'Cl'] if e in elem_order]
    prompt_hints.extend(default_ligs)

    default_str = ", ".join(prompt_hints[:3]) if prompt_hints else "C, N"
    print(f"\n[可选输入示例]: 单原子 'C, N' 或 'O' | 基团整体 'CN', 'PO', 'SO' | 综合对比 'C, N, CN'")
    raw_target_in = input(f"[?] 请输入待计算的目标 (直接回车默认 '{default_str}'): ").strip()
    
    if not raw_target_in:
        raw_target_in = default_str

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_target_in) if x.strip()]

    calc_singles = []
    calc_groups = []

    for t in tokens:
        t_upper = t.upper().replace('-', '')
        matched_group_key = next((k for k in detected_poly_groups.keys() if k.upper() == t_upper), None)

        if matched_group_key:
            calc_groups.append((matched_group_key, detected_poly_groups[matched_group_key]))
        else:
            matched_el = next((k for k in elem_order if k.lower() == t.lower()), None)
            if matched_el:
                calc_singles.append((matched_el, atom_map[matched_el]))
            else:
                print(f"[-] 警告: 目标 '{t}' 既非已知成键基团，也未在 POSCAR 元素中出现，已跳过。")

    if not calc_singles and not calc_groups:
        print("[-] 未匹配到任何计算目标，流程退出。")
        return

    # 阶段一：提取单原子基础 p-DOS
    print("\n" + "=" * 90)
    print(" 🚀 [阶段一] 正在批量生成与归档各单原子独立 p-DOS 文件...")
    print("=" * 90)

    needed_single_atoms = {}
    for el, atoms in calc_singles:
        for a in atoms:
            needed_single_atoms[a['global_idx']] = (a['tag'], el, a)

    for g_type, groups in calc_groups:
        for g in groups:
            for atom_obj in g['constituents']:
                needed_single_atoms[atom_obj['global_idx']] = (atom_obj['tag'], atom_obj['elem'], atom_obj)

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

    # 阶段二：基团融合归档
    tasks_to_compute = []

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

    for g_type, groups in calc_groups:
        grp_folder_name = f"{g_type}_pdos" if "_" in g_type else f"{g_type[0]}_{g_type[1:]}_pdos"
        grp_folder = base_dir / grp_folder_name
        grp_folder.mkdir(parents=True, exist_ok=True)
        print(f"\n📁 正在构建成键基团/聚阴离子 【{g_type}】 的独立资产仓库: ./{grp_folder.name}/")

        for g in groups:
            group_tag = g['tag']
            group_dest_file = grp_folder / f"{group_tag}_pdos.dat"

            constituent_entries = [(atom_obj['global_idx'], single_file_lookup[atom_obj['global_idx']]) for atom_obj in g['constituents']]

            merge_group_pdos_file(
                constituent_entries,
                group_dest_file,
                group_tag,
                g['line_label']
            )

            group_mag = sum(mag_moments.get(atom_obj['global_idx'], 0.0) for atom_obj in g['constituents'])

            tasks_to_compute.append({
                'type': 'group',
                'tag': group_tag,
                'line_label': g['line_label'],
                'file': group_dest_file,
                'global_idx': g['line_label'],
                'mag': group_mag
            })
            print(f"  [√] 成功融合基团: {grp_folder.name}/{group_dest_file.name} (平均键长: {g['avg_dist']:.3f} Å)")

    print("\n" + "-" * 90)
    print(f"[√] 🎉 阶段一 & 资产构建完成: 共计准备好 {len(tasks_to_compute)} 个分析目标！")
    print("-" * 90)

    # 阶段三：配置积分区间并输出物理原则
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 正在配置配体/聚阴离子 p-带中心积分能量区间")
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

    print(" 💡 【配体 p-带中心与阴离子活性积分原则】:")
    print("    1. 纯价带约束: 考察配体失电子活性与阴离子氧化还原 (Anionic Redox) 必须锁定已占价带，上限 E_max 严格固定为 0.00 eV")
    print("    2. 严禁纳入导带: 若 E_max > 0 eV，会将配体未占反键态计入，导致 p-带中心虚假升高并误判氧化活性")
    print(f"    3. 推荐积分下限: 探测下界 {actual_min:.2f} eV | 推荐 E_min = {rec_emin:.2f} eV (包络完整 2p/3p 价带，隔绝深层 2s 芯态)")
    print("    --------------------------------------------------------------------------------------")

    emin_in = input(f"  [?] 能量下限 E_min (eV, 直接回车采用推荐值 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] 能量上限 E_max (eV, 回车默认 0.00): ").strip()

    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    delta_ef_in = input("  [?] 前线活性窗口宽度 ΔE (eV, 回车默认 1.00 eV): ").strip()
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
    print(f"    • 配体/聚阴离子总 p 带中心报告 : {rpt_total.resolve()}")
    print(f"    • 轨道分解与自旋裂分报告       : {rpt_orb.resolve()}")
    print("=" * 90)

    near_col_header = f"N_p(EF-{delta_ef:.2f}eV, e)"
    print("\n📋 【计算结果预览 (Total DOS 紧凑展示)】:")
    print(f"{'Target/Group':^16} | {'Line# (x-y)':^15} | {'p-Center(eV)':^14} | {'N_p (int, e)':^14} | {near_col_header:^20} | {'Mag(mu_B)':^11}")
    print("-" * 105)
    for r in results[:12]:
        p_tot = r['total']
        print(f"{r['tag']:^16} | {r['line_label']:^15} | {p_tot['p_center']:^14.4f} | {p_tot['p_int']:^14.4f} | {p_tot['p_near_ef']:^20.4f} | {r.get('mag', 0.0):^11.4f}")
    if len(results) > 12:
        print(f"{'...':^105} (共 {len(results)} 个位点/基团，完整明细见 PBC_REPORT_TOTAL.txt)")
    print("-" * 105 + "\n")


if __name__ == "__main__":
    run_pbc_workflow(sys.argv[1:])