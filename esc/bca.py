# -*- coding: utf-8 -*-
"""
VASPFLOW BCA: 过渡金属 d - 配体 p 动态能带中心与多物理能区耦合分析引擎
专注于联合分析：基于平谷认定标准 (态密度阈值 + 最小能宽) 动态划分物理子带，分区域独立排版输出
"""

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
            atom_map[el].append({'global_idx': current_idx, 'tag': tag_local, 'elem': el})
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
    lda_l_list, lda_u_list, lda_j_list = [], [], []

    with open(incar_p, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            clean = line.split('#')[0].split('!')[0].split(';')[0].strip()
            if not clean or '=' not in clean:
                continue

            tag_part, val_part = clean.split('=', 1)
            tag_part = tag_part.strip().upper()

            if tag_part == 'LDAU':
                val = val_part.strip().upper()
                if any(v in val for v in ['.TRUE.', 'TRUE', '.T.', 'T', '1']):
                    ldau_active = True
            elif tag_part == 'LDAUL':
                lda_l_list = [int(x) for x in re.findall(r'[-+]?\b\d+\b', val_part)]
            elif tag_part == 'LDAUU':
                lda_u_list = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)]
            elif tag_part == 'LDAUJ':
                lda_j_list = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)]

    if ldau_active and len(lda_l_list) == len(elements) and len(lda_u_list) == len(elements):
        if len(lda_j_list) != len(elements):
            lda_j_list = [0.0] * len(elements)

        for el, l_val, u_val, j_val in zip(elements, lda_l_list, lda_u_list, lda_j_list):
            u_eff = max(0.0, u_val - j_val) if l_val > 0 else 0.0
            hubbard_map[el] = {
                'LDAUL': l_val,
                'LDAUU': u_val,
                'LDAUJ': j_val,
                'U_eff': u_eff
            }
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


def extract_single_atom_dos(g_idx, tag, dest_file, orbitals, cwd="."):
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)
    src_file = Path(cwd) / "PDOS_USER.dat"
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] 错误: VASPKIT 提取原子 {tag} (#{g_idx}) 失败！")
        return False
    shutil.copy2(src_file, dest_file)
    return True


def parse_pdos_file(dat_path):
    # 先做存在性/有效性检查：旧实现在调用方未校验文件时直接 open()，
    # 提取失败会抛 FileNotFoundError 打断整个流程，而不是被 "energy is None" 跳过。
    dat_path = Path(dat_path)
    if not dat_path.exists() or dat_path.stat().st_size == 0:
        return None, None, None
    try:
        with open(dat_path, 'r', encoding='utf-8', errors='ignore') as f:
            header = None
            for line in f:
                if line.strip().startswith("#Energy") or line.strip().startswith("# Energy"):
                    header = line.strip()
                    break
        if not header:
            return None, None, None
        col_names = re.split(r'\s+', header.lstrip('#').strip())
        raw_data = np.loadtxt(dat_path, comments='#', ndmin=2)
    except Exception:
        return None, None, None
    if raw_data.size == 0 or raw_data.shape[0] == 0:
        return None, None, None
    return raw_data[:, 0], col_names, raw_data


def find_orbital_cols(col_names, g_idx, orb_name):
    up_idx, dw_idx = None, None
    target_tag = f"_{g_idx}_"
    orb_keyword_map = {
        'dz2': ['dz2', 'z2'],
        'dx2-y2': ['dx2-y', 'dx2-y2', 'x2-y'],
        'dxy': ['dxy'],
        'dxz': ['dxz'],
        'dyz': ['dyz'],
        'px': ['px'],
        'py': ['py'],
        'pz': ['pz'],
        'tot': ['tot']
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


def calc_band_moments(energy, dos, e_min, e_max):
    mask = (energy >= e_min) & (energy <= e_max)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    int_val = integrate_curve(sub_dos, sub_e)
    # 该窗口内没有态时返回 NaN（而不是 0.0）：0.0 会被下游当成"真实能带中心"，
    # 进而算出貌似合理但毫无意义的 10Dq / Δ(d-p)，甚至翻转成键判定。
    center = (integrate_curve(sub_e * sub_dos, sub_e) / int_val) if int_val > 1e-5 else float('nan')
    return center, int_val


def detect_zero_dos_midpoints(energy, total_dos, tol=0.05, min_gap_width=0.15):
    is_zero = (total_dos <= tol)
    zero_regions = []
    in_gap = False
    start_idx = 0

    for i, z in enumerate(is_zero):
        if z and not in_gap:
            in_gap = True
            start_idx = i
        elif not z and in_gap:
            in_gap = False
            e_start = energy[start_idx]
            e_end = energy[i - 1]
            if (e_end - e_start) >= min_gap_width:
                zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0, float(np.min(total_dos[start_idx:i]))))

    if in_gap:
        e_start = energy[start_idx]
        e_end = energy[-1]
        if (e_end - e_start) >= min_gap_width:
            zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0, float(np.min(total_dos[start_idx:]))))

    return zero_regions


def construct_subband_windows(energy, total_dos, tol=0.05, min_gap_width=0.15):
    zero_regions = detect_zero_dos_midpoints(energy, total_dos, tol=tol, min_gap_width=min_gap_width)
    valleys = [r[2] for r in zero_regions]
    e_min_total = float(np.min(energy))

    deep_zeros = [r for r in zero_regions if r[1] < -5.0]
    val_bottom = deep_zeros[-1][2] if deep_zeros else max(-10.0, e_min_total)

    internal_val_valleys = [v for v in valleys if -3.8 < v < -1.5]

    windows = []
    windows.append({
        'label': 'Full Occupied Valence Band (完整已占据价带)',
        'type': 'Valence-Full',
        'e_min': val_bottom,
        'e_max': 0.00
    })

    if internal_val_valleys:
        split_pt = internal_val_valleys[0]
        windows.append({
            'label': f'Frontier Valence Band (前线活性价带，截断于平谷中点 {split_pt:.2f} eV)',
            'type': 'Valence-Frontier',
            'e_min': split_pt,
            'e_max': 0.00
        })
        windows.append({
            'label': f'Deep Covalent Bonding Band (深层配位成键骨架带)',
            'type': 'Valence-Deep',
            'e_min': val_bottom,
            'e_max': split_pt
        })

    conduction_zeros = [r for r in zero_regions if r[0] > 0.5]
    if conduction_zeros:
        cond_split = conduction_zeros[0][2]
        windows.append({
            'label': f'Frontier Conduction Band (前线导带未占据受体带)',
            'type': 'Conduction-Frontier',
            'e_min': 0.00,
            'e_max': cond_split
        })

    return windows, zero_regions


def generate_multi_window_bca_reports(window_results, cwd="."):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "BCA_REPORT_TOTAL.txt"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 185 + "\n")
        f.write("             PROJECTED BAND CENTER COUPLING REPORT (DYNAMIC ZERO-DOS SUB-BAND PARTITION)\n")
        f.write("=" * 185 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 185 + "\n")
            f.write(f"  [SUB-BAND REGION]: {info['label']}\n")
            f.write(f"  [INTEGRATION RANGE]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV\n")
            f.write("#" * 185 + "\n")
            f.write(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(eV)':^14} | {'p-Center(eV)':^14} | {'Delta(d-p)':^12} | "
                    f"{'N_d(int)':^10} | {'N_p(int)':^10} | {'Hubbard U':^10} | {'Coupling/Activity Status':^28}\n")
            f.write("-" * 185 + "\n")

            for r in res:
                u_str = f"{r['u_val']:.2f}" if r['u_val'] > 0 else "-"
                delta_dp = r['d_center'] - r['p_center']

                if 'Conduction' in info['type']:
                    status = "Unoccupied Acceptor Band"
                else:
                    if abs(delta_dp) <= 0.85:
                        status = "Strong Covalent / Redox Active"
                    elif abs(delta_dp) <= 1.50:
                        status = "Moderate Covalency"
                    else:
                        status = "Deep / Weak Coupling"

                f.write(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center']:^14.3f} | {r['p_center']:^14.3f} | {delta_dp:^12.3f} | "
                        f"{r['d_int']:^10.3f} | {r['p_int']:^10.3f} | {u_str:^10} | {status:^28}\n")

            f.write("-" * 185 + "\n")

        f.write("\n" + "=" * 185 + "\n")
        f.write(" Note: Energy bounds are strictly extracted from midpoints of zero-DOS valleys to eliminate bias.\n")
        f.write("=" * 185 + "\n")

    return total_rpt_path


def run_bca_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW BCA: 动态零态密度自适应能带中心与多物理区间耦合分析引擎")
    print("=" * 95)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"
    incar_f = base_dir / "INCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 当前目录下缺失 POSCAR 或 DOSCAR！")
        return

    elem_order, atom_map, tag_to_global = parse_poscar_full(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f) if outcar_f.exists() else {}
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f)

    if hubbard_info:
        print("[+] 成功从本地 INCAR 中识别到 DFT+U 参数:")
        for el, info in hubbard_info.items():
            if info['U_eff'] > 0:
                print(f"    • {el:<4s}: U_eff = {info['U_eff']:.2f} eV (l = {info['LDAUL']})")

    tm_input = input("\n[?] 请输入中心过渡金属元素 (支持多元素，如 'Fe' 或 'Fe, Co'): ").strip()
    lig_input = input("[?] 请输入配位结合的配体阴离子元素 (支持多元素，如 'C' 或 'C, N', 'O'): ").strip()

    if not tm_input or not lig_input:
        print("[-] 输入无效，流程退出。")
        return

    tm_tokens = [x.strip() for x in re.split(r'[,;\s]+', tm_input) if x.strip()]
    lig_tokens = [x.strip() for x in re.split(r'[,;\s]+', lig_input) if x.strip()]

    tm_elements = [next((k for k in elem_order if k.lower() == t.lower()), None) for t in tm_tokens]
    tm_elements = [x for x in tm_elements if x]

    lig_elements = [next((k for k in elem_order if k.lower() == l.lower()), None) for l in lig_tokens]
    lig_elements = [x for x in lig_elements if x]

    if not tm_elements or not lig_elements:
        print("[-] 错误: 未能在 POSCAR 中匹配到有效的过渡金属或配体元素！")
        return

    print(f"\n[+] 成功锁定分析组:")
    print(f"    • 过渡金属: {', '.join(tm_elements)}")
    print(f"    • 配体阴离子: {', '.join(lig_elements)}")

    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    p_orbitals = ['px', 'py', 'pz']

    for tm in tm_elements:
        tm_folder = base_dir / f"{tm}_pdos"
        tm_folder.mkdir(parents=True, exist_ok=True)
        for a in atom_map[tm]:
            dest = tm_folder / f"{a['tag']}_pdos.dat"
            if not dest.exists() or dest.stat().st_size == 0:
                extract_single_atom_dos(a['global_idx'], a['tag'], dest, d_orbitals, cwd=base_dir)

    for lig in lig_elements:
        lig_folder = base_dir / f"{lig}_pdos"
        lig_folder.mkdir(parents=True, exist_ok=True)
        for a in atom_map[lig]:
            dest = lig_folder / f"{a['tag']}_pdos.dat"
            if not dest.exists() or dest.stat().st_size == 0:
                extract_single_atom_dos(a['global_idx'], a['tag'], dest, p_orbitals, cwd=base_dir)

    first_tm = tm_elements[0]
    first_tag = atom_map[first_tm][0]['tag']
    sample_dat = base_dir / f"{first_tm}_pdos" / f"{first_tag}_pdos.dat"
    energy, _, _ = parse_pdos_file(sample_dat)
    if energy is None:
        print(f"[-] 错误: 无法解析 {sample_dat}（文件缺失、为空或缺少 #Energy 表头），流程中止。")
        return

    sum_pdos = np.zeros_like(energy)

    tm_data_cache = {tm: {} for tm in tm_elements}
    for tm in tm_elements:
        for a in atom_map[tm]:
            dat = base_dir / f"{tm}_pdos" / f"{a['tag']}_pdos.dat"
            if dat.exists():
                _, cols, data = parse_pdos_file(dat)
                if cols is None or data is None:
                    continue
                dos_tot = np.zeros_like(energy)
                for orb in d_orbitals:
                    u_c, d_c = find_orbital_cols(cols, a['global_idx'], orb)
                    if u_c is not None: dos_tot += np.abs(data[:, u_c])
                    if d_c is not None: dos_tot += np.abs(data[:, d_c])
                tm_data_cache[tm][a['tag']] = {'global_idx': a['global_idx'], 'dos': dos_tot}
                sum_pdos += dos_tot

    lig_data_cache = {lig: {} for lig in lig_elements}
    for lig in lig_elements:
        for a in atom_map[lig]:
            dat = base_dir / f"{lig}_pdos" / f"{a['tag']}_pdos.dat"
            if dat.exists():
                _, cols, data = parse_pdos_file(dat)
                if cols is None or data is None:
                    continue
                dos_tot = np.zeros_like(energy)
                for orb in p_orbitals:
                    u_c, d_c = find_orbital_cols(cols, a['global_idx'], orb)
                    if u_c is not None: dos_tot += np.abs(data[:, u_c])
                    if d_c is not None: dos_tot += np.abs(data[:, d_c])
                lig_data_cache[lig][a['tag']] = {'global_idx': a['global_idx'], 'dos': dos_tot}
                sum_pdos += dos_tot

    max_d = float(np.max(sum_pdos)) if len(sum_pdos) > 0 else 1.0
    rec_tol = max(0.05, round(max_d * 0.008, 4))
    rec_width = 0.15

    print("\n" + "=" * 95)
    print(" 🔍 【平谷判定标准控制 (Zero-DOS Valley Parameter Control)】:")
    print(f"    • 当前体系联合态密度最大峰值: {max_d:.2f} states/eV")
    print(f"    • 推荐平谷判定态密度阈值    : {rec_tol:.4f} states/eV (约占峰高 0.8%)")
    print(f"    • 推荐平谷最小连续能量宽度  : {rec_width:.2f} eV")
    print("=" * 95)

    tol_in = input(f"  [?] 输入平谷判定态密度阈值 (states/eV, 回车默认 {rec_tol:.4f}): ").strip()
    tol = float(tol_in) if tol_in else rec_tol

    width_in = input(f"  [?] 输入平谷最小连续能量宽度 (eV, 回车默认 {rec_width:.2f}): ").strip()
    min_gap_width = float(width_in) if width_in else rec_width

    auto_windows, zero_regions = construct_subband_windows(energy, sum_pdos, tol=tol, min_gap_width=min_gap_width)

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙】:")
    for idx, r in enumerate(zero_regions, 1):
        print(f"    [{idx}] 区间: [{r[0]:.3f}, {r[1]:.3f}] eV (跨度 {r[1]-r[0]:.3f} eV, 谷底极小 {r[3]:.4f})  -->  中点: {r[2]:.3f} eV")
    print("=" * 95)

    print("\n📋 自动规划的子带积分方案:")
    for i, w in enumerate(auto_windows, 1):
        print(f"    方案 {i}: {w['label']:<65} | 积分范围: [{w['e_min']:.2f}, {w['e_max']:.2f}] eV")

    user_choice = input("\n[?] 直接回车执行全部物理子带分段计算，或输入自定义范围 (例如 '-2.1, 0.0'): ").strip()

    if user_choice:
        try:
            parts = [float(x) for x in re.split(r'[,;\s]+', user_choice) if x]
            active_windows = [{
                'label': f'User-Defined Window [{parts[0]:.2f}, {parts[1]:.2f}] eV',
                'type': 'User',
                'e_min': parts[0],
                'e_max': parts[1]
            }]
        except Exception:
            active_windows = auto_windows
    else:
        active_windows = auto_windows

    coupling_pairs = []
    if len(tm_elements) == len(lig_elements) and len(tm_elements) > 1:
        for tm, lig in zip(tm_elements, lig_elements):
            coupling_pairs.append((tm, lig))
    else:
        for tm in tm_elements:
            for lig in lig_elements:
                coupling_pairs.append((tm, lig))

    window_results = []
    for win in active_windows:
        w_min, w_max = win['e_min'], win['e_max']
        res_list = []

        lig_mean_stats = {}
        for lig in lig_elements:
            centers = []
            occs = []
            for a_tag, a_data in lig_data_cache[lig].items():
                c, occ = calc_band_moments(energy, a_data['dos'], w_min, w_max)
                centers.append(c)
                occs.append(occ)
            valid_centers = [c for c in centers if not np.isnan(c)]
            lig_mean_stats[lig] = {
                # 窗口内确实没有 p 态时保留 NaN，不再用 0.0 冒充真实能带中心
                'p_center': float(np.mean(valid_centers)) if valid_centers else float('nan'),
                'p_int': float(np.mean(occs)) if occs else 0.0
            }

        for tm, lig in coupling_pairs:
            l_stat = lig_mean_stats[lig]
            u_val = hubbard_info.get(tm, {}).get('U_eff', 0.0)

            for a_tag, a_data in tm_data_cache[tm].items():
                c_d, int_d = calc_band_moments(energy, a_data['dos'], w_min, w_max)
                res_list.append({
                    'tm_tag': a_tag,
                    'lig_tag': f"<{lig}>_mean",
                    'd_center': c_d,
                    'p_center': l_stat['p_center'],
                    'd_int': int_d,
                    'p_int': l_stat['p_int'],
                    'u_val': u_val
                })

        window_results.append({'info': win, 'results': res_list})

    rpt_path = generate_multi_window_bca_reports(window_results, cwd=base_dir)

    print("\n" + "=" * 95)
    print(f"[√] 全部分区计算大功告成！结构化报告已导出至: {rpt_path.resolve()}")
    print("=" * 95)

    for win in window_results:
        info = win['info']
        res = win['results']
        print("\n" + "-" * 105)
        print(f" 📌 区域: {info['label']}")
        print(f"    积分窗口: [{info['e_min']:.3f} eV  --->  {info['e_max']:.3f} eV]")
        print("-" * 105)
        print(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(eV)':^14} | {'p-Center(eV)':^14} | {'Delta(d-p)':^12} | {'N_d(int)':^10} | {'N_p(int)':^10}")
        print("-" * 105)
        for r in res[:8]:
            delta = r['d_center'] - r['p_center']
            print(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center']:^14.3f} | {r['p_center']:^14.3f} | {delta:^12.3f} | {r['d_int']:^10.3f} | {r['p_int']:^10.3f}")
        if len(res) > 8:
            print(f"{'...':^105} (共 {len(res)} 条位点数据，完整见 BCA_REPORT_TOTAL.txt)")

    print("-" * 105 + "\n")


if __name__ == "__main__":
    run_bca_workflow(sys.argv[1:])