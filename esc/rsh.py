# -*- coding: utf-8 -*-
"""
VASPFLOW RSH: LOBSTER 实空间哈密顿矩阵元分析
增强版：
1. Lindblad 弛豫方向根据能量高低动态决定
2. 引入更直观的杂化混合系数 α
3. ZSA 降级为参考信息并强制警告
4. 明确两能级近似与现象学时间的局限性
5. 基组标签匹配增强
"""

import os
import sys
import re
import numpy as np
from pathlib import Path
from scipy.integrate import solve_ivp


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


def classify_tm_orbital(orb_name):
    orb_clean = orb_name.lower().replace('_', '').replace('^', '')
    if 'd' not in orb_clean:
        return None
    if any(k in orb_clean for k in ['z2', 'z^2', 'x2-y2', 'x2y2', 'x^2-y^2']):
        return 'eg_sigma'
    elif any(k in orb_clean for k in ['xy', 'yz', 'xz']):
        return 't2g_pi'
    return 'd_other'


def is_valid_ligand_orbital(orb_name):
    orb_clean = orb_name.lower().replace('_', '')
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
    hbar = 0.6582119514  # eV·fs
    omega_sq = delta_ct**2 + 4.0 * t_dp**2
    if omega_sq < 1e-8:
        return 0.0, 0.0
    omega_eff = np.sqrt(omega_sq)
    tau_coh = (np.pi * hbar) / omega_eff
    p_max = (4.0 * t_dp**2) / omega_sq
    return tau_coh, p_max


def hybridization_mixing_coefficient(t, delta):
    """更直观的两能级杂化混合系数 α = t / sqrt(t² + (Δ/2)²)"""
    t = abs(t)
    delta = abs(delta)
    denom = np.sqrt(t**2 + (delta / 2.0)**2)
    if denom < 1e-8:
        alpha = 1.0 if t > 0 else 0.0
    else:
        alpha = t / denom
    if alpha > 0.70:
        strength = "Strongly hybridized"
    elif alpha > 0.40:
        strength = "Moderately hybridized"
    else:
        strength = "Weakly hybridized"
    return float(alpha), strength


def simulate_coherent_dynamics(e_lig, e_tm, t_dp, t_max_fs=25.0, steps=500):
    hbar = 0.6582119514
    H = np.array([[e_lig, t_dp], [t_dp, e_tm]], dtype=np.complex128)
    time_array = np.linspace(0.0, t_max_fs, steps)
    p_metal = []
    psi0 = np.array([1.0, 0.0], dtype=np.complex128)
    evals, evecs = np.linalg.eigh(H)
    for t in time_array:
        U = evecs @ np.diag(np.exp(-1j * evals * t / hbar)) @ evecs.conj().T
        psi = U @ psi0
        p_metal.append(abs(psi[1])**2)
    p_metal = np.array(p_metal)
    peak_idx = np.argmax(p_metal)
    return float(time_array[peak_idx]) if peak_idx > 0 else 0.0, float(p_metal[peak_idx])


def simulate_lindblad_dissipative_dynamics(e_lig, e_tm, t_dp, tau_deph_fs=15.0, tau_relax_fs=50.0,
                                           t_max_fs=60.0, steps=150):
    """Lindblad 演化；弛豫方向根据能量高低自动决定（流向低能态）"""
    hbar = 0.6582119514
    delta = abs(e_tm - e_lig)
    tau_coh, _ = calc_quantum_coherence_and_transfer_prob(delta, t_dp)

    gamma_deph = 1.0 / max(tau_deph_fs, 1.0)
    gamma_relax = 1.0 / max(tau_relax_fs, 1.0)

    H = np.array([[e_lig, t_dp], [t_dp, e_tm]], dtype=np.complex128)
    L_deph = np.sqrt(gamma_deph / 2.0) * np.array([[1.0, 0.0], [0.0, -1.0]], dtype=np.complex128)

    # 动态决定弛豫方向
    if e_tm < e_lig:
        L_relax = np.sqrt(gamma_relax) * np.array([[0.0, 0.0], [1.0, 0.0]], dtype=np.complex128)  # Lig → TM
        y0 = [1.0, 0.0, 0.0, 0.0]
        high_idx = 0
    else:
        L_relax = np.sqrt(gamma_relax) * np.array([[0.0, 1.0], [0.0, 0.0]], dtype=np.complex128)  # TM → Lig
        y0 = [0.0, 0.0, 0.0, 1.0]
        high_idx = 3

    L_ops = [L_deph, L_relax]
    L_dag_L = [L.conj().T @ L for L in L_ops]

    def rhs(t, y):
        r11, r12r, r12i, r22 = y
        rho = np.array([[r11, r12r + 1j*r12i], [r12r - 1j*r12i, r22]], dtype=np.complex128)
        comm = -1j * (H @ rho - rho @ H) / hbar
        diss = np.zeros((2, 2), dtype=np.complex128)
        for L, LdL in zip(L_ops, L_dag_L):
            diss += L @ rho @ L.conj().T - 0.5 * (LdL @ rho + rho @ LdL)
        dr = comm + diss
        return [dr[0,0].real, dr[0,1].real, dr[0,1].imag, dr[1,1].real]

    t_eval = np.linspace(0.0, t_max_fs, steps)
    sol = solve_ivp(rhs, [0, t_max_fs], y0, t_eval=t_eval, method='RK45', rtol=1e-4, atol=1e-5)
    p_high = sol.y[high_idx]
    p_inf = float(p_high[-1])
    target = p_inf + (1.0 - p_inf) * np.exp(-1.0)
    idx = np.where(p_high <= target)[0]
    tau_rel = float(t_eval[idx[0]]) if len(idx) > 0 else float(tau_coh * 1.5)
    return tau_coh, tau_rel, p_inf


def extract_hopping_for_spin(basis_labels, H_mat, target_pairs, coord_lookup, lattice,
                             pair_rcuts, global_to_local_map):
    atom_indices = {}
    for idx, b in enumerate(basis_labels):
        atom_tag = normalize_atom_tag(b.split('_')[0])
        if atom_tag not in atom_indices:
            atom_indices[atom_tag] = []
        atom_indices[atom_tag].append((idx, b))

    results = {}
    unmatched = set()

    for tm_elem, lig_elem in target_pairs:
        r_cut = pair_rcuts.get((tm_elem, lig_elem), 2.4)
        tm_atoms = [a for a in atom_indices if a.rstrip('0123456789') == tm_elem]
        lig_atoms = [a for a in atom_indices if a.rstrip('0123456789') == lig_elem]

        for tm in tm_atoms:
            for lig in lig_atoms:
                coord_tm = coord_lig = None
                for key in [tm, normalize_atom_tag(tm), tm.replace('_', '')]:
                    if key in coord_lookup:
                        coord_tm = coord_lookup[key]
                        break
                for key in [lig, normalize_atom_tag(lig), lig.replace('_', '')]:
                    if key in coord_lookup:
                        coord_lig = coord_lookup[key]
                        break
                if coord_tm is None or coord_lig is None or lattice is None:
                    unmatched.add(tm)
                    unmatched.add(lig)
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
                                'sym': tm_sym, 'e_tm': H_mat[tm_col, tm_col],
                                'e_lig': H_mat[lig_col, lig_col]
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
                local_tm = global_to_local_map.get(tm, global_to_local_map.get(normalize_atom_tag(tm), tm))
                local_lig = global_to_local_map.get(lig, global_to_local_map.get(normalize_atom_tag(lig), lig))
                local_pair = f"{local_tm}-{local_lig}"
                delta = abs(top['e_tm'] - top['e_lig'])

                tau_coh, p_max = calc_quantum_coherence_and_transfer_prob(delta, top['t'])
                alpha, alpha_str = hybridization_mixing_coefficient(top['t'], delta)
                alpha_sq = (top['t']**2) / max(delta**2, 1e-4)
                strong_cov = (top['t'] > 0.5 * max(delta, 0.1))

                results[pair_key] = {
                    'pair': pair_key, 'local_pair': local_pair,
                    'tm_atom': tm, 'lig_atom': lig, 'r_dist': real_r,
                    't_max': top['t'], 'top_tm_orb': top['tm_orb'], 'top_lig_orb': top['lig_orb'],
                    'e_tm': top['e_tm'], 'e_lig': top['e_lig'], 'delta': delta,
                    'tau_coh': tau_coh, 'p_max': p_max,
                    'alpha': alpha, 'alpha_str': alpha_str, 'alpha_sq': alpha_sq,
                    't_sigma_max': t_sigma, 't_pi_max': t_pi,
                    'strong_covalent': strong_cov
                }

    if unmatched:
        print(f"  [!] 警告: 部分原子标签未匹配到 POSCAR 坐标: {sorted(list(unmatched))[:8]}...")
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
        f.write(" α = t / sqrt(t² + (Δ/2)²)  (mixing coefficient, 0~1)\n")
        f.write(" 'Strong Cov!' : |t| ≳ Δ/2 → two-level approximation becomes questionable\n")
        f.write("=" * 175 + "\n")

    with open(dyn_f, 'w', encoding='utf-8') as f:
        f.write("=" * 155 + "\n")
        f.write(f"          ILLUSTRATIVE TWO-LEVEL DYNAMICS (SPIN: {spin_tag})\n")
        f.write("=" * 155 + "\n")
        f.write(f"{'Local Pair':^13} | {'t_dp':^8} | {'Δ':^8} | {'P_max%':^8} | {'τ_coh':^9} | {'τ_tot':^9} | "
                f"{'τ_rel':^9} | {'Regime':^16}\n")
        f.write("-" * 155 + "\n")
        for r in results.values():
            tau_coh, tau_rel, _ = simulate_lindblad_dissipative_dynamics(r['e_lig'], r['e_tm'], r['t_max'])
            tau_tot, _ = simulate_coherent_dynamics(r['e_lig'], r['e_tm'], r['t_max'])
            regime = "Ultrafast" if tau_rel < 5 else ("Intermediate" if tau_rel < 25 else "Bottleneck")
            f.write(f"{r['local_pair']:^13} | {r['t_max']:^8.3f} | {r['delta']:^8.3f} | {r['p_max']*100:^8.1f} | "
                    f"{tau_coh:^9.2f} | {tau_tot:^9.2f} | {tau_rel:^9.2f} | {regime:^16}\n")
        f.write("=" * 155 + "\n")
        f.write(" WARNING: All times are illustrative two-level estimates.\n")
        f.write("          τ_deph / τ_relax are phenomenological user inputs, NOT first-principles.\n")
        f.write("          Real systems have multi-orbital continuum and stronger decoherence.\n")
        f.write("=" * 155 + "\n")

    return hop_f, dyn_f


def write_comprehensive_report(comp_results, u_eff, cwd="."):
    out_f = Path(cwd) / "RSH_COMPREHENSIVE_REPORT.txt"
    with open(out_f, 'w', encoding='utf-8') as f:
        f.write("=" * 220 + "\n")
        f.write("                    REAL-SPACE HAMILTONIAN COMPREHENSIVE ANALYSIS REPORT\n")
        f.write(f" U_eff = {u_eff:.2f} eV (only for reference ZSA classification)\n")
        f.write("=" * 220 + "\n")
        f.write(f"{'Local Pair':^13} | {'R':^6} | {'t_avg':^8} | {'Δ_CT':^8} | {'α':^7} | {'α²':^8} | "
                f"{'P_max%':^8} | {'dd_CT':^8} | {'τ_coh':^8} | {'ZSA_ref':^12} | {'Redox':^14} | {'Regime':^14}\n")
        f.write("-" * 220 + "\n")
        for r in comp_results:
            f.write(f"{r['local_pair']:^13} | {r['r_dist']:^6.3f} | {r['t_avg']:^8.3f} | {r['delta_avg']:^8.3f} | "
                    f"{r['alpha']:^7.3f} | {r['alpha_sq']:^8.3f} | {r['p_max']*100:^8.1f} | {r['delta_delta_ct']:^8.3f} | "
                    f"{r['tau_coh']:^8.2f} | {r['zsa_state']:^12} | {r['redox_center']:^14} | {r['regime']:^14}\n")
        f.write("=" * 220 + "\n")
        f.write(" [KEY LIMITATIONS]\n")
        f.write("  1. α = t / sqrt(t²+(Δ/2)²)  — intuitive mixing coefficient (0 = ionic, →1 = fully mixed).\n")
        f.write("  2. ZSA_ref               — reference only. Requires insulating strong-correlation regime.\n")
        f.write("                             No band-gap verification is performed.\n")
        f.write("  3. Dynamics (τ_coh etc.) — pure two-level illustrative estimates with phenomenological times.\n")
        f.write("  4. Redox                 — simple on-site energy comparison, not actual hole distribution.\n")
        f.write("  5. When |t| ≳ Δ/2 the two-level formulas themselves lose quantitative validity.\n")
        f.write("=" * 220 + "\n")
    return out_f


def parse_target_pairs_input(raw_tm_in, raw_lig_in, elements_in_basis):
    cleaned = {e.lower(): e for e in elements_in_basis}
    pairs = []
    combined = re.findall(r'([A-Za-z]+)[\-:=_]([A-Za-z]+)', raw_tm_in)
    if combined:
        for m1, m2 in combined:
            c1, c2 = cleaned.get(m1.lower()), cleaned.get(m2.lower())
            if c1 and c2:
                pairs.append((c1, c2))
        return pairs
    tms = [cleaned[t.lower()] for t in re.split(r'[,;\s]+', raw_tm_in) if t.strip() and t.lower() in cleaned]
    ligs = [cleaned[l.lower()] for l in re.split(r'[,;\s]+', raw_lig_in) if l.strip() and l.lower() in cleaned]
    if len(tms) == len(ligs) and len(tms) > 1:
        pairs = list(zip(tms, ligs))
    else:
        pairs = [(t, l) for t in tms for l in ligs]
    return pairs


def run_rsh_workflow(args=None):
    base_dir = Path(".")
    ham_file = locate_hamiltonian_file(base_dir)

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW RSH: LOBSTER 实空间哈密顿分析（增强版）")
    print("    · 动态 Lindblad 方向  · 杂化系数 α  · ZSA 降级为参考  · 明确两能级局限")
    print("=" * 90)

    if not ham_file:
        print("[-] 未找到 RealSpaceHamiltonians.lobster！")
        return

    poscar_f = base_dir / "POSCAR"
    lattice, _, coord_lookup, global_to_local = parse_poscar_full(poscar_f) if poscar_f.exists() else (None, None, None, None)
    if coord_lookup is None:
        print("[-] 无法解析 POSCAR，无法进行距离截断！")
        return

    basis_labels, spin_blocks = parse_real_space_hamiltonian(ham_file)
    if not spin_blocks:
        print("[-] 哈密顿矩阵解析失败！")
        return

    elements_in_basis = sorted(set(re.sub(r'\d+', '', b.split('_')[0]) for b in basis_labels))
    print(f"\n[+] 基组元素: {', '.join(elements_in_basis)}")
    print("  输入范式: 'Fe-C, Co-N'  或  金属栏 'Fe,Co' + 配体栏 'C,N'")

    tm_in = input("\n  [?] 目标金属或成键对: ").strip()
    lig_in = ""
    if not any(s in tm_in for s in '-:=_'):
        lig_in = input("  [?] 配体元素: ").strip()

    target_pairs = parse_target_pairs_input(tm_in, lig_in, elements_in_basis)
    if not target_pairs:
        print("[-] 无有效配对。")
        return

    print("\n[√] 配置截断半径:")
    pair_rcuts = {}
    for t, l in target_pairs:
        r_in = input(f"  [?] {t}-{l} 的 R_cut (Å, 默认 2.4): ").strip()
        pair_rcuts[(t, l)] = float(r_in) if r_in else 2.4

    deph_in = input("\n  [?] τ_deph (fs, 默认 15): ").strip()
    tau_deph = float(deph_in) if deph_in and re.match(r'^\d+(\.\d+)?$', deph_in) else 15.0
    relax_in = input("  [?] τ_relax (fs, 默认 50): ").strip()
    tau_relax = float(relax_in) if relax_in and re.match(r'^\d+(\.\d+)?$', relax_in) else 50.0
    u_in = input("  [?] U_eff (eV, 仅作 ZSA 参考, 默认 4.0): ").strip()
    u_eff = float(u_in) if u_in and re.match(r'^\d+(\.\d+)?$', u_in) else 4.0

    print(f"  → τ_deph={tau_deph:.1f} fs | τ_relax={tau_relax:.1f} fs | U_eff={u_eff:.2f} eV")
    print("  ⚠️  动力学时间为两能级示意结果；ZSA 仅为参考。")

    # 提取
    res_up = extract_hopping_for_spin(basis_labels, spin_blocks[1]['H'], target_pairs,
                                      coord_lookup, lattice, pair_rcuts, global_to_local)
    write_single_spin_reports(res_up, "UP", cwd=base_dir)

    has_dw = 2 in spin_blocks
    res_dw = {}
    if has_dw:
        res_dw = extract_hopping_for_spin(basis_labels, spin_blocks[2]['H'], target_pairs,
                                          coord_lookup, lattice, pair_rcuts, global_to_local)
        write_single_spin_reports(res_dw, "DW", cwd=base_dir)

    all_pairs = sorted(set(list(res_up) + list(res_dw)))
    if not all_pairs:
        print("[-] 截断内未找到有效 p-d 相互作用，请检查 R_cut 或标签匹配。")
        return

    # 综合结果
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
        alpha_sq = (t_avg**2) / max(delta_avg**2, 1e-4)
        tau_coh, p_max = calc_quantum_coherence_and_transfer_prob(delta_avg, t_avg)

        zsa = "CT-ref" if delta_avg < u_eff else "MH-ref"
        e_tm = ((up['e_tm'] if up else 0) + (dw['e_tm'] if dw else (up['e_tm'] if up else 0))) / 2
        e_lig = ((up['e_lig'] if up else 0) + (dw['e_lig'] if dw else (up['e_lig'] if up else 0))) / 2
        redox = "TM-3d Dom." if e_tm >= e_lig else "Ligand-Anionic"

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

    comp_report = write_comprehensive_report(comp, u_eff, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 完成！报告已生成:")
    print(f"    • 跳跃积分 : RSH_HOPPING_SPIN_UP.txt" + (" / _DW.txt" if has_dw else ""))
    print(f"    • 动力学示意 : RSH_DYNAMICS_SPIN_*.txt")
    print(f"    • 综合报告 : {comp_report.resolve()}")
    print("=" * 90)

    print("\n📋 【综合预览】")
    print(f"{'Local Pair':^13} | {'t_avg':^8} | {'Δ_CT':^8} | {'α':^7} | {'P_max%':^8} | {'ZSA_ref':^10} | {'Regime':^14}")
    print("-" * 90)
    for r in comp[:8]:
        print(f"{r['local_pair']:^13} | {r['t_avg']:^8.3f} | {r['delta_avg']:^8.3f} | {r['alpha']:^7.3f} | "
              f"{r['p_max']*100:^8.1f} | {r['zsa_state']:^10} | {r['regime']:^14}")
    if len(comp) > 8:
        print(f"{'...':^90} (共 {len(comp)} 对)")
    print("-" * 90)
    print("注：α 为杂化混合系数；ZSA_ref 与动力学时间仅为参考/示意。\n")


if __name__ == "__main__":
    run_rsh_workflow(sys.argv[1:])