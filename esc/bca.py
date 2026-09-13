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

    coord_start = check_start_idx
    is_direct = True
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
    coords_dict = {}
    current_idx = 1
    row_idx = coord_start

    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag = f"{el}{local_i}"
            c_parts = [float(x) for x in lines[row_idx].split()[:3]]
            row_idx += 1
            c_arr = np.array(c_parts)
            real_cart = np.dot(c_arr, lattice) if is_direct else c_arr * scale

            atom_map[el].append({'global_idx': current_idx, 'tag': tag, 'elem': el})
            coords_dict[tag] = real_cart
            coords_dict[current_idx] = real_cart
            current_idx += 1

    return lattice, elements, atom_map, coords_dict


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


def calc_band_center(energy, dos, emin, emax):
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    integral_dos = integrate_curve(sub_dos, sub_e)
    if integral_dos < 1e-4:
        return 0.0, 0.0
    center = integrate_curve(sub_e * sub_dos, sub_e) / integral_dos
    return center, integral_dos


def find_orbital_cols(col_names, g_idx, orb_name):
    up_idx, dw_idx = None, None
    for idx, col in enumerate(col_names[1:], 1):
        clean_col = col.lower().replace('-', '')
        if f"_{g_idx}_" not in clean_col:
            continue
        matched = False
        if orb_name == 'dx2-y2':
            matched = any(k in clean_col for k in ['dx2y', 'dx2', 'x2y', 'x2'])
        else:
            matched = orb_name.lower().replace('-', '') in clean_col
        if matched:
            if clean_col.startswith("up"):
                up_idx = idx
            elif clean_col.startswith("dw"):
                dw_idx = idx
            elif not up_idx and not dw_idx:
                up_idx = idx
    return up_idx, dw_idx


def extract_pdos_via_vaspkit(g_idx, tag, dest_file, orbitals, cwd="."):
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)
    src_file = Path(cwd) / "PDOS_USER.dat"
    if src_file.exists() and src_file.stat().st_size > 0:
        shutil.copy2(src_file, dest_file)
        return True
    return False


def get_or_extract_atom_pdos(g_idx, tag, elem, orb_type, cwd="."):
    base_dir = Path(cwd)
    folder = base_dir / f"{elem}_pdos"
    folder.mkdir(parents=True, exist_ok=True)
    dest_file = folder / f"{tag}_pdos.dat"

    if dest_file.exists() and dest_file.stat().st_size > 0:
        return dest_file

    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz'] if orb_type == 'd' else ['px', 'py', 'pz']
    success = extract_pdos_via_vaspkit(g_idx, tag, dest_file, orbitals, cwd=cwd)
    return dest_file if success else None


def generate_bca_reports(results, emin, emax, u_eff, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "BCA_REPORT_TOTAL.txt"
    spin_rpt = cwd_path / "BCA_REPORT_SPIN.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 175 + "\n")
        f.write("                           TRANSITION METAL d - LIGAND p INTERFACE COUPLING & CHARGE-TRANSFER REPORT (TOTAL DOS)\n")
        f.write(f" Energy Integration Window: [{emin:.3f}, {emax:.3f}] eV (Fermi Level = 0.00 eV) | Effective Coulomb U_eff = {u_eff:.2f} eV\n")
        f.write("=" * 175 + "\n")
        f.write(f"{'TM-Site':^9} | {'Coord-Env':^12} | {'R_avg(Å)':^9} | {'eps_d(eV)':^11} | {'eps_p(eV)':^11} | {'Delta_dp(eV)':^13} | {'H_cov':^10} | {'dd_dp(eV)':^10} | {'Mag(mu_B)':^10} | {'ZSA State':^14} | {'Redox Center':^14} | {'Interface Coupling':^20}\n")
        f.write("-" * 175 + "\n")
        for r in results:
            f.write(f"{r['tm_tag']:^9} | {r['coord_label']:^12} | {r['r_avg']:^9.3f} | {r['eps_d_tot']:^11.4f} | {r['eps_p_tot']:^11.4f} | {r['delta_dp_tot']:^13.4f} | {r['h_cov']:^10.4f} | {r['dd_dp']:^10.4f} | {r['mag']:^10.4f} | {r['zsa_state']:^14} | {r['redox_center']:^14} | {r['regime']:^20}\n")
        f.write("=" * 175 + "\n")
        f.write(" [DESCRIPTORS EXPLANATION]\n")
        f.write("  1. Delta_dp = |eps_d - eps_p|       : Band center energy mismatch across the local octahedral coordination interface.\n")
        f.write("  2. H_cov = 1 / Delta_dp^2           : Normalized interfacial covalency score (higher value represents stronger hybridization).\n")
        f.write("  3. dd_dp = Delta_dp(DW) - Delta_dp(UP): Spin-filtering barrier splitting quantifying spin-polarized transport disparity.\n")
        f.write("  4. ZSA State Classification         : If Delta_dp < U_eff -> Charge-Transfer (CT); Else -> Mott-Hubbard (MH).\n")
        f.write("  5. Redox Center Affinity            : TM-dominated if eps_d > eps_p; Ligand-anionic active if eps_p approaches/exceeds eps_d.\n")
        f.write("=" * 175 + "\n")

    with open(spin_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 165 + "\n")
        f.write("                         TRANSITION METAL d - LIGAND p INTERFACE COUPLING REPORT (SPIN-RESOLVED)\n")
        f.write(f" Energy Integration Window: [{emin:.3f}, {emax:.3f}] eV (Fermi Level = 0.00 eV)\n")
        f.write("=" * 165 + "\n")
        f.write(f"{'TM-Site':^9} | {'Coord-Env':^12} | {'Spin':^6} | {'eps_d(eV)':^12} | {'eps_p(eV)':^12} | {'Delta_dp(eV)':^14} | {'H_cov':^11} | {'eg_center':^11} | {'t2g_center':^12} | {'ZSA State':^15}\n")
        f.write("-" * 165 + "\n")
        for r in results:
            for spin in ['UP', 'DW']:
                eps_d = r[spin]['eps_d']
                eps_p = r[spin]['eps_p']
                delta_dp = abs(eps_d - eps_p)
                h_cov = 1.0 / max(delta_dp**2, 1e-4)
                zsa = "Charge-Transfer" if delta_dp < u_eff else "Mott-Hubbard"
                f.write(f"{r['tm_tag']:^9} | {r['coord_label']:^12} | {spin:^6} | {eps_d:^12.4f} | {eps_p:^12.4f} | {delta_dp:^14.4f} | {h_cov:^11.4f} | {r[spin]['eg_c']:^11.4f} | {r[spin]['t2g_c']:^12.4f} | {zsa:^15}\n")
            f.write("-" * 165 + "\n")
        f.write("=" * 165 + "\n")

    return total_rpt, spin_rpt


def run_bca_workflow(args=None):
    """🚀 VASPFLOW BCA: 金属 d 与配体 p 能带耦合中心差分析引擎"""
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: 过渡金属 d - 配体 p 能带中心耦合分析 (Band Coupling Analysis)")
    print("=" * 90)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 当前目录下缺失 POSCAR 或 DOSCAR，无法执行能带耦合提取！")
        return

    lattice, elements, atom_map, coords_dict = parse_poscar_full(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)

    print("\n[+] 识别到的晶格元素组成:")
    for el in elements:
        print(f"    • {el:<4s}: {len(atom_map[el])} 个原子")

    raw_tm = input("\n[?] 请输入目标过渡金属元素 (如 'Fe' 或 'Fe, Co'): ").strip()
    raw_lig = input("[?] 请输入配位阴离子/配体元素 (如 'C' 或 'O' 或 'N'): ").strip()
    if not raw_tm or not raw_lig:
        print("[-] 输入无效，流程退出。")
        return

    tm_elements = [x.strip() for x in re.split(r'[,;\s]+', raw_tm) if x.strip()]
    lig_elements = [x.strip() for x in re.split(r'[,;\s]+', raw_lig) if x.strip()]

    # 锁定所有配体原子并提取/读取其 p-DOS
    print("\n[+] 正在检索与准备配体 p-DOS 数据库...")
    lig_atoms_all = []
    for le in lig_elements:
        matched = next((k for k in elements if k.lower() == le.lower()), None)
        if matched:
            lig_atoms_all.extend(atom_map[matched])

    lig_files = {}
    for la in lig_atoms_all:
        f = get_or_extract_atom_pdos(la['global_idx'], la['tag'], la['elem'], orb_type='p', cwd=base_dir)
        if f:
            lig_files[la['tag']] = (la['global_idx'], f)

    # 锁定所有金属原子并提取/读取其 d-DOS
    print("[+] 正在检索与准备过渡金属 d-DOS 数据库...")
    tm_atoms_all = []
    for te in tm_elements:
        matched = next((k for k in elements if k.lower() == te.lower()), None)
        if matched:
            tm_atoms_all.extend(atom_map[matched])

    tm_files = {}
    for ta in tm_atoms_all:
        f = get_or_extract_atom_pdos(ta['global_idx'], ta['tag'], ta['elem'], orb_type='d', cwd=base_dir)
        if f:
            tm_files[ta['tag']] = (ta['global_idx'], f)

    # 确定积分区间
    emin_in = input("\n[?] 能带重心积分能量下限 E_min (eV, 回车默认 -10.0): ").strip()
    emax_in = input("[?] 能带重心积分能量上限 E_max (eV, 回车默认 0.00): ").strip()
    emin = float(emin_in) if emin_in else -10.0
    emax = float(emax_in) if emax_in else 0.0

    u_in = input("[?] 过渡金属有效库仑排斥能 U_eff (eV, 用于 ZSA 分类, 回车默认 4.0): ").strip()
    u_eff = float(u_in) if u_in else 4.0

    # 1. 预计算每个配体原子的 p-band center
    p_orbitals = ['px', 'py', 'pz']
    lig_centers = {}
    for l_tag, (l_gidx, l_path) in lig_files.items():
        energy, col_names, data = parse_pdos_file(l_path)
        if energy is None:
            continue
        p_up, p_dw = np.zeros_like(energy), np.zeros_like(energy)
        for po in p_orbitals:
            u_c, d_c = find_orbital_cols(col_names, l_gidx, po)
            if u_c is not None:
                p_up += np.abs(data[:, u_c])
            if d_c is not None:
                p_dw += np.abs(data[:, d_c])
        p_tot = p_up + p_dw
        cp_tot, _ = calc_band_center(energy, p_tot, emin, emax)
        cp_up, _ = calc_band_center(energy, p_up, emin, emax)
        cp_dw, _ = calc_band_center(energy, p_dw, emin, emax)
        lig_centers[l_tag] = {'tot': cp_tot, 'UP': cp_up, 'DW': cp_dw}

    # 2. 遍历每个过渡金属中心，计算局域配位多面体的 d-p 耦合
    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    results = []

    for ta in tm_atoms_all:
        tm_tag = ta['tag']
        tm_gidx = ta['global_idx']
        if tm_tag not in tm_files:
            continue

        tm_path = tm_files[tm_tag][1]
        energy, col_names, data = parse_pdos_file(tm_path)
        if energy is None:
            continue

        # 计算 TM d 轨道重心
        d_up, d_dw = np.zeros_like(energy), np.zeros_like(energy)
        eg_up, eg_dw = np.zeros_like(energy), np.zeros_like(energy)
        t2g_up, t2g_dw = np.zeros_like(energy), np.zeros_like(energy)

        for orb in d_orbitals:
            u_c, d_c = find_orbital_cols(col_names, tm_gidx, orb)
            dos_u = np.abs(data[:, u_c]) if u_c is not None else np.zeros_like(energy)
            dos_d = np.abs(data[:, d_c]) if d_c is not None else np.zeros_like(energy)
            d_up += dos_u
            d_dw += dos_d
            if orb in ['dz2', 'dx2-y2']:
                eg_up += dos_u
                eg_dw += dos_d
            else:
                t2g_up += dos_u
                t2g_dw += dos_d

        cd_tot, _ = calc_band_center(energy, d_up + d_dw, emin, emax)
        cd_up, _ = calc_band_center(energy, d_up, emin, emax)
        cd_dw, _ = calc_band_center(energy, d_dw, emin, emax)

        ceg_up, _ = calc_band_center(energy, eg_up, emin, emax)
        ceg_dw, _ = calc_band_center(energy, eg_dw, emin, emax)
        ct2g_up, _ = calc_band_center(energy, t2g_up, emin, emax)
        ct2g_dw, _ = calc_band_center(energy, t2g_dw, emin, emax)

        # 搜索最近邻 6 个配体形成配位八面体
        tm_pos = coords_dict[tm_tag]
        lig_dists = []
        for la in lig_atoms_all:
            l_tag = la['tag']
            if l_tag in lig_centers:
                dist = pbc_distance(tm_pos, coords_dict[l_tag], lattice)
                lig_dists.append((dist, l_tag))
        lig_dists.sort(key=lambda x: x[0])
        first_shell = lig_dists[:6]

        r_avg = np.mean([d for d, _ in first_shell])
        shell_tags = [lt for _, lt in first_shell]
        coord_label = f"{shell_tags[0].rstrip('0123456789')}_6"

        mean_p_tot = np.mean([lig_centers[lt]['tot'] for lt in shell_tags])
        mean_p_up = np.mean([lig_centers[lt]['UP'] for lt in shell_tags])
        mean_p_dw = np.mean([lig_centers[lt]['DW'] for lt in shell_tags])

        delta_dp_tot = abs(cd_tot - mean_p_tot)
        delta_dp_up = abs(cd_up - mean_p_up)
        delta_dp_dw = abs(cd_dw - mean_p_dw)

        h_cov = 1.0 / max(delta_dp_tot**2, 1e-4)
        dd_dp = delta_dp_dw - delta_dp_up

        zsa_state = "Charge-Transfer" if delta_dp_tot < u_eff else "Mott-Hubbard"
        redox_center = "TM-d Favored" if cd_tot > mean_p_tot else "Ligand-Anionic"
        regime = "Strong Covalent" if delta_dp_tot < 2.0 else ("Intermediate" if delta_dp_tot < 4.0 else "Localized/Ionic")

        results.append({
            'tm_tag': tm_tag,
            'tm_gidx': tm_gidx,
            'coord_label': coord_label,
            'r_avg': r_avg,
            'eps_d_tot': cd_tot,
            'eps_p_tot': mean_p_tot,
            'delta_dp_tot': delta_dp_tot,
            'h_cov': h_cov,
            'dd_dp': dd_dp,
            'mag': mag_moments.get(tm_gidx, 0.0),
            'zsa_state': zsa_state,
            'redox_center': redox_center,
            'regime': regime,
            'UP': {'eps_d': cd_up, 'eps_p': mean_p_up, 'eg_c': ceg_up, 't2g_c': ct2g_up},
            'DW': {'eps_d': cd_dw, 'eps_p': mean_p_dw, 'eg_c': ceg_dw, 't2g_c': ct2g_dw}
        })

    rpt_tot, rpt_spin = generate_bca_reports(results, emin, emax, u_eff, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 分析完成！耦合报告已写出:")
    print(f"    • 全局耦合特征大表 : {rpt_tot.resolve()}")
    print(f"    • 自旋分解明细报表 : {rpt_spin.resolve()}")
    print("=" * 90)

    print("\n📋 【过渡金属 d - 配体 p 局域耦合分析预览 (Top 8)】:")
    print(f"{'TM-Site':^9} | {'Coord-Env':^12} | {'R_avg(Å)':^9} | {'eps_d(eV)':^11} | {'eps_p(eV)':^11} | {'Delta_dp(eV)':^13} | {'H_cov':^10} | {'dd_dp(eV)':^10} | {'ZSA State':^14} | {'Redox Center':^14}")
    print("-" * 135)
    for r in results[:8]:
        print(f"{r['tm_tag']:^9} | {r['coord_label']:^12} | {r['r_avg']:^9.3f} | {r['eps_d_tot']:^11.4f} | {r['eps_p_tot']:^11.4f} | {r['delta_dp_tot']:^13.4f} | {r['h_cov']:^10.4f} | {r['dd_dp']:^10.4f} | {r['zsa_state']:^14} | {r['redox_center']:^14}")
    print("-" * 135 + "\n")


if __name__ == "__main__":
    run_bca_workflow(sys.argv[1:])