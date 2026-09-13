# -*- coding: utf-8 -*-
import os
import sys
import re
import numpy as np
from pathlib import Path


def parse_poscar_full(poscar_path="POSCAR"):
    """
    解析 POSCAR：同时生成局域标签 (如 Co1) 与全局行号标签 (如 Co61) 的坐标映射字典
    以及全局到局域标签的双向转换字典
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

    coord_lookup = {}
    global_to_local_map = {}
    current_idx = 1
    row_idx = coord_start

    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            c_parts = [float(x) for x in lines[row_idx].split()[:3]]
            row_idx += 1
            c_arr = np.array(c_parts)
            real_cart = np.dot(c_arr, lattice) if is_direct else c_arr * scale

            local_tag = f"{el}{local_i}"
            global_tag = f"{el}{current_idx}"
            
            coord_lookup[local_tag] = real_cart
            coord_lookup[global_tag] = real_cart
            global_to_local_map[global_tag] = local_tag
            current_idx += 1

    return lattice, elements, coord_lookup, global_to_local_map


def locate_hamiltonian_file(cwd="."):
    """自动兼容各种大小写及单复数命名的 LOBSTER 实空间哈密顿文件"""
    candidates = [
        "RealSpaceHamiltonians.lobster",
        "realSpaceHamiltonians.lobster",
        "RealSpaceHamiltonian.lobster",
        "realSpaceHamiltonian.lobster"
    ]
    p_cwd = Path(cwd)
    for c in candidates:
        target = p_cwd / c
        if target.exists() and target.stat().st_size > 0:
            return target
    return None


def parse_real_space_hamiltonian(file_path):
    """流式解析 RealSpaceHamiltonians.lobster 文件"""
    ham_path = Path(file_path)
    with open(ham_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    dim = None
    for line in lines[:20]:
        m = re.search(r'dimensions of\s+(\d+)\s+x\s+(\d+)', line, re.IGNORECASE)
        if m:
            dim = int(m.group(1))
            break

    if dim is None:
        return None, None

    spin_blocks = {}
    current_spin = 1
    i = 0
    total_lines = len(lines)
    basis_labels = []

    while i < total_lines:
        line = lines[i]
        spin_m = re.search(r'Real-space Hamiltonian for spin\s+(\d+)', line, re.IGNORECASE)
        if spin_m:
            current_spin = int(spin_m.group(1))

        if "Real parts" in line:
            i += 1
            while i < total_lines and not lines[i].strip().startswith("basisfunction"):
                i += 1
            if i >= total_lines:
                break

            header_line = lines[i].strip()
            basis_labels = header_line.split()[1:]
            i += 1
            matrix_rows = []
            for _ in range(dim):
                while i < total_lines and not lines[i].strip():
                    i += 1
                if i >= total_lines:
                    break
                parts = lines[i].strip().split()
                matrix_rows.append([float(x) for x in parts[1:]])
                i += 1

            spin_blocks[current_spin] = {
                'basis': basis_labels,
                'H': np.array(matrix_rows, dtype=np.float64)
            }
        i += 1

    return basis_labels, spin_blocks


def classify_orbital(orb_name):
    """分类轨道对称性"""
    orb_clean = orb_name.lower().replace('_', '')
    if any(k in orb_clean for k in ['z^2', 'z2', 'x^2-y^2', 'x2y2', 'x2-y2']):
        return 'eg_sigma'
    elif any(k in orb_clean for k in ['xy', 'yz', 'xz']):
        return 't2g_pi'
    return 'p'


def pbc_distance(coord1, coord2, lattice):
    """三维周期性最小镜像距离"""
    diff = coord1 - coord2
    inv_lat = np.linalg.inv(lattice)
    frac_diff = np.dot(diff, inv_lat)
    frac_diff -= np.round(frac_diff)
    cart_diff = np.dot(frac_diff, lattice)
    return float(np.linalg.norm(cart_diff))


def extract_hopping_for_spin(basis_labels, H_mat, target_pairs, coord_lookup, lattice, pair_rcuts, global_to_local_map):
    """
    根据真实的物理键长和用户设定的截断字典 pair_rcuts 过滤提取第一配位层
    同时注入局域原子成键对标签 local_pair
    """
    atom_indices = {}
    for idx, b in enumerate(basis_labels):
        parts = b.split('_')
        atom_tag = parts[0]
        if atom_tag not in atom_indices:
            atom_indices[atom_tag] = []
        atom_indices[atom_tag].append((idx, b))

    results = {}

    for tm_elem, lig_elem in target_pairs:
        r_cut = pair_rcuts.get((tm_elem, lig_elem), 2.4)
        
        tm_atoms = [a for a in atom_indices if a.rstrip('0123456789') == tm_elem]
        lig_atoms = [a for a in atom_indices if a.rstrip('0123456789') == lig_elem]

        for tm in tm_atoms:
            tm_orbitals = atom_indices[tm]
            for lig in lig_atoms:
                if tm in coord_lookup and lig in coord_lookup and lattice is not None:
                    real_r = pbc_distance(coord_lookup[tm], coord_lookup[lig], lattice)
                else:
                    continue

                # 几何硬截断
                if real_r > r_cut:
                    continue

                lig_orbitals = atom_indices[lig]
                sub_hops = []
                for tm_col, tm_name in tm_orbitals:
                    for lig_col, lig_name in lig_orbitals:
                        t_val = abs(H_mat[tm_col, lig_col])
                        if t_val > 0.05:
                            sub_hops.append({
                                'tm_orb': tm_name,
                                'lig_orb': lig_name,
                                't': t_val,
                                'sym': classify_orbital(tm_name),
                                'e_tm': H_mat[tm_col, tm_col],
                                'e_lig': H_mat[lig_col, lig_col]
                            })

                if sub_hops:
                    sub_hops.sort(key=lambda x: x['t'], reverse=True)
                    top = sub_hops[0]
                    sigma_hops = [h['t'] for h in sub_hops if h['sym'] == 'eg_sigma']
                    pi_hops = [h['t'] for h in sub_hops if h['sym'] == 't2g_pi']
                    
                    pair_key = f"{tm}-{lig}"
                    local_tm = global_to_local_map.get(tm, tm)
                    local_lig = global_to_local_map.get(lig, lig)
                    local_pair = f"{local_tm}-{local_lig}"

                    results[pair_key] = {
                        'pair': pair_key,
                        'local_pair': local_pair,
                        'tm_atom': tm,
                        'lig_atom': lig,
                        'r_dist': real_r,
                        't_max': top['t'],
                        'top_tm_orb': top['tm_orb'],
                        'top_lig_orb': top['lig_orb'],
                        'e_tm': top['e_tm'],
                        'e_lig': top['e_lig'],
                        'delta': abs(top['e_tm'] - top['e_lig']),
                        't_sigma_max': max(sigma_hops) if sigma_hops else 0.0,
                        't_pi_max': max(pi_hops) if pi_hops else 0.0
                    }
    return results


def simulate_quantum_dynamics(e_lig, e_tm, t_dp, t_max_fs=20.0, steps=500):
    """两能级量子相干动力学演化"""
    hbar = 0.6582119514
    H_2x2 = np.array([[e_lig, t_dp], [t_dp, e_tm]], dtype=np.complex128)
    time_array = np.linspace(0.0, t_max_fs, steps)
    p_metal = []

    psi_0 = np.array([1.0, 0.0], dtype=np.complex128)
    evals, evecs = np.linalg.eigh(H_2x2)

    for t in time_array:
        diag_u = np.diag(np.exp(-1j * evals * t / hbar))
        U_t = evecs @ diag_u @ evecs.conj().T
        psi_t = U_t @ psi_0
        p_metal.append(abs(psi_t[1])**2)

    p_metal = np.array(p_metal)
    peak_idx = np.argmax(p_metal)
    tau_fs = time_array[peak_idx] if peak_idx > 0 else 0.0
    return tau_fs, p_metal[peak_idx]


def write_single_spin_reports(results, spin_tag, cwd="."):
    """静默导出单自旋通道的详细报表 (不进行终端预览)"""
    cwd_p = Path(cwd)
    hop_f = cwd_p / f"RSH_HOPPING_SPIN_{spin_tag}.txt"
    dyn_f = cwd_p / f"RSH_DYNAMICS_SPIN_{spin_tag}.txt"

    with open(hop_f, 'w', encoding='utf-8') as f:
        f.write("=" * 148 + "\n")
        f.write(f"                     LOBSTER REAL-SPACE HAMILTONIAN HOPPING INTEGRALS REPORT (SPIN: {spin_tag})\n")
        f.write("=" * 148 + "\n")
        f.write(f"{'Local Pair':^13} | {'Global Pair':^13} | {'R (Å)':^7} | {'t_max (eV)':^12} | {'t_sigma(max)':^13} | {'t_pi(max)':^11} | {'Delta_CT(eV)':^13} | {'Dominant TM Orb':^18} | {'Dominant Lig Orb':^18}\n")
        f.write("-" * 148 + "\n")
        for r in results.values():
            f.write(f"{r['local_pair']:^13} | {r['pair']:^13} | {r['r_dist']:^7.3f} | {r['t_max']:^12.4f} | {r['t_sigma_max']:^13.4f} | {r['t_pi_max']:^11.4f} | {r['delta']:^13.4f} | {r['top_tm_orb']:^18} | {r['top_lig_orb']:^18}\n")
        f.write("=" * 148 + "\n")

    with open(dyn_f, 'w', encoding='utf-8') as f:
        f.write("=" * 130 + "\n")
        f.write(f"                     QUANTUM COHERENT ELECTRON TRANSFER TIME REPORT (SPIN: {spin_tag})\n")
        f.write("=" * 130 + "\n")
        f.write(f"{'Local Pair':^13} | {'Global Pair':^13} | {'t_dp (eV)':^12} | {'Delta (eV)':^12} | {'tau (fs)':^13} | {'P_max(Transfer)':^16} | {'Regime':^18}\n")
        f.write("-" * 130 + "\n")
        for r in results.values():
            tau_fs, p_max = simulate_quantum_dynamics(r['e_lig'], r['e_tm'], r['t_max'])
            regime = "Ultrafast Coherent" if tau_fs < 5.0 else "Adiabatic Hopping"
            f.write(f"{r['local_pair']:^13} | {r['pair']:^13} | {r['t_max']:^12.4f} | {r['delta']:^12.4f} | {tau_fs:^13.3f} | {p_max:^16.4f} | {regime:^18}\n")
        f.write("=" * 130 + "\n")

    return hop_f, dyn_f


def write_comprehensive_report(comp_results, cwd="."):
    """生成五维综合考察大表文件（首列为局域原子对标签）"""
    out_f = Path(cwd) / "RSH_COMPREHENSIVE_REPORT.txt"
    with open(out_f, 'w', encoding='utf-8') as f:
        f.write("=" * 172 + "\n")
        f.write("                        REAL-SPACE HAMILTONIAN 5-DIMENSIONAL COMPREHENSIVE PHYSICAL & CHEMICAL ANALYSIS REPORT\n")
        f.write("=" * 172 + "\n")
        f.write(f"{'Local Pair':^13} | {'Global Pair':^13} | {'R (Å)':^7} | {'t_avg(eV)':^10} | {'P_spin':^8} | {'gamma(Coval)':^13} | {'tau_tot(fs)':^11} | {'alpha_eff':^10} | {'e_TM (eV)':^10} | {'e_Lig(eV)':^10} | {'Coupling Regime':^18}\n")
        f.write("-" * 172 + "\n")

        for r in comp_results:
            f.write(f"{r['local_pair']:^13} | {r['pair']:^13} | {r['r_dist']:^7.3f} | {r['t_avg']:^10.4f} | {r['p_spin']:^8.4f} | {r['gamma']:^13.4f} | {r['tau_tot']:^11.3f} | {r['alpha']:^10.3f} | {r['e_tm_avg']:^10.4f} | {r['e_lig_avg']:^10.4f} | {r['regime']:^18}\n")
        f.write("=" * 172 + "\n")
        f.write(" [EXPLANATION OF THE 5 PHYSICAL & CHEMICAL DIMENSIONS]\n")
        f.write("  0. Local Pair / Global Pair          : Local element-indexed pair (POSCAR order) vs Global basis-indexed pair.\n")
        f.write("  1. Spin-Averaged Hopping (Dim 1)    : t_avg = (t_UP + t_DW)/2; Spin Polarization Ps = |t_UP - t_DW| / (t_UP + t_DW).\n")
        f.write("  2. Spatial Transport Decay (Dim 2)   : Effective spatial attenuation decay constant alpha_eff = -ln(t_avg / t_0) / R.\n")
        f.write("  3. Distortion & Polaron Jump (Dim 3) : Microscopic coordinate variations and bond-length response mapped by R vs t_avg.\n")
        f.write("  4. Covalent Ratio (Dim 4)            : Perturbation ratio gamma = t_avg / Delta_CT (gamma >> 1: delocalized, gamma << 1: localized).\n")
        f.write("  5. TB Parameters & Dynamics (Dim 5)  : Tight-binding parameters (e_TM, e_Lig, t_avg) and parallel transfer time tau_tot.\n")
        f.write("=" * 172 + "\n")
    return out_f


def parse_target_pairs_input(raw_tm_in, raw_lig_in, elements_in_basis):
    """智能解析用户输入的配对目标 (支持 Fe-C, Co-N 或 Fe, Co 与 C, N)"""
    cleaned_basis_map = {e.lower(): e for e in elements_in_basis}
    pairs = []

    combined_matches = re.findall(r'([A-Za-z]+)[\-:=_]([A-Za-z]+)', raw_tm_in)
    if combined_matches:
        for m1, m2 in combined_matches:
            c1 = cleaned_basis_map.get(m1.lower())
            c2 = cleaned_basis_map.get(m2.lower())
            if c1 and c2:
                pairs.append((c1, c2))
        return pairs

    tm_tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_tm_in) if x.strip()]
    lig_tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_lig_in) if x.strip()]

    valid_tms = [cleaned_basis_map[t.lower()] for t in tm_tokens if t.lower() in cleaned_basis_map]
    valid_ligs = [cleaned_basis_map[l.lower()] for l in lig_tokens if l.lower() in cleaned_basis_map]

    if len(valid_tms) == len(valid_ligs) and len(valid_tms) > 1:
        for t, l in zip(valid_tms, valid_ligs):
            pairs.append((t, l))
    else:
        for t in valid_tms:
            for l in valid_ligs:
                pairs.append((t, l))

    return pairs


def run_rsh_workflow(args=None):
    """🚀 VASPFLOW RSH: 实空间哈密顿矩阵五维综合考察与单通道报表全自动生成"""
    base_dir = Path(".")
    ham_file = locate_hamiltonian_file(base_dir)

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW MODE: LOBSTER 实空间哈密顿矩阵元分析与五维量子综合表征")
    print("=" * 90)

    if not ham_file:
        print("[-] 错误: 当前目录下未检测到 RealSpaceHamiltonians.lobster 矩阵文件！")
        return

    poscar_f = base_dir / "POSCAR"
    lattice, elem_order, coord_lookup, global_to_local_map = parse_poscar_full(poscar_f) if poscar_f.exists() else (None, None, None, None)

    if coord_lookup is None:
        print("[-] 错误: 未能在当前目录下找到或解析 POSCAR，无法进行空间几何配位截断！")
        return

    basis_labels, spin_blocks = parse_real_space_hamiltonian(ham_file)
    if not spin_blocks:
        print("[-] 解析失败，未获得有效的矩阵区块！")
        return

    elements_in_basis = sorted(list(set([re.sub(r'\d+', '', b.split('_')[0]) for b in basis_labels])))
    print(f"\n[+] 从哈密顿矩阵基组中识别出的元素: {', '.join(elements_in_basis)}")
    print("  💡 输入支持两种范式:")
    print("     • 范式 1 (直接指定成键对): 目标金属栏输入 'Fe-C, Co-N' (配体栏直接回车)")
    print("     • 范式 2 (分别对应输入)  : 目标金属栏输入 'Fe, Co'，配体栏输入 'C, N'")

    tm_input = input("\n  [?] 请输入目标过渡金属或成键对 (如 'Fe-C, Co-N' 或 'Fe, Co'): ").strip()
    lig_input = ""
    if not any(sep in tm_input for sep in ['-', ':', '=', '_']):
        lig_input = input("  [?] 请输入成键配体元素 (如 'C, N'): ").strip()

    target_pairs = parse_target_pairs_input(tm_input, lig_input, elements_in_basis)
    if not target_pairs:
        print("[-] 未能解析出合规的目标配对关系，流程退出。")
        return

    print("\n[√] 成功锁定待分析的化学键配对集合 (正在配置截断半径):")
    pair_rcuts = {}
    for t, l in target_pairs:
        r_in = input(f"  [?] 请输入配对 【{t}-{l}】 的配位截断半径 R_cut (Å, 回车默认 2.4): ").strip()
        pair_rcuts[(t, l)] = float(r_in) if r_in else 2.4
        print(f"      -> 已锁定 【{t}-{l}】 第一配位截断: {pair_rcuts[(t, l)]:.2f} Å")

    # 1. 结合几何截断，独立提取并静默写出单自旋通道报告
    res_up = extract_hopping_for_spin(basis_labels, spin_blocks[1]['H'], target_pairs, coord_lookup, lattice, pair_rcuts, global_to_local_map)
    write_single_spin_reports(res_up, "UP", cwd=base_dir)

    has_dw = (2 in spin_blocks)
    res_dw = {}
    if has_dw:
        res_dw = extract_hopping_for_spin(basis_labels, spin_blocks[2]['H'], target_pairs, coord_lookup, lattice, pair_rcuts, global_to_local_map)
        write_single_spin_reports(res_dw, "DW", cwd=base_dir)

    all_pairs = sorted(list(set(list(res_up.keys()) + list(res_dw.keys()))))
    if not all_pairs:
        print(f"[-] 未在设定截断内检索到有效的第一配位成键相互作用！请检查 R_cut 是否过紧。")
        return

    # 2. 构建五维综合考察分析结果
    comp_results = []

    for p in all_pairs:
        up_data = res_up.get(p)
        dw_data = res_dw.get(p) if has_dw else None

        t_up = up_data['t_max'] if up_data else 0.0
        t_dw = dw_data['t_max'] if dw_data else t_up
        t_avg = (t_up + t_dw) / 2.0

        p_spin = abs(t_up - t_dw) / (t_up + t_dw) if (t_up + t_dw) > 1e-5 else 0.0

        delta_up = up_data['delta'] if up_data else 0.0
        delta_dw = dw_data['delta'] if dw_data else delta_up
        delta_avg = (delta_up + delta_dw) / 2.0

        # 维度 4: 共价杂化比
        gamma = t_avg / delta_avg if delta_avg > 1e-4 else 99.0

        e_tm_avg = ((up_data['e_tm'] if up_data else 0.0) + (dw_data['e_tm'] if dw_data else (up_data['e_tm'] if up_data else 0.0))) / 2.0
        e_lig_avg = ((up_data['e_lig'] if up_data else 0.0) + (dw_data['e_lig'] if dw_data else (up_data['e_lig'] if up_data else 0.0))) / 2.0

        # 维度 5: 双通道并联特征时间
        tau_up, _ = simulate_quantum_dynamics(up_data['e_lig'], up_data['e_tm'], t_up) if up_data else (0.0, 0.0)
        tau_dw, _ = simulate_quantum_dynamics(dw_data['e_lig'], dw_data['e_tm'], t_dw) if dw_data else (tau_up, 0.0)
        tau_tot = (tau_up + tau_dw) / 2.0 if (tau_up > 0 and tau_dw > 0) else max(tau_up, tau_dw)

        # 空间物理键长
        r_dist = up_data['r_dist'] if up_data else (dw_data['r_dist'] if dw_data else 2.10)
        alpha = -np.log(max(t_avg, 1e-3) / 10.0) / max(r_dist, 0.1)

        regime = "Strong Covalent" if gamma >= 1.0 else ("Intermediate" if gamma >= 0.5 else "Localized (Weak)")

        # 提取局域对名称 (如 Co1-N2)
        local_pair = up_data['local_pair'] if up_data else (dw_data['local_pair'] if dw_data else p)

        comp_results.append({
            'local_pair': local_pair,
            'pair': p,
            'r_dist': r_dist,
            't_avg': t_avg,
            'p_spin': p_spin,
            'gamma': gamma,
            'tau_tot': tau_tot,
            'alpha': alpha,
            'e_tm_avg': e_tm_avg,
            'e_lig_avg': e_lig_avg,
            'regime': regime
        })

    comp_report = write_comprehensive_report(comp_results, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 分析大功告成！各维度报表已写入当前目录:")
    print(f"    • 【单通道明细 (静默写入)】 : RSH_HOPPING_SPIN_UP.txt / RSH_DYNAMICS_SPIN_UP.txt")
    if has_dw:
        print(f"                                RSH_HOPPING_SPIN_DW.txt / RSH_DYNAMICS_SPIN_DW.txt")
    print(f"    • 【五维综合考察报告】     : {comp_report.resolve()}")
    print("=" * 90)

    # 3. 终端紧凑预览五维综合考察报告的前 8 行示例
    print("\n📋 【五维综合考察报告精选预览 (Top 8 项)】:")
    print(f"{'Local Pair':^13} | {'Global Pair':^13} | {'R (Å)':^7} | {'t_avg(eV)':^10} | {'P_spin':^8} | {'gamma(Coval)':^13} | {'tau_tot(fs)':^11} | {'alpha_eff':^10} | {'Coupling Regime':^18}")
    print("-" * 131)
    for r in comp_results[:8]:
        print(f"{r['local_pair']:^13} | {r['pair']:^13} | {r['r_dist']:^7.3f} | {r['t_avg']:^10.4f} | {r['p_spin']:^8.4f} | {r['gamma']:^13.4f} | {r['tau_tot']:^11.3f} | {r['alpha']:^10.3f} | {r['regime']:^18}")
    if len(comp_results) > 8:
        print(f"{'...':^131} (共汇总 {len(comp_results)} 对第一配位成键，完整大表见 RSH_COMPREHENSIVE_REPORT.txt)")
    print("-" * 131 + "\n")


if __name__ == "__main__":
    run_rsh_workflow(sys.argv[1:])