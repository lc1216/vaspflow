# -*- coding: utf-8 -*-
"""
VASPFLOW CFS: 过渡金属局域八面体晶体场分裂能 (10Dq) 与稳定化能 (CFSE) 分析引擎
基于 LOBSTER 实空间在位哈密顿矩阵本征化驱动 (彻底消除八面体空间倾角伪影)
"""

import os
import sys
import re
import numpy as np
from pathlib import Path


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
            atom_map[el].append((current_idx, tag_local))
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
    # 从表头往下找第一条数据行（以原子序号开头），不再假定固定偏移 4 行：
    # 若 OUTCAR 表头没有空行，固定偏移会正好落在 "-----" 规则行上并立即 break，
    # 使所有磁矩静默变成 0.0。
    start_row = last_idx + 1
    while start_row < len(lines):
        _s = lines[start_row].strip()
        if _s and not _s.startswith("---") and _s.split()[0].isdigit():
            break
        start_row += 1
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


def locate_lobster_hamiltonian(cwd="."):
    candidates = [
        "RealSpaceHamiltonians.lobster",
        "realSpaceHamiltonians.lobster",
        "RealSpaceHamiltonian.lobster"
    ]
    p_cwd = Path(cwd)
    for c in candidates:
        target = p_cwd / c
        if target.exists() and target.stat().st_size > 0:
            return target
    return None


def parse_lobster_real_space_hamiltonian(file_path):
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
            basis_labels = re.split(r'\s+', header_line)[1:]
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


def get_tm_d_orbitals_from_basis(basis_labels):
    tm_atoms = {}
    for idx, b in enumerate(basis_labels):
        parts = b.split('_')
        atom_tag = parts[0]
        orb_name = "_".join(parts[1:])
        if any(d_mark in orb_name for d_mark in ['3d', '4d', '5d']):
            if atom_tag not in tm_atoms:
                tm_atoms[atom_tag] = []
            tm_atoms[atom_tag].append((idx, b))
    return tm_atoms


def compute_cfse_oh(n_d, state_str, ten_dq_oh, p_val):
    base_pairs = max(0, n_d - 5)
    if state_str == "Low-Spin":
        n_t2g = min(6, n_d)
        n_eg = max(0, n_d - 6)
    else:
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
    cfse = (-0.4 * n_t2g + 0.6 * n_eg) * ten_dq_oh + delta_npair * p_val
    cfse_per_d = cfse / float(n_d) if n_d > 0 else 0.0
    return cfse, cfse_per_d, n_t2g, n_eg


def suggest_initial_configuration(elem_symbol, mag, p_avg, ten_dq_oh):
    valence_electrons = {
        'Sc': 3, 'Ti': 4, 'V': 5, 'Cr': 6, 'Mn': 7,
        'Fe': 8, 'Co': 9, 'Ni': 10, 'Cu': 11, 'Zn': 12
    }
    unpaired = abs(mag)
    tot_val = valence_electrons.get(elem_symbol, 8)

    if elem_symbol == 'Fe':
        ox_state = 2 if unpaired < 1.0 or unpaired > 3.5 else 3
    elif elem_symbol == 'Co':
        ox_state = 2 if unpaired > 2.0 else 3
    else:
        ox_state = 2 if unpaired >= 2.0 else 3

    n_d_sugg = max(1, min(9, tot_val - ox_state))

    if ten_dq_oh > p_avg * 1.05 and unpaired < 1.6:
        state_sugg = "Low-Spin"
    else:
        state_sugg = "High-Spin"

    return n_d_sugg, state_sugg, ox_state


def generate_cfs_lobster_reports(results, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "CFS_LOBSTER_REPORT_TOTAL.txt"
    spin_rpt = cwd_path / "CFS_LOBSTER_REPORT_SPIN.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 182 + "\n")
        f.write("                 LOBSTER ON-SITE HAMILTONIAN INTRINSIC OCTAHEDRAL CRYSTAL FIELD SPLITTING (10Dq) & CFSE REPORT\n")
        f.write("=" * 182 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'t2g_mean(eV)':^13} | {'eg_mean(eV)':^13} | {'10Dq(Oh, eV)':^13} | {'P_avg(eV)':^10} | "
                f"{'Spin State':^11} | {'n_d':^5} | {'Oh-Config':^11} | {'CFSE(Oh)':^11} | {'CFSE/d':^9} | {'Mag(mu_B)':^10} | {'Config_Note':^16}\n")
        f.write("-" * 182 + "\n")

        for r in results:
            cfg_oh_str = f"t2g{r['n_t2g']} eg{r['n_eg']}"
            f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {r['t2g_up']:^13.4f} | {r['eg_up']:^13.4f} | {r['10Dq_Oh']:^13.4f} | {r['P_avg']:^10.4f} | "
                    f"{r['state_str']:^11} | {r['n_d']:^5d} | {cfg_oh_str:^11} | {r['cfse_oh']:^11.4f} | {r['cfse_oh_per_d']:^9.4f} | {r['mag']:^10.4f} | {r['config_note']:^16}\n")

        f.write("=" * 182 + "\n")
        f.write(" [PHYSICAL DESCRIPTORS & THEORETICAL METHODOLOGY]\n")
        f.write("  1. Intrinsic 10Dq(Oh)  : Evaluated from on-site 5x5 d-manifold block diagonalization in RealSpaceHamiltonians.lobster.\n")
        f.write("                           Completely eliminates spatial tilt and rotation artifacts of coordination polyhedra.\n")
        f.write("  2. CFSE(Oh) & CFSE/d   : Octahedral crystal field stabilization energy evaluated under user-confirmed spin configuration.\n")
        f.write("  3. Spin-Pairing P      : Average spin-pairing energy derived from exchange splitting across t2g and eg manifolds.\n")
        f.write("  4. Geometric Rigidity  : Purely focuses on octahedral coordination ground states without assuming unphysical Td inversion.\n")
        f.write("=" * 182 + "\n")

    with open(spin_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 182 + "\n")
        f.write("                      SPIN-RESOLVED LOBSTER ON-SITE MANIFOLD EIGENVALUES & LOCAL DISTORTION\n")
        f.write("=" * 182 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^5} | {'t2g_mean':^10} | {'eg_mean':^10} | {'10Dq_Oh':^10} | {'Delta_t2g':^10} | {'Delta_eg':^10} | {'Intrinsic d-Eigenvalues (eV)':^50}\n")
        f.write("-" * 182 + "\n")

        for r in results:
            ev1_str = ", ".join(f"{x:.3f}" for x in r['evals_up'])
            f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {'UP':^5} | {r['t2g_up']:^10.4f} | {r['eg_up']:^10.4f} | {r['10Dq_up']:^10.4f} | {r['spread_t2g_up']:^10.4f} | {r['spread_eg_up']:^10.4f} | {ev1_str:^50}\n")
            if r['evals_dw'] is not None:
                ev2_str = ", ".join(f"{x:.3f}" for x in r['evals_dw'])
                f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {'DW':^5} | {r['t2g_dw']:^10.4f} | {r['eg_dw']:^10.4f} | {r['10Dq_dw']:^10.4f} | {r['spread_t2g_dw']:^10.4f} | {r['spread_eg_dw']:^10.4f} | {ev2_str:^50}\n")
            f.write("-" * 182 + "\n")
        f.write("=" * 182 + "\n")
        f.write(" Note: Delta_t2g = eps3 - eps1, Delta_eg = eps5 - eps4. Quantifies intrinsic internal polyhedral distortion.\n")
        f.write("=" * 182 + "\n")

    return total_rpt, spin_rpt


def run_cfs_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW CFS: 局域八面体晶体场分裂能 (10Dq) 与稳定化能 (CFSE) 分析")
    print("    • 纯 LOBSTER 实空间在位哈密顿矩阵本征化驱动 (消去空间倾角伪影)")
    print("=" * 90)

    ham_file = locate_lobster_hamiltonian(base_dir)
    if not ham_file:
        print("\n" + "!" * 90)
        print("[-] 错误: 当前目录下未检测到 LOBSTER 计算完成的实空间哈密顿矩阵文件！")
        print("    未找到: RealSpaceHamiltonians.lobster (或 realSpaceHamiltonians.lobster)")
        print("    [说明] CFS 模块完全建立在 LOBSTER 严密的实空间哈密顿在位特征值对角化上，")
        print("           以彻底消除八面体几何倾斜造成的坐标混叠伪影。")
        print("    [建议] 请先执行 LOBSTER 计算生成哈密顿矩阵后，再运行本分析流程。程序退出。")
        print("!" * 90 + "\n")
        return

    poscar_f = base_dir / "POSCAR"
    outcar_f = base_dir / "OUTCAR"
    incar_f = base_dir / "INCAR"

    if not poscar_f.exists():
        print("[-] 错误: 当前目录下未检测到 POSCAR，无法进行元素与序号映射！")
        return

    elem_order, atom_map, tag_to_global = parse_poscar_full(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f) if outcar_f.exists() else {}
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f)

    if hubbard_info:
        print("[+] 成功从本地 INCAR 中检测到 DFT+U 参数:")
        for el, info in hubbard_info.items():
            if info['LDAUU'] > 0:
                print(f"    • {el:<4s}: U = {info['LDAUU']:.2f} eV (l = {info['LDAUL']})")

    print(f"\n[+] 正在载入并解析 LOBSTER 矩阵: {ham_file.name} ...")
    basis_labels, spin_blocks = parse_lobster_real_space_hamiltonian(ham_file)
    if not spin_blocks:
        print("[-] 错误: 哈密顿文件数据块解析失败！")
        return

    tm_orbitals_dict = get_tm_d_orbitals_from_basis(basis_labels)
    if not tm_orbitals_dict:
        print("[-] 错误: 未在基函数标签中检测到任何具有 d 轨道的过渡金属原子！")
        return

    available_metals = list(tm_orbitals_dict.keys())
    print(f"[+] 成功识别到哈密顿矩阵包含的过渡金属位点 ({len(available_metals)} 个):")
    print(f"    {', '.join(available_metals[:16])}" + ("..." if len(available_metals) > 16 else ""))

    raw_in = input("\n[?] 请输入待分析的目标过渡金属 (回车默认全部分析, 或输入元素如 'Fe' / 'Fe, Co'): ").strip()
    if raw_in:
        tokens = [x.strip().lower() for x in re.split(r'[,;\s]+', raw_in) if x.strip()]
        selected_atoms = [
            a for a in available_metals
            if any(a.lower().startswith(t) or a.lower() == t for t in tokens)
        ]
    else:
        selected_atoms = available_metals

    if not selected_atoms:
        print("[-] 未匹配到任何指定的金属原子，流程退出。")
        return

    print(f"[√] 锁定待分析金属位点共计: {len(selected_atoms)} 个")

    has_spin2 = (2 in spin_blocks)
    results = []

    print("\n" + "=" * 90)
    print(" 📋 逐位点在位本征求解与组态确认")
    print("=" * 90)

    for atom_tag in selected_atoms:
        orb_entries = tm_orbitals_dict[atom_tag]
        if len(orb_entries) != 5:
            print(f"  [!] 警告: 位点 {atom_tag} 的 d 轨道数量为 {len(orb_entries)} (!= 5)，跳过。")
            continue

        indices = [x[0] for x in orb_entries]

        # 1. 多数自旋通道 (Spin 1) 局域 5x5 子块对角化
        H1 = spin_blocks[1]['H'][np.ix_(indices, indices)]
        evals1, _ = np.linalg.eigh(H1)
        evals1 = np.sort(evals1)

        t2g_1 = float(np.mean(evals1[:3]))
        eg_1 = float(np.mean(evals1[3:]))
        ten_dq_1 = eg_1 - t2g_1
        spread_t2g_1 = float(evals1[2] - evals1[0])
        spread_eg_1 = float(evals1[4] - evals1[3])

        # 2. 少数自旋通道 (Spin 2) 局域对角化与自旋成对能 P 估计
        if has_spin2:
            H2 = spin_blocks[2]['H'][np.ix_(indices, indices)]
            evals2, _ = np.linalg.eigh(H2)
            evals2 = np.sort(evals2)
            t2g_2 = float(np.mean(evals2[:3]))
            eg_2 = float(np.mean(evals2[3:]))
            ten_dq_2 = eg_2 - t2g_2
            spread_t2g_2 = float(evals2[2] - evals2[0])
            spread_eg_2 = float(evals2[4] - evals2[3])

            p_t2g = t2g_2 - t2g_1
            p_eg = eg_2 - eg_1
            p_avg = (3.0 * p_t2g + 2.0 * p_eg) / 5.0
            ten_dq_oh = (ten_dq_1 + ten_dq_2) / 2.0
        else:
            t2g_2, eg_2, ten_dq_2, evals2 = t2g_1, eg_1, ten_dq_1, None
            spread_t2g_2, spread_eg_2 = spread_t2g_1, spread_eg_1
            p_avg = 0.0
            ten_dq_oh = ten_dq_1

        # 3. 稳健解析全局序号与对应局域磁矩
        m_elem = re.match(r'([A-Za-z]+)', atom_tag).group(1)
        if atom_tag in tag_to_global:
            g_num = tag_to_global[atom_tag]
        else:
            raw_digits = re.search(r'\d+', atom_tag)
            g_num = int(raw_digits.group()) if raw_digits else 1

        atom_mag = mag_moments.get(g_num, 0.0)

        # 4. 组态启发建议
        n_d_sugg, state_sugg, ox_guess = suggest_initial_configuration(m_elem, atom_mag, p_avg, ten_dq_oh)

        print(f"\n--- 位点 【{atom_tag}】 (Global #{g_num}) ---")
        print(f"  对角化能级: t2g(Oh) = {t2g_1:.3f} eV | eg(Oh) = {eg_1:.3f} eV")
        print(f"  局域 10Dq(Oh) = {ten_dq_oh:.3f} eV | P_avg ≈ {p_avg:.3f} eV | 局域磁矩 = {atom_mag:.3f} μB")
        print(f"  畸变极差: Δt2g = {spread_t2g_1:.3f} eV, Δeg = {spread_eg_1:.3f} eV")
        print(f"  初猜建议: n_d = {n_d_sugg} (~{m_elem}^{ox_guess}+), {state_sugg}")

        user_in = input("  [?] 接受建议？直接回车接受，或指定组态 'n_d,HS/LS' (例如 '6,LS' 或 '5,HS'): ").strip()
        if not user_in:
            n_d = n_d_sugg
            state_str = state_sugg
            config_note = "auto-suggested"
        else:
            try:
                parts = re.split(r'[,;\s]+', user_in)
                n_d = int(parts[0])
                if len(parts) > 1:
                    state_str = "High-Spin" if "H" in parts[1].upper() else "Low-Spin"
                else:
                    # 只给了电子数：沿用上方打印的建议自旋态，而不是静默判成低自旋
                    state_str = state_sugg
                config_note = "user-confirmed"
            except Exception:
                n_d, state_str = n_d_sugg, state_sugg
                config_note = "auto-suggested (fallback)"

        cfse_oh, cfse_oh_per_d, n_t2g, n_eg = compute_cfse_oh(n_d, state_str, ten_dq_oh, p_avg)

        print(f"  → 最终采纳: n_d={n_d}, {state_str} (Oh: t2g{n_t2g} eg{n_eg})")
        print(f"  → CFSE(Oh) = {cfse_oh:.3f} eV (CFSE/d = {cfse_oh_per_d:.3f} eV, {config_note})")

        results.append({
            'tag': atom_tag,
            'global_num': g_num,
            'mag': atom_mag,
            'evals_up': evals1,
            't2g_up': t2g_1,
            'eg_up': eg_1,
            '10Dq_up': ten_dq_1,
            'spread_t2g_up': spread_t2g_1,
            'spread_eg_up': spread_eg_1,
            'evals_dw': evals2,
            't2g_dw': t2g_2,
            'eg_dw': eg_2,
            '10Dq_dw': ten_dq_2,
            'spread_t2g_dw': spread_t2g_2,
            'spread_eg_dw': spread_eg_2,
            '10Dq_Oh': ten_dq_oh,
            'P_avg': p_avg,
            'n_d': n_d,
            'state_str': state_str,
            'n_t2g': n_t2g,
            'n_eg': n_eg,
            'cfse_oh': cfse_oh,
            'cfse_oh_per_d': cfse_oh_per_d,
            'config_note': config_note
        })

    rpt_tot, rpt_spin = generate_cfs_lobster_reports(results, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 分析大功告成！报告已导出至当前同级目录:")
    print(f"    • 八面体晶体场与稳定化能总览报告 : {rpt_tot.resolve()}")
    print(f"    • 自旋轨道本征能级与微观畸变明细 : {rpt_spin.resolve()}")
    print("=" * 90)

    print("\n📋 【计算结果预览 (本征消倾角 - 局域八面体晶体场稳定态)】:")
    print(f"{'Atom':^8} | {'Line#':^6} | {'10Dq_Oh':^10} | {'Spin':^10} | {'CFSE(Oh)':^11} | {'CFSE/d':^9} | {'Mag(mu_B)':^10}")
    print("-" * 75)
    for r in results[:12]:
        print(f"{r['tag']:^8} | {r['global_num']:^6d} | {r['10Dq_Oh']:^10.3f} | {r['state_str']:^10} | "
              f"{r['cfse_oh']:^11.3f} | {r['cfse_oh_per_d']:^9.3f} | {r['mag']:^10.3f}")
    if len(results) > 12:
        print(f"{'...':^75} (共 {len(results)} 个位点，完整明细详见 CFS_LOBSTER_REPORT_TOTAL.txt)")
    print("-" * 75 + "\n")


if __name__ == "__main__":
    run_cfs_workflow(sys.argv[1:])