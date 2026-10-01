# -*- coding: utf-8 -*-
import os
import sys
import re
import numpy as np
from pathlib import Path

try:
    from scipy.linalg import expm
    SCIPY_AVAILABLE = True
except ImportError:
    expm = None
    SCIPY_AVAILABLE = False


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
            coord_lookup[f"{el}_{current_idx}"] = real_cart
            coord_lookup[f"{el}_{local_i}"] = real_cart
            global_to_local_map[global_tag] = local_tag
            global_to_local_map[f"{el}_{current_idx}"] = local_tag
            current_idx += 1

    return lattice, elements, coord_lookup, global_to_local_map


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    with open(poscar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [line.strip() for line in f if line.strip()]
    line5_parts = lines[5].split()
    elements = line5_parts if line5_parts[0].isalpha() else None
    if not elements:
        return hubbard_map

    ldau_active = False
    lda_l_list, lda_u_list = [], []

    with open(incar_p, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            clean = line.split('#')[0].split('!')[0].strip()
            if not clean:
                continue
            if re.match(r'^LDAU\s*=', clean, re.IGNORECASE):
                val = clean.split('=')[1].strip().upper()
                if val in ['.TRUE.', 'TRUE', '.T.', 'T', '1']:
                    ldau_active = True
            elif re.match(r'^LDAUL\s*=', clean, re.IGNORECASE):
                lda_l_list = [int(x) for x in clean.split('=')[1].strip().split()]
            elif re.match(r'^LDAUU\s*=', clean, re.IGNORECASE):
                lda_u_list = [float(x) for x in clean.split('=')[1].strip().split()]

    if ldau_active and len(lda_l_list) == len(elements) and len(lda_u_list) == len(elements):
        for el, l_val, u_val in zip(elements, lda_l_list, lda_u_list):
            hubbard_map[el] = {'LDAUL': l_val, 'LDAUU': u_val}
    return hubbard_map


def locate_hamiltonian_file(cwd="."):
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
    ham_path = Path(file_path)
    with open(ham_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    dim = None
    for line in lines[:30]:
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

        if "Real parts" in line or "real parts" in line.lower():
            i += 1
            while i < total_lines and not lines[i].strip().lower().startswith("basisfunction"):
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
                if len(parts) > dim:
                    matrix_rows.append([float(x) for x in parts[-dim:]])
                else:
                    matrix_rows.append([float(x) for x in parts[1:]])
                i += 1
            if len(matrix_rows) == dim:
                spin_blocks[current_spin] = {
                    'basis': basis_labels,
                    'H': np.array(matrix_rows, dtype=np.float64)
                }
        i += 1

    return basis_labels, spin_blocks


def orbital_part(orb_name):
    """从完整基组标签中剥离原子标签，只保留轨道部分。

    LOBSTER 的基组标签形如 "Fe1_3d_z2" / "O1_2p_x"：首个下划线之前是原子标签
    （含元素符号）。判定轨道前必须先剥离，否则元素符号里的字母会污染判定 ——
    例如 S 的 's' 会让所有 S 的 p 轨道被判非法，Pd 的 'd' 会让 5s 被当成 d 轨道。
    """
    text = str(orb_name)
    return text.split('_', 1)[1] if '_' in text else text


def classify_tm_orbital(orb_name):
    orb_clean = orbital_part(orb_name).lower().replace('_', '').replace('^', '')
    if 'd' not in orb_clean:
        return None
    if any(k in orb_clean for k in ['z2', 'z^2', 'x2-y2', 'x2y2', 'x^2-y^2']):
        return 'eg_sigma'
    elif any(k in orb_clean for k in ['xy', 'yz', 'xz']):
        return 't2g_pi'
    return 'd_other'


def is_valid_ligand_orbital(orb_name):
    orb_clean = orbital_part(orb_name).lower().replace('_', '')
    return 'p' in orb_clean and 's' not in orb_clean


def normalize_atom_tag(tag):
    base = tag.split('_')[0]
    m = re.match(r'([A-Za-z]+)[_]?(\d+)', base)
    if m:
        return f"{m.group(1)}{m.group(2)}"
    return base


def pbc_distance(coord1, coord2, lattice):
    diff = coord1 - coord2
    inv_lat = np.linalg.inv(lattice)
    frac_diff = np.dot(diff, inv_lat)
    frac_diff -= np.round(frac_diff)
    cart_diff = np.dot(frac_diff, lattice)
    return float(np.linalg.norm(cart_diff))


def calc_quantum_coherence_and_transfer_prob(delta_ct, t_dp):
    hbar = 0.6582119514
    omega_sq = delta_ct**2 + 4.0 * t_dp**2
    if omega_sq < 1e-8:
        return 0.0, 0.0
    omega_eff = np.sqrt(omega_sq)
    tau_coh = (np.pi * hbar) / omega_eff
    p_max = (4.0 * t_dp**2) / omega_sq
    return tau_coh, p_max


def hybridization_mixing_coefficient(t, delta):
    t, delta = abs(t), abs(delta)
    denom = np.sqrt(t**2 + (delta / 2.0)**2)
    alpha = (t / denom) if denom > 1e-8 else (1.0 if t > 0 else 0.0)
    strength = "Strongly hybridized" if alpha > 0.70 else ("Moderately hybridized" if alpha > 0.40 else "Weakly hybridized")
    return float(alpha), strength


def simulate_lindblad_dissipative_fast(e_lig, e_tm, t_dp, tau_deph_fs=15.0, tau_relax_fs=50.0, t_max_fs=60.0, steps=100):
    hbar = 0.6582119514
    delta = abs(e_tm - e_lig)
    tau_coh, _ = calc_quantum_coherence_and_transfer_prob(delta, t_dp)

    gamma_deph = 1.0 / max(tau_deph_fs, 1.0)
    gamma_relax = 1.0 / max(tau_relax_fs, 1.0)

    H = np.array([[e_lig, t_dp], [t_dp, e_tm]], dtype=np.complex128)
    L_deph = np.sqrt(gamma_deph / 2.0) * np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)

    if e_tm < e_lig:
        L_relax = np.sqrt(gamma_relax) * np.array([[0.0, 0.0], [1.0, 0.0]], dtype=np.complex128)
        rho0_vec = np.array([1.0, 0.0, 0.0, 0.0], dtype=np.complex128)
        high_idx = 0
    else:
        L_relax = np.sqrt(gamma_relax) * np.array([[0.0, 1.0], [0.0, 0.0]], dtype=np.complex128)
        rho0_vec = np.array([0.0, 0.0, 0.0, 1.0], dtype=np.complex128)
        high_idx = 3

    # 构建 4x4 刘维尔超算符生成元
    I2 = np.eye(2, dtype=np.complex128)
    M = -1j * (np.kron(H, I2) - np.kron(I2, H.T)) / hbar

    for L in [L_deph, L_relax]:
        L_dag_L = L.conj().T @ L
        M += np.kron(L, L.conj()) - 0.5 * (np.kron(L_dag_L, I2) + np.kron(I2, L_dag_L.T))

    times = np.linspace(0.0, t_max_fs, steps)
    p_high = []
    for t in times:
        rho_t = expm(M * t) @ rho0_vec
        p_high.append(rho_t[high_idx].real)
    p_high = np.array(p_high)

    p_inf = float(p_high[-1])
    target = p_inf + (1.0 - p_inf) * np.exp(-1.0)
    idx = np.where(p_high <= target)[0]
    tau_rel = float(times[idx[0]]) if len(idx) > 0 else float(tau_coh * 1.5)

    return tau_coh, tau_rel, p_inf


def extract_hopping_for_spin(basis_labels, H_mat, target_pairs, coord_lookup, lattice, pair_rcuts, global_to_local_map):
    atom_indices = {}
    for idx, b in enumerate(basis_labels):
        atom_tag = normalize_atom_tag(b.split('_')[0])
        if atom_tag not in atom_indices:
            atom_indices[atom_tag] = []
        atom_indices[atom_tag].append((idx, b))

    results = {}
    for tm_elem, lig_elem in target_pairs:
        r_cut = pair_rcuts.get((tm_elem, lig_elem), 2.4)
        # 大小写不敏感匹配：POSCAR 里元素是标准大小写，但用户可能输入小写
        tm_atoms = [a for a in atom_indices if a.rstrip('0123456789').lower() == tm_elem.lower()]
        lig_atoms = [a for a in atom_indices if a.rstrip('0123456789').lower() == lig_elem.lower()]

        for tm in tm_atoms:
            for lig in lig_atoms:
                coord_tm = coord_lookup.get(tm)
                coord_lig = coord_lookup.get(lig)
                if coord_tm is None or coord_lig is None or lattice is None:
                    continue

                real_r = pbc_distance(coord_tm, coord_lig, lattice)
                if real_r > r_cut:
                    continue

                sub_hops = []
                for tm_col, tm_name in atom_indices[tm]:
                    tm_sym = classify_tm_orbital(tm_name)
                    if tm_sym is None:
                        continue
                    for lig_col, lig_name in atom_indices[lig]:
                        if not is_valid_ligand_orbital(lig_name):
                            continue
                        t_val = abs(H_mat[tm_col, lig_col])
                        if t_val > 0.05:
                            sub_hops.append({
                                'tm_orb': tm_name, 'lig_orb': lig_name, 't': t_val,
                                'sym': tm_sym, 'e_tm': H_mat[tm_col, tm_col], 'e_lig': H_mat[lig_col, lig_col]
                            })

                if not sub_hops:
                    continue

                sub_hops.sort(key=lambda x: x['t'], reverse=True)
                top = sub_hops[0]
                sigma_hops = [h['t'] for h in sub_hops if h['sym'] == 'eg_sigma']
                pi_hops = [h['t'] for h in sub_hops if h['sym'] == 't2g_pi']
                t_sigma = max(sigma_hops) if sigma_hops else 0.0
                t_pi = max(pi_hops) if pi_hops else 0.0

                pair_key = f"{tm}-{lig}"
                local_tm = global_to_local_map.get(tm, tm)
                local_lig = global_to_local_map.get(lig, lig)
                local_pair = f"{local_tm}-{local_lig}"
                delta = abs(top['e_tm'] - top['e_lig'])

                tau_coh, p_max = calc_quantum_coherence_and_transfer_prob(delta, top['t'])
                alpha, alpha_str = hybridization_mixing_coefficient(top['t'], delta)
                # α² 必须与上面的 α 自洽：α = t/√(t²+(Δ/2)²)，故 α² = t²/(t²+Δ²/4)。
                # 旧实现写成 t²/Δ²，与旁边打印的 α 列互相矛盾。
                alpha_sq = alpha ** 2

                results[pair_key] = {
                    'pair': pair_key, 'local_pair': local_pair, 'r_dist': real_r,
                    't_max': top['t'], 'top_tm_orb': top['tm_orb'], 'top_lig_orb': top['lig_orb'],
                    'e_tm': top['e_tm'], 'e_lig': top['e_lig'], 'delta': delta,
                    'tau_coh': tau_coh, 'p_max': p_max,
                    'alpha': alpha, 'alpha_str': alpha_str, 'alpha_sq': alpha_sq,
                    't_sigma_max': t_sigma, 't_pi_max': t_pi,
                    'strong_covalent': (top['t'] > 0.5 * max(delta, 0.1))
                }
    return results


def write_single_spin_reports(results, spin_tag, cwd="."):
    cwd_p = Path(cwd)
    hop_f = cwd_p / f"RSH_HOPPING_SPIN_{spin_tag}.txt"
    dyn_f = cwd_p / f"RSH_DYNAMICS_SPIN_{spin_tag}.txt"

    with open(hop_f, 'w', encoding='utf-8') as f:
        f.write("=" * 175 + "\n")
        f.write(f"          LOBSTER REAL-SPACE HAMILTONIAN p-d HOPPING REPORT (SPIN: {spin_tag})\n")
        f.write("=" * 175 + "\n")
        f.write(f"{'Local Pair':^13} | {'Global Pair':^13} | {'R':^6} | {'t_max':^8} | {'t_σ':^8} | {'t_π':^8} | "
                f"{'Δ_CT':^8} | {'α':^7} | {'α²':^8} | {'Hybridization':^18} | {'TM Orb':^16} | {'Lig Orb':^16} | {'Note':^12}\n")
        f.write("-" * 175 + "\n")
        for r in results.values():
            note = "Strong Cov!" if r.get('strong_covalent') else ""
            f.write(f"{r['local_pair']:^13} | {r['pair']:^13} | {r['r_dist']:^6.3f} | {r['t_max']:^8.3f} | "
                    f"{r['t_sigma_max']:^8.3f} | {r['t_pi_max']:^8.3f} | {r['delta']:^8.3f} | {r['alpha']:^7.3f} | "
                    f"{r['alpha_sq']:^8.3f} | {r['alpha_str']:^18} | {r['top_tm_orb']:^16} | {r['top_lig_orb']:^16} | {note:^12}\n")
        f.write("=" * 175 + "\n")

    with open(dyn_f, 'w', encoding='utf-8') as f:
        f.write("=" * 155 + "\n")
        f.write(f"          ILLUSTRATIVE TWO-LEVEL DYNAMICS (SPIN: {spin_tag})\n")
        f.write("=" * 155 + "\n")
        f.write(f"{'Local Pair':^13} | {'t_dp':^8} | {'Δ':^8} | {'P_max%':^8} | {'τ_coh':^9} | {'τ_rel':^9} | {'Regime':^16}\n")
        f.write("-" * 155 + "\n")
        for r in results.values():
            tau_coh, tau_rel, _ = simulate_lindblad_dissipative_fast(r['e_lig'], r['e_tm'], r['t_max'])
            regime = "Ultrafast" if tau_rel < 5 else ("Intermediate" if tau_rel < 25 else "Bottleneck")
            f.write(f"{r['local_pair']:^13} | {r['t_max']:^8.3f} | {r['delta']:^8.3f} | {r['p_max']*100:^8.1f} | "
                    f"{tau_coh:^9.2f} | {tau_rel:^9.2f} | {regime:^16}\n")
        f.write("=" * 155 + "\n")
        f.write(" WARNING: Two-level dynamics times are purely illustrative and rely on phenomenological bath times.\n")
        f.write("=" * 155 + "\n")

    return hop_f, dyn_f


def write_comprehensive_report(comp_results, u_eff, cwd="."):
    out_f = Path(cwd) / "RSH_COMPREHENSIVE_REPORT.txt"
    with open(out_f, 'w', encoding='utf-8') as f:
        f.write("=" * 215 + "\n")
        f.write("                    REAL-SPACE HAMILTONIAN COMPREHENSIVE ANALYSIS REPORT\n")
        f.write(f" Reference U_eff = {u_eff:.2f} eV (Evaluated for reference ZSA classification)\n")
        f.write("=" * 215 + "\n")
        f.write(f"{'Local Pair':^13} | {'R':^6} | {'t_avg':^8} | {'Δ_CT':^8} | {'α':^7} | {'α²':^8} | "
                f"{'P_max%':^8} | {'dd_CT':^8} | {'τ_coh':^8} | {'ZSA_ref':^12} | {'Redox Center':^16} | {'Regime':^14}\n")
        f.write("-" * 215 + "\n")
        for r in comp_results:
            f.write(f"{r['local_pair']:^13} | {r['r_dist']:^6.3f} | {r['t_avg']:^8.3f} | {r['delta_avg']:^8.3f} | "
                    f"{r['alpha']:^7.3f} | {r['alpha_sq']:^8.3f} | {r['p_max']*100:^8.1f} | {r['delta_delta_ct']:^8.3f} | "
                    f"{r['tau_coh']:^8.2f} | {r['zsa_state']:^12} | {r['redox_center']:^16} | {r['regime']:^14}\n")
        f.write("=" * 215 + "\n")
        f.write(" [THEORETICAL MODEL LIMITATIONS]\n")
        f.write("  1. α = t / sqrt(t²+(Δ/2)²)  — Normalized two-level hybridization mixing parameter (0 to 1).\n")
        f.write("  2. ZSA_ref               — Reference only; assumes correlated insulating state (no band gap verified).\n")
        f.write("  3. Dynamics              — Two-level illustrative estimates with phenomenological phonon dephasing.\n")
        f.write("=" * 215 + "\n")
    return out_f


def run_rsh_workflow(args=None):
    # 顶层 scipy 依赖缺失时给出友好提示，而不是裸 ModuleNotFoundError 栈
    if not SCIPY_AVAILABLE:
        print("[-] 核心依赖缺失: rsh 模块需要 scipy (from scipy.linalg import expm)。")
        print("    请在当前 Python 环境中执行: pip install scipy")
        return
    base_dir = Path(".")
    ham_file = locate_hamiltonian_file(base_dir)

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW RSH: LOBSTER 实空间哈密顿矩阵元与量子动力学分析")
    print("=" * 90)

    if not ham_file:
        print("[-] 错误: 未找到 RealSpaceHamiltonians.lobster！")
        return

    poscar_f = base_dir / "POSCAR"
    incar_f = base_dir / "INCAR"
    lattice, _, coord_lookup, global_to_local = parse_poscar_full(poscar_f) if poscar_f.exists() else (None, None, None, None)
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f) if incar_f.exists() and poscar_f.exists() else {}

    basis_labels, spin_blocks = parse_real_space_hamiltonian(ham_file)
    if not spin_blocks:
        print("[-] 哈密顿矩阵解析失败！")
        return

    elements_in_basis = sorted(set(re.sub(r'\d+', '', b.split('_')[0]) for b in basis_labels))
    print(f"\n[+] 基组包含元素: {', '.join(elements_in_basis)}")

    raw_tm = input("\n[?] 目标成键配对 (例如 'Fe-C, Co-N'): ").strip()
    pairs = re.findall(r'([A-Za-z]+)[\-:=_]([A-Za-z]+)', raw_tm)
    if not pairs:
        print("[-] 无有效配对输入。")
        return

    auto_u = 0.0
    for t, _ in pairs:
        matched = next((k for k in elements_in_basis if k.lower() == t.lower()), None)
        if matched and matched in hubbard_info:
            auto_u = max(auto_u, hubbard_info[matched]['LDAUU'])
    default_u = auto_u if auto_u > 0 else 4.0

    pair_rcuts = {}
    for t, l in pairs:
        r_in = input(f"  [?] {t}-{l} 的 R_cut (Å, 回车默认 2.4): ").strip()
        pair_rcuts[(t, l)] = float(r_in) if r_in else 2.4

    u_in = input(f"  [?] ZSA 参考 U_eff (eV, 直接回车采用 {default_u:.2f}): ").strip()
    u_eff = float(u_in) if u_in else default_u

    res_up = extract_hopping_for_spin(basis_labels, spin_blocks[1]['H'], pairs,
                                      coord_lookup, lattice, pair_rcuts, global_to_local)
    write_single_spin_reports(res_up, "UP", cwd=base_dir)

    has_dw = 2 in spin_blocks
    res_dw = {}
    if has_dw:
        res_dw = extract_hopping_for_spin(basis_labels, spin_blocks[2]['H'], pairs,
                                          coord_lookup, lattice, pair_rcuts, global_to_local)
        write_single_spin_reports(res_dw, "DW", cwd=base_dir)

    all_pairs = sorted(set(list(res_up) + list(res_dw)))
    comp = []
    for p in all_pairs:
        up = res_up.get(p)
        dw = res_dw.get(p) if has_dw else None
        t_up = up['t_max'] if up else 0.0
        t_dw = dw['t_max'] if dw else t_up
        t_avg = (t_up + t_dw) / 2.0
        delta_up = up['delta'] if up else 0.0
        delta_dw = dw['delta'] if dw else delta_up
        delta_avg = (delta_up + delta_dw) / 2.0
        dd_ct = (delta_dw - delta_up) if has_dw else 0.0

        alpha, _ = hybridization_mixing_coefficient(t_avg, delta_avg)
        alpha_sq = alpha ** 2
        tau_coh, p_max = calc_quantum_coherence_and_transfer_prob(delta_avg, t_avg)

        zsa = "CT-ref" if delta_avg < u_eff else "MH-ref"
        # 只对实际存在的自旋通道求平均：旧实现在只有 dw 时会把占位 0 也平均进去，
        # 结果恰好折半（当前仅用于 redox 比较，但数值本身是错的）。
        e_tm_samples = [r['e_tm'] for r in (up, dw) if r]
        e_lig_samples = [r['e_lig'] for r in (up, dw) if r]
        e_tm = sum(e_tm_samples) / len(e_tm_samples) if e_tm_samples else 0.0
        e_lig = sum(e_lig_samples) / len(e_lig_samples) if e_lig_samples else 0.0
        redox = "TM-3d Favored" if e_tm >= e_lig else "Ligand-Anionic"
        gamma = t_avg / delta_avg if delta_avg > 1e-4 else 99.0
        regime = "Strong Covalent" if gamma >= 1.0 else ("Intermediate" if gamma >= 0.5 else "Localized")

        r_dist = up['r_dist'] if up else (dw['r_dist'] if dw else 2.1)
        local_pair = up['local_pair'] if up else (dw['local_pair'] if dw else p)

        comp.append({
            'local_pair': local_pair, 'pair': p, 'r_dist': r_dist,
            't_avg': t_avg, 'delta_avg': delta_avg, 'alpha': alpha, 'alpha_sq': alpha_sq,
            'p_max': p_max, 'delta_delta_ct': dd_ct, 'tau_coh': tau_coh,
            'zsa_state': zsa, 'redox_center': redox, 'regime': regime
        })

    if not comp:
        print("\n" + "=" * 90)
        print("[-] 未找到任何满足条件的 TM-配体 p-d 成对跳跃，未生成综合报告。")
        print("    请检查: R_cut 是否偏小 / 元素符号与 POSCAR 是否一致 / LOBSTER 基组标签是否被识别。")
        print("=" * 90)
        return

    comp_report = write_comprehensive_report(comp, u_eff, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 动力学分析完成！报告已导出:")
    print(f"    • {comp_report.resolve()}")
    print("=" * 90)

    print("\n📋 【综合预览】")
    print(f"{'Local Pair':^13} | {'t_avg':^8} | {'Δ_CT':^8} | {'α':^7} | {'P_max%':^8} | {'ZSA_ref':^10} | {'Regime':^14}")
    print("-" * 80)
    for r in comp[:8]:
        print(f"{r['local_pair']:^13} | {r['t_avg']:^8.3f} | {r['delta_avg']:^8.3f} | {r['alpha']:^7.3f} | "
              f"{r['p_max']*100:^8.1f} | {r['zsa_state']:^10} | {r['regime']:^14}")
    print("-" * 80 + "\n")


if __name__ == "__main__":
    run_rsh_workflow(sys.argv[1:])