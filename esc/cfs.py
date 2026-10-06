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

from .pdos_common import read_poscar_full, read_poscar_elements


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    elements, _ = read_poscar_elements(poscar_p)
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


def d_orbital_character(label):
    """把 LOBSTER 基组标签映射到局域 d 轨道特征：'eg' / 't2g' / None。

    标签形如 `Fe1_3d_z2`：先剥掉原子标签再判定，否则元素符号里的字母会污染结果。
    """
    text = str(label)
    text = text.split('_', 1)[1] if '_' in text else text
    clean = text.lower().replace('_', '').replace('^', '')
    if 'd' not in clean:
        return None
    if any(k in clean for k in ('z2', 'x2-y2', 'x2y2')):
        return 'eg'
    if any(k in clean for k in ('xy', 'yz', 'xz')):
        return 't2g'
    return None


def assign_manifolds(H5, parts):
    """对角化 5x5 局域 d 子块，并按**轨道特征**把本征态归入 eg / t2g。

    旧实现是 `np.sort(evals)` 之后取"前 3 个当 t2g、后 2 个当 eg"——那只在近八面体
    场里成立。四面体场中 e 在 t2 之下，固定顺序会把两个流形整体互换，10Dq 甚至反号；
    强畸变时同样错位。这里改用本征向量在各 d 轨道上的投影权重，用**特征加权重心**
    给出两个流形的平均能量：未混合时它严格退化为原来的"3 个 / 2 个求平均"，
    混合时仍然是良定义的，并额外给出混合程度供判断这条 10Dq 是否还有意义。

    返回 dict（evals / eg_mean / t2g_mean / dq / spread_* / majority_eg /
    n_eg_states / min_purity / swapped / character_ok）。
    """
    evals, vecs = np.linalg.eigh(H5)
    order = np.argsort(evals)
    evals, vecs = evals[order], vecs[:, order]
    # 注意 np.linalg.eigh 的**列**才是本征矢量（分量按原始 d 轨道基组展开）。
    # 转置后 行=本征态、列=基组轨道，才是下面要的权重布局；弄成行会与本征值错配
    # （对角阵时 eigh 会返回一个置换矩阵，错配会被放大成完全错误的分组）。
    weights = np.abs(vecs.T) ** 2

    chars = [d_orbital_character(p) for p in parts]
    is_eg_basis = np.array([c == 'eg' for c in chars], dtype=bool)
    # 5 个 d 轨道里 eg 必须恰好是 2 个（t2g 3 个）；否则说明标签没认对，退回能量顺序
    character_ok = (int(is_eg_basis.sum()) == 2)

    if character_ok:
        w_eg = weights[:, is_eg_basis].sum(axis=1)
        w_t2g = weights[:, ~is_eg_basis].sum(axis=1)
        eg_mean = float((w_eg * evals).sum() / w_eg.sum()) if w_eg.sum() > 1e-9 else None
        t2g_mean = float((w_t2g * evals).sum() / w_t2g.sum()) if w_t2g.sum() > 1e-9 else None
        majority_eg = w_eg >= w_t2g
        purity = np.where(majority_eg, w_eg, w_t2g)
    else:
        # 标签认不出来：退回能量顺序（旧行为），并如实标注
        w_eg = w_t2g = None
        t2g_mean = float(np.mean(evals[:3]))
        eg_mean = float(np.mean(evals[3:]))
        majority_eg = np.array([False, False, False, True, True])
        purity = np.ones(len(evals))

    eg_ev = evals[majority_eg]
    t2g_ev = evals[~majority_eg]
    return {
        'evals': evals,
        'parts': list(parts),
        'character_ok': character_ok,
        'eg_mean': eg_mean,
        't2g_mean': t2g_mean,
        'dq': (eg_mean - t2g_mean) if (eg_mean is not None and t2g_mean is not None) else 0.0,
        'spread_eg': float(eg_ev.max() - eg_ev.min()) if len(eg_ev) >= 2 else 0.0,
        'spread_t2g': float(t2g_ev.max() - t2g_ev.min()) if len(t2g_ev) >= 2 else 0.0,
        'majority_eg': majority_eg,
        'n_eg_states': int(majority_eg.sum()),
        'min_purity': float(purity.min()) if len(purity) else 0.0,
        'swapped': bool(eg_mean is not None and t2g_mean is not None and eg_mean < t2g_mean),
    }


def fill_d_levels(evals, n_d, high_spin):
    """把 n_d 个 d 电子按能级从低到高填充，返回每个能级的占据数。

    高自旋：先每个能级填 1 个（Hund 规则，最多 5 个），多余的从最低能级开始成对；
    低自旋：从最低能级起每个填满 2 个再往上。
    """
    n = len(evals)
    occ = [0] * n
    if n_d <= 0 or n == 0:
        return occ
    if high_spin:
        for i in range(min(n_d, n)):
            occ[i] = 1
        rest = n_d - n
        for i in range(n):
            while rest > 0 and occ[i] < 2:
                occ[i] += 1
                rest -= 1
            if rest <= 0:
                break
    else:
        rest = n_d
        for i in range(n):
            take = min(2, rest)
            occ[i] = take
            rest -= take
            if rest <= 0:
                break
    return occ


def compute_cfse_from_levels(manifold, n_d, state_str):
    """用**实算本征能级**做一电子求和给出 CFSE：

        CFSE = Σ_i n_i (ε_i − ε̄_d)

    取代原先的离子模型 `(−0.4 n_t2g + 0.6 n_eg)·10Dq + Δn_pair·P̄`：
      * 不再套理想八面体的 −0.4 / +0.6 系数，而是直接用算出来的能级 ——
        四面体场、强畸变都自动被正确处理（反号场也能给出正确的稳定化方向）；
      * 不再把"交换劈裂"当成"自旋成对能"混进公式（交换劈裂另有其物，已单独报告）。

    注意这仍然是**一电子**晶体场稳定化能：只描述 d 能级分裂带来的占据稳定化，
    不含形成共价键本身的能量下降。返回 (cfse, cfse_per_d, occ, barycenter)。
    """
    evals = manifold['evals']
    high_spin = (state_str != "Low-Spin")
    occ = fill_d_levels(evals, n_d, high_spin)
    bary = float(np.mean(evals))
    cfse = float(sum(n_i * (e_i - bary) for n_i, e_i in zip(occ, evals)))
    per_d = cfse / float(n_d) if n_d > 0 else 0.0
    return cfse, per_d, occ, bary


def suggest_initial_configuration(elem_symbol, mag, exch_splitting, ten_dq_oh):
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

    if abs(ten_dq_oh) > abs(exch_splitting) * 1.05 and unpaired < 1.6:
        state_sugg = "Low-Spin"
    else:
        state_sugg = "High-Spin"

    return n_d_sugg, state_sugg, ox_state


def generate_cfs_lobster_reports(results, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "CFS_LOBSTER_REPORT_TOTAL.txt"
    spin_rpt = cwd_path / "CFS_LOBSTER_REPORT_SPIN.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 200 + "\n")
        f.write("        LOBSTER ON-SITE HAMILTONIAN: INTRINSIC d-MANIFOLD SPLITTING (10Dq) & ONE-ELECTRON CFSE REPORT\n")
        f.write("=" * 200 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'t2g_mean(eV)':^13} | {'eg_mean(eV)':^13} | {'10Dq(eV)':^10} | {'Δexch(eV)':^10} | "
                f"{'Field':^18} | {'Purity':^7} | {'Spin State':^11} | {'n_d':^5} | {'Config':^11} | {'CFSE(eV)':^10} | "
                f"{'CFSE/d':^9} | {'Mag(mu_B)':^10} | {'Config_Note':^16}\n")
        f.write("-" * 200 + "\n")

        for r in results:
            cfg_oh_str = f"t2g{r['n_t2g']} eg{r['n_eg']}"
            field_str = "inverted(Td-like)" if r.get('swapped') else "normal(Oh-like)"
            f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {r['t2g_up']:^13.4f} | {r['eg_up']:^13.4f} | "
                    f"{r['10Dq_Oh']:^10.4f} | {r.get('exch', 0.0):^10.4f} | {field_str:^18} | "
                    f"{r.get('min_purity', 1.0):^7.3f} | {r['state_str']:^11} | {r['n_d']:^5d} | {cfg_oh_str:^11} | "
                    f"{r['cfse_oh']:^10.4f} | {r['cfse_oh_per_d']:^9.4f} | {r['mag']:^10.4f} | {r['config_note']:^16}\n")

        f.write("=" * 200 + "\n")
        f.write(" [PHYSICAL DESCRIPTORS & THEORETICAL METHODOLOGY]\n")
        f.write("  1. 流形归属 : 按本征向量在各 d 轨道上的投影特征归入 eg / t2g（特征加权重心）。\n")
        f.write("                不再用'能量最低 3 个当 t2g、最高 2 个当 eg'——那只在近八面体场成立；\n")
        f.write("                四面体场中 e 在 t2 之下，固定顺序会把两个流形互换。Purity 列为最低归属纯度，\n")
        f.write("                接近 0.5 表示该位点 eg/t2g 混合极强，用单一 10Dq 概括它意义有限。\n")
        f.write("  2. 10Dq     : eg_mean − t2g_mean。为负表示反演场（eg 低于 t2g，如四面体场），是物理结果而非错误。\n")
        f.write("  3. Δexch    : 两个自旋通道的本征能级位移（按 3:2 加权）。它是**交换劈裂**，\n")
        f.write("                **不是**自旋成对能 —— 成对能需由 HS/LS 的总能量差给出，本模块没有该信息。\n")
        f.write("  4. CFSE     : 一电子晶体场稳定化能，CFSE = Σ_i n_i (ε_i − ε̄_d)，直接由实算能级求和得到\n")
        f.write("                （不再套用理想八面体的 −0.4 / +0.6 系数）。它只描述 d 能级分裂带来的占据稳定化，\n")
        f.write("                **不含**形成共价键本身的能量下降；负值表示稳定。\n")
        f.write("=" * 200 + "\n")

    with open(spin_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 195 + "\n")
        f.write("                      SPIN-RESOLVED LOBSTER ON-SITE MANIFOLD EIGENVALUES & LOCAL DISTORTION\n")
        f.write("=" * 195 + "\n")
        f.write(f"{'Atom':^8} | {'Line#':^6} | {'Spin':^5} | {'t2g_mean':^10} | {'eg_mean':^10} | {'10Dq':^10} | "
                f"{'Delta_t2g':^10} | {'Delta_eg':^10} | {'Purity':^7} | {'Intrinsic d-Eigenvalues (eV)':^50}\n")
        f.write("-" * 195 + "\n")

        for r in results:
            ev1_str = ", ".join(f"{x:.3f}" for x in r['evals_up'])
            f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {'UP':^5} | {r['t2g_up']:^10.4f} | {r['eg_up']:^10.4f} | "
                    f"{r['10Dq_up']:^10.4f} | {r['spread_t2g_up']:^10.4f} | {r['spread_eg_up']:^10.4f} | "
                    f"{r.get('min_purity', 1.0):^7.3f} | {ev1_str:^50}\n")
            if r['evals_dw'] is not None:
                ev2_str = ", ".join(f"{x:.3f}" for x in r['evals_dw'])
                f.write(f"{r['tag']:^8} | {r['global_num']:^6d} | {'DW':^5} | {r['t2g_dw']:^10.4f} | {r['eg_dw']:^10.4f} | "
                        f"{r['10Dq_dw']:^10.4f} | {r['spread_t2g_dw']:^10.4f} | {r['spread_eg_dw']:^10.4f} | "
                        f"{r.get('min_purity', 1.0):^7.3f} | {ev2_str:^50}\n")
            f.write("-" * 195 + "\n")
        f.write("=" * 195 + "\n")
        f.write(" Note: Delta_t2g / Delta_eg 为各流形内本征值的极差，量化局域多面体畸变；\n")
        f.write("       流形归属按轨道特征，故反演场（Td-like）下 10Dq 为负是正常结果。\n")
        f.write("=" * 195 + "\n")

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

    # POSCAR 解析走共享内核（全仓唯一实现）；atom_map 在本模块并不使用
    geom = read_poscar_full(poscar_f)
    if geom is None:
        print("[-] 错误: 无法解析 POSCAR（文件缺失或格式异常）。")
        return
    elem_order, tag_to_global = geom['elements'], geom['tag_to_global']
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

        parts = [x[1] for x in orb_entries]

        # 1. 多数自旋通道 (Spin 1) 局域 5x5 子块对角化 + 按轨道特征归入 eg/t2g
        m1 = assign_manifolds(spin_blocks[1]['H'][np.ix_(indices, indices)], parts)
        evals1 = m1['evals']
        t2g_1, eg_1, ten_dq_1 = m1['t2g_mean'], m1['eg_mean'], m1['dq']
        spread_t2g_1, spread_eg_1 = m1['spread_t2g'], m1['spread_eg']

        # 2. 少数自旋通道 (Spin 2) 局域对角化与交换劈裂估计
        if has_spin2:
            m2 = assign_manifolds(spin_blocks[2]['H'][np.ix_(indices, indices)], parts)
            evals2 = m2['evals']
            t2g_2, eg_2, ten_dq_2 = m2['t2g_mean'], m2['eg_mean'], m2['dq']
            spread_t2g_2, spread_eg_2 = m2['spread_t2g'], m2['spread_eg']

            # 这里是两个自旋通道的本征能级位移，即**交换劈裂**；它不是自旋成对能
            # （成对能要由 HS/LS 的总能量差给出，本模块没有这个信息）。
            p_t2g = t2g_2 - t2g_1
            p_eg = eg_2 - eg_1
            exch = (3.0 * p_t2g + 2.0 * p_eg) / 5.0
            ten_dq_oh = (ten_dq_1 + ten_dq_2) / 2.0
            char_ok = bool(m1['character_ok'] and m2['character_ok'])
            min_purity = min(m1['min_purity'], m2['min_purity'])
            swapped = bool(m1['swapped'])
        else:
            m2 = None
            t2g_2, eg_2, ten_dq_2, evals2 = t2g_1, eg_1, ten_dq_1, None
            spread_t2g_2, spread_eg_2 = spread_t2g_1, spread_eg_1
            exch = 0.0
            ten_dq_oh = ten_dq_1
            char_ok = bool(m1['character_ok'])
            min_purity = m1['min_purity']
            swapped = bool(m1['swapped'])

        # 3. 稳健解析全局序号与对应局域磁矩
        m_elem = re.match(r'([A-Za-z]+)', atom_tag).group(1)
        if atom_tag in tag_to_global:
            g_num = tag_to_global[atom_tag]
        else:
            raw_digits = re.search(r'\d+', atom_tag)
            g_num = int(raw_digits.group()) if raw_digits else 1

        atom_mag = mag_moments.get(g_num, 0.0)

        # 4. 组态启发建议
        n_d_sugg, state_sugg, ox_guess = suggest_initial_configuration(m_elem, atom_mag, exch, ten_dq_oh)

        field_str = "反演场 (eg 低于 t2g)" if swapped else "正常场 (eg 高于 t2g)"
        print(f"\n--- 位点 【{atom_tag}】 (Global #{g_num}) ---")
        print(f"  流形归属: {'按轨道特征判定' if char_ok else '⚠ 标签无法识别，退回能量顺序'}"
              f" | 最低归属纯度 = {min_purity:.3f}")
        print(f"  对角化能级: t2g = {t2g_1:.3f} eV | eg = {eg_1:.3f} eV | {field_str}")
        print(f"  局域 10Dq = {ten_dq_oh:.3f} eV | 交换劈裂 ≈ {exch:.3f} eV | 局域磁矩 = {atom_mag:.3f} μB")
        print(f"  畸变极差: Δt2g = {spread_t2g_1:.3f} eV, Δeg = {spread_eg_1:.3f} eV")
        if min_purity < 0.7:
            print(f"  ⚠ 提示: 该位点 eg/t2g 混合很强（最低归属纯度 {min_purity:.3f}），"
                  f"用单一 10Dq 概括它意义有限。")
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

        cfse_oh, cfse_oh_per_d, occ_d, bary_d = compute_cfse_from_levels(m1, n_d, state_str)
        n_eg = int(sum(occ_d[i] for i in range(len(occ_d)) if m1['majority_eg'][i]))
        n_t2g = int(n_d - n_eg)

        print(f"  → 最终采纳: n_d={n_d}, {state_str} (按特征归属: t2g{n_t2g} eg{n_eg})")
        print(f"  → CFSE = {cfse_oh:.3f} eV (CFSE/d = {cfse_oh_per_d:.3f} eV, {config_note})"
              f"  [一电子求和，d 能级重心 = {bary_d:.3f} eV]")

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
            'exch': exch,
            'char_ok': char_ok,
            'min_purity': min_purity,
            'swapped': swapped,
            'bary_d': bary_d,
            'occ_d': occ_d,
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

    print("\n📋 【计算结果预览 (本征消倾角 - 局域 d 流形分裂与一电子稳定化)】:")
    print(f"{'Atom':^8} | {'Line#':^6} | {'10Dq':^10} | {'Δexch':^10} | {'Spin':^10} | {'CFSE':^11} | {'CFSE/d':^9} | {'Mag(mu_B)':^10}")
    print("-" * 90)
    for r in results[:12]:
        print(f"{r['tag']:^8} | {r['global_num']:^6d} | {r['10Dq_Oh']:^10.3f} | {r.get('exch', 0.0):^10.3f} | "
              f"{r['state_str']:^10} | {r['cfse_oh']:^11.3f} | {r['cfse_oh_per_d']:^9.3f} | {r['mag']:^10.3f}")
    if len(results) > 12:
        print(f"{'...':^90} (共 {len(results)} 个位点，完整明细详见 CFS_LOBSTER_REPORT_TOTAL.txt)")
    print("-" * 90 + "\n")


if __name__ == "__main__":
    run_cfs_workflow(sys.argv[1:])