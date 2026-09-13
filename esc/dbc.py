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
    """解析 POSCAR 提取元素顺序及原子映射表"""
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


def extract_single_atom_d_dos(g_idx, tag, dest_file, cwd="."):
    """调用 VASPKIT 115 提取单个金属原子的 5 个 d 轨道投影"""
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


def find_d_orbital_cols(col_names, g_idx, orb_name):
    """
    匹配指定原子的 d 轨道列号，兼容 VASPKIT dx2-y 截断格式
    """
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


def calc_band_center(energy, dos, emin, emax, delta_ef):
    """
    能带重心及电子积分算法:
    - center: 在 [emin, emax] 区间内计算整体一阶矩能带重心
    - n_occ: 严格在费米面以下已占态 (E <= 0.0 eV) 积分电子数
    - n_near_ef: 在费米面正下方 [-delta_ef, 0.0 eV] 积分前线电子数
    """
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


def generate_dbc_reports(results, emin, emax, delta_ef, cwd="."):
    """生成结构化 DBC 报告"""
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "DBC_REPORT_TOTAL.txt"
    orb_rpt_path = cwd_path / "DBC_REPORT_ORBITAL.txt"

    near_col_header = f"N_d(EF-{delta_ef:.2f}eV)"

    # 1. TOTAL 汇总表
    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 182 + "\n")
        f.write("                  TRANSITION METAL d-BAND CENTER & eg OCCUPATION REPORT - TOTAL DOS\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV) | Front-Line Window: [{-delta_ef:.2f}, 0.00] eV\n")
        f.write("=" * 182 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(eV)':^14} | {'eg-Center(eV)':^14} | {'t2g-Center(eV)':^15} | {'10Dq(eV)':^10} | {'N_d(occ, e)':^13} | {near_col_header:^18} | {'n_eg(occ)':^11} | {'eg_Filling':^16} | {'Mag(mu_B)':^10} | {'Activity Level':^15}\n")
        f.write("-" * 182 + "\n")

        for r in results:
            d_tot = r['total']
            d_center = d_tot['d_center']
            eg_center = d_tot['eg_center']
            t2g_center = d_tot['t2g_center']
            ten_dq = eg_center - t2g_center

            d_occ = d_tot['d_occ']
            d_near = d_tot['d_near_ef']
            n_eg_occ = d_tot['eg_occ']

            if abs(n_eg_occ - 1.0) <= 0.35:
                eg_filling_str = "eg ~ 1 (Optimal)"
            elif n_eg_occ < 0.65:
                eg_filling_str = "eg < 1 (Low)"
            elif n_eg_occ <= 2.2:
                eg_filling_str = "eg ~ 2 (Filled)"
            else:
                eg_filling_str = "eg > 2 (High)"

            if d_center >= -1.5 or (d_near / max(delta_ef, 0.1)) >= 0.50:
                act_str = "Very High"
            elif d_center >= -2.5:
                act_str = "High"
            elif d_center >= -4.0:
                act_str = "Moderate"
            else:
                act_str = "Deep (Inert)"

            f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {d_center:^14.4f} | {eg_center:^14.4f} | {t2g_center:^15.4f} | {ten_dq:^10.4f} | {d_occ:^13.4f} | {d_near:^18.4f} | {n_eg_occ:^11.4f} | {eg_filling_str:^16} | {r.get('mag', 0.0):^10.4f} | {act_str:^15}\n")
        f.write("=" * 182 + "\n")
        f.write(" [PHYSICAL EXPLANATION OF REPORT DESCRIPTORS]\n")
        f.write("  1. d-Center(eV)         : First-moment energy center of 3d-electrons within [E_min, E_max] relative to E_F (0.0 eV).\n")
        f.write("  2. eg/t2g-Center(eV)    : First-moment energy centers of eg and t2g manifolds.\n")
        f.write("  3. 10Dq(eV)             : Octahedral crystal field splitting = eg_center - t2g_center.\n")
        f.write("  4. N_d(occ, e)          : Integrated occupied valence d-electrons beneath Fermi level (E <= 0.00 eV).\n")
        f.write("  5. n_eg(occ)            : True occupied valence eg electrons beneath Fermi level (E <= 0.00 eV).\n")
        f.write("  6. eg_Filling           : Qualitative orbital filling descriptor based on the Shao-Horn principle.\n")
        f.write("=" * 182 + "\n")

    # 2. ORBITAL 明细表
    with open(orb_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 158 + "\n")
        f.write("                  TRANSITION METAL d-ORBITAL RESOLVED BAND CENTERS & SPIN SPLITTING REPORT\n")
        f.write(f" Integration Energy Window: [{emin:.4f}, {emax:.4f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 158 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^6} | {'dz2':^9} | {'dx2-y2':^9} | {'dxy':^9} | {'dxz':^9} | {'dyz':^9} | {'eg Center':^11} | {'t2g Center':^12} | {'d-Center':^11} | {'Delta_ex(d, eV)':^16}\n")
        f.write("-" * 158 + "\n")

        for r in results:
            tag = r['tag']
            g_idx = r['global_idx']
            s_up = r['UP']
            s_dw = r['DW']
            delta_ex_d = s_dw['d_center'] - s_up['d_center']

            for spin in ['UP', 'DW']:
                s_data = r[spin]
                c_dz2 = f"{s_data['dz2'][0]:.4f}"
                c_dx2 = f"{s_data['dx2-y2'][0]:.4f}"
                c_dxy = f"{s_data['dxy'][0]:.4f}"
                c_dxz = f"{s_data['dxz'][0]:.4f}"
                c_dyz = f"{s_data['dyz'][0]:.4f}"
                c_eg = f"{s_data['eg_center']:^11.4f}"
                c_t2g = f"{s_data['t2g_center']:^12.4f}"
                c_d = f"{s_data['d_center']:^11.4f}"

                s_dex = f"{delta_ex_d:10.4f}" if spin == 'DW' else f"{'-':^16}"
                f.write(f"{tag:^8} | {g_idx:^6d} | {spin:^6} | {c_dz2:^9} | {c_dx2:^9} | {c_dxy:^9} | {c_dxz:^9} | {c_dyz:^9} | {c_eg} | {c_t2g} | {c_d} | {s_dex:^16}\n")
            f.write("-" * 158 + "\n")
        f.write("=" * 158 + "\n")

    return total_rpt_path, orb_rpt_path


def run_dbc_workflow(args=None):
    """🚀 VASPFLOW DBC: 过渡金属 d-带中心与前线活性全自动分析引擎"""
    base_dir = Path(".")

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 过渡金属 d-带中心 (d-Band Center, ε_d) 自动化分析")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 当前目录下缺失 POSCAR 或 DOSCAR，无法执行态密度拓扑提取！")
        return

    elem_order, atom_map = parse_poscar_elements(poscar_f)
    print("\n[+] 当前体系检测到的元素及其原子总量:")
    for el in elem_order:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个原子 (范围: {el}1 ~ {el}{len(atom_map[el])})")

    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)
    if mag_moments:
        print(f"[+] 成功从 OUTCAR 中捕获到 {len(mag_moments)} 个原子的最终收敛局域磁矩！")
    else:
        print("[-] 提示: 未在 OUTCAR 中检测到磁矩信息，磁矩列将默认为 0.0000。")

    print("\n[可选输入示例]: 'Fe' (单一元素) | 'Fe, Co' (多种元素) | 'Ti, V, Cr' 等")
    raw_target_in = input("[?] 请输入待计算的目标过渡金属元素 (多个用逗号或空格隔开): ").strip()
    if not raw_target_in:
        print("[-] 未输入任何元素，流程退出。")
        return

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_target_in) if x.strip()]

    element_groups = []
    for t in tokens:
        matched_el = next((k for k in elem_order if k.lower() == t.lower()), None)
        if matched_el:
            element_groups.append((matched_el, atom_map[matched_el]))
        else:
            print(f"[-] 警告: 元素 '{t}' 不在当前 POSCAR 结构中，已跳过。")

    if not element_groups:
        print("[-] 未匹配到任何合规的目标金属原子，流程退出。")
        return

    total_atom_count = sum(len(atoms) for _, atoms in element_groups)
    print(f"\n[√] 成功锁定待计算目标金属，共计包含 {total_atom_count} 个原子。")

    # 阶段一：批量生成各金属独立 PDOS
    print("\n" + "=" * 90)
    print(" 🚀 [阶段一] 开始批量生成并归档各金属原子独立 d-DOS 文件...")
    print("=" * 90)

    atom_file_tasks = []
    for el, atoms in element_groups:
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        print(f"\n📁 正在构建金属元素 【{el}】 的 PDOS 资产仓库: ./{el_folder.name}/")

        for a in atoms:
            g_idx = a['global_idx']
            tag = a['tag']
            dest_file = el_folder / f"{tag}_pdos.dat"
            atom_file_tasks.append((g_idx, tag, dest_file))

            if dest_file.exists() and dest_file.stat().st_size > 0:
                print(f"  [o] 检测到已存在: {dest_file.name}，跳过调用。")
                continue

            success = extract_single_atom_d_dos(g_idx, tag, dest_file, cwd=base_dir)
            if success:
                print(f"  [√] 已成功生成并归档: {el_folder.name}/{dest_file.name}")
            else:
                print(f"  [-] 警告: {tag} 生成失败，请排查！")

    print("\n" + "-" * 90)
    print(f"[√] 🎉 阶段一完成: 所有 {len(atom_file_tasks)} 个金属原子的独立 PDOS 文件归档完毕！")
    print("-" * 90)

    # 阶段二：配置积分区间并输出体系选型指南
    print("\n" + "=" * 90)
    print(" 📊 [阶段二] 正在配置 d-带重心与前线活性积分能量区间")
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

    print(" 💡 【d-带中心与晶体场裂分积分原则与物理边界】:")
    print("    1. 物理基准: 经典催化 d-band center 通常仅统计已占价带；但在配位多面体中，eg* 轨道属于强 σ 反键态，")
    print("       其主峰大多处于导带 (E > 0 eV)。若仅截断在 0 eV，反键态丢失将人为导致 eg 能量被配体成键带拖拽下沉。")
    print(f"    2. 推荐全局区间: [{rec_emin:.2f}, {rec_emax:.2f}] eV (与 cfs.py 保持自洽，完整包裹价带与导带反键峰)")
    print("    3. 前线窗口: ΔE 为费米面正下方积分宽度 [-ΔE, 0.00] eV，用于统计已占前沿活性电子密度")
    print("    --------------------------------------------------------------------------------------")

    emin_in = input(f"  [?] 能带积分下限 E_min (eV, 直接回车采用推荐值 {rec_emin:.2f}): ").strip()
    emax_in = input(f"  [?] 能带积分上限 E_max (eV, 包含导带 eg* 建议回车默认 {rec_emax:.2f}): ").strip()

    emin = float(emin_in) if emin_in else rec_emin
    emax = float(emax_in) if emax_in else rec_emax

    delta_ef_in = input("  [?] 费米面下方近邻前线窗口宽度 ΔE (eV, 直接回车采用默认 1.00 eV): ").strip()
    delta_ef = float(delta_ef_in) if delta_ef_in else 1.0

    print(f"\n  [+] 能带积分区间已锁定 : [{emin:.2f}, {emax:.2f}] eV")
    print(f"  [+] 前线活性积分区间已锁定 : [{-delta_ef:.2f}, 0.00] eV")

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

            c_tot, int_tot, n_occ_tot, _ = calc_band_center(energy, dos_tot, emin, emax, delta_ef)
            c_up, int_up, n_occ_up, _ = calc_band_center(energy, dos_up, emin, emax, delta_ef)
            c_dw, int_dw, n_occ_dw, _ = calc_band_center(energy, dos_dw, emin, emax, delta_ef)

            atom_res['total'][orb] = (c_tot, int_tot, n_occ_tot)
            atom_res['UP'][orb] = (c_up, int_up, n_occ_up)
            atom_res['DW'][orb] = (c_dw, int_dw, n_occ_dw)

        # 汇总 eg, t2g 与全体 3d 轨道
        for spin_key in ['total', 'UP', 'DW']:
            target_dos = dos_dict['TOTAL'] if spin_key == 'total' else dos_dict[spin_key]

            eg_dos = target_dos['dz2'] + target_dos['dx2-y2']
            t2g_dos = target_dos['dxy'] + target_dos['dxz'] + target_dos['dyz']
            all_d_dos = eg_dos + t2g_dos

            eg_c, eg_int, eg_occ, _ = calc_band_center(energy, eg_dos, emin, emax, delta_ef)
            t2g_c, t2g_int, t2g_occ, _ = calc_band_center(energy, t2g_dos, emin, emax, delta_ef)
            d_c, d_int, d_occ, d_near_ef = calc_band_center(energy, all_d_dos, emin, emax, delta_ef)

            atom_res[spin_key]['d_center'] = d_c
            atom_res[spin_key]['eg_center'] = eg_c
            atom_res[spin_key]['t2g_center'] = t2g_c
            atom_res[spin_key]['d_occ'] = d_occ
            atom_res[spin_key]['eg_occ'] = eg_occ
            atom_res[spin_key]['t2g_occ'] = t2g_occ
            atom_res[spin_key]['d_near_ef'] = d_near_ef

        results.append(atom_res)

    rpt_total, rpt_orb = generate_dbc_reports(results, emin, emax, delta_ef, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 批量分析大功告成！两份结构化报告已导出至当前同级目录:")
    print(f"    • 金属总 d 带中心报告 (Total d-Band Center) : {rpt_total.resolve()}")
    print(f"    • 轨道分解与自旋裂分报告 (Orbital & Spin)   : {rpt_orb.resolve()}")
    print("=" * 90)

    # 终端预览
    near_col_header = f"N_d(EF-{delta_ef:.2f}eV)"
    print("\n📋 【计算结果预览 (Total DOS 紧凑展示)】:")
    print(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(eV)':^14} | {'eg-Center(eV)':^14} | {'t2g-Center(eV)':^15} | {'10Dq(eV)':^10} | {'N_d(occ)':^10} | {near_col_header:^16} | {'n_eg(occ)':^11} | {'eg_Filling':^16}")
    print("-" * 138)
    for r in results[:12]:
        tag = r['tag']
        g_idx = r['global_idx']
        d_tot = r['total']
        n_eg_occ = d_tot['eg_occ']
        ten_dq = d_tot['eg_center'] - d_tot['t2g_center']

        if abs(n_eg_occ - 1.0) <= 0.35:
            eg_filling_str = "eg ~ 1 (Optimal)"
        elif n_eg_occ < 0.65:
            eg_filling_str = "eg < 1 (Low)"
        elif n_eg_occ <= 2.2:
            eg_filling_str = "eg ~ 2 (Filled)"
        else:
            eg_filling_str = "eg > 2 (High)"

        print(f"{tag:^8} | {g_idx:^6d} | {d_tot['d_center']:^14.4f} | {d_tot['eg_center']:^14.4f} | {d_tot['t2g_center']:^15.4f} | {ten_dq:^10.4f} | {d_tot['d_occ']:^10.4f} | {d_tot['d_near_ef']:^16.4f} | {n_eg_occ:^11.4f} | {eg_filling_str:^16}")
    if len(results) > 12:
        print(f"{'...':^138} (共 {len(results)} 个金属位点，完整明细见 DBC_REPORT_TOTAL.txt)")
    print("-" * 138 + "\n")


if __name__ == "__main__":
    run_dbc_workflow(sys.argv[1:])