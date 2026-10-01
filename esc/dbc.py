# -*- coding: utf-8 -*-
"""
VASPFLOW DBC: 过渡金属 d-带中心与流形分裂分析引擎
专用于过渡金属 d 轨道，支持基于平谷认定标准 (态密度阈值 + 最小能宽) 自适应划分物理能区并分块输出报告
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


def parse_poscar_elements(poscar_path="POSCAR"):
    poscar_p = Path(poscar_path)
    if not poscar_p.exists():
        return None, None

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
    current_idx = 1
    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag = f"{el}{local_i}"
            atom_map[el].append({'global_idx': current_idx, 'tag': tag, 'elem': el})
            current_idx += 1

    return elements, atom_map


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    elements, _ = parse_poscar_elements(poscar_p)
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
                if any(v in val for v in ['.TRUE.', 'TRUE', '.T.', 'T', '1']):
                    ldau_active = True
            elif tag_part == 'LDAUL':
                lda_l_list = [int(x) for x in re.findall(r'[-+]?\b\d+\b', val_part)]
            elif tag_part == 'LDAUU':
                lda_u_list = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)]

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


def extract_single_atom_d_dos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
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


def find_d_orbital_cols(col_names, g_idx, orb_name):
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


def calc_band_moments(energy, dos, e_min, e_max):
    mask = (energy >= e_min) & (energy <= e_max)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    int_val = integrate_curve(sub_dos, sub_e)
    # 该窗口内没有态时返回 NaN（而不是 0.0）：0.0 会被下游当成"真实能带中心"，
    # 使 10Dq_split 退化成 ±(另一个中心) 这种貌似合理但毫无意义的数值。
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


def construct_d_subband_windows(energy, total_dos, tol=0.05, min_gap_width=0.15):
    zero_regions = detect_zero_dos_midpoints(energy, total_dos, tol=tol, min_gap_width=min_gap_width)
    valleys = [r[2] for r in zero_regions]
    e_min_total = float(np.min(energy))

    deep_zeros = [r for r in zero_regions if r[1] < -5.0]
    val_bottom = deep_zeros[-1][2] if deep_zeros else max(-10.0, e_min_total)

    internal_val_valleys = [v for v in valleys if -3.8 < v < -1.5]

    windows = []
    windows.append({
        'label': 'Full Occupied d-Band (完整已占据 d-带)',
        'type': 'd-Full',
        'e_min': val_bottom,
        'e_max': 0.00
    })

    if internal_val_valleys:
        split_pt = internal_val_valleys[0]
        windows.append({
            'label': f'Frontier Occupied d-Band (前线活性 d 态，截断于平谷中点 {split_pt:.2f} eV)',
            'type': 'd-Frontier',
            'e_min': split_pt,
            'e_max': 0.00
        })
        windows.append({
            'label': f'Deep Covalent Bonding d-Band (深层配位成键杂化带)',
            'type': 'd-Deep',
            'e_min': val_bottom,
            'e_max': split_pt
        })

    conduction_zeros = [r for r in zero_regions if r[0] > 0.5]
    if conduction_zeros:
        cond_split = conduction_zeros[0][2]
        windows.append({
            'label': f'Frontier Conduction d-Band (前线导带反键 eg* / t2g* 流形)',
            'type': 'd-Conduction',
            'e_min': 0.00,
            'e_max': cond_split
        })

    return windows, zero_regions


def generate_dbc_dynamic_reports(window_results, cwd="."):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "DBC_REPORT_TOTAL.txt"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 175 + "\n")
        f.write("              TRANSITION METAL d-BAND CENTER REPORT (ZERO-DOS SUB-BAND PARTITION)\n")
        f.write("=" * 175 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 175 + "\n")
            f.write(f"  [SUB-BAND REGION]: {info['label']}\n")
            f.write(f"  [INTEGRATION RANGE]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV\n")
            f.write("#" * 175 + "\n")
            f.write(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(eV)':^14} | {'eg-Center':^12} | {'t2g-Center':^12} | "
                    f"{'10Dq_split':^12} | {'N_d(int)':^10} | {'n_eg(int)':^10} | {'Mag':^8}\n")
            f.write("-" * 175 + "\n")

            for r in res:
                ten_dq = r['eg_center'] - r['t2g_center']
                f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {r['d_center']:^14.3f} | {r['eg_center']:^12.3f} | "
                        f"{r['t2g_center']:^12.3f} | {ten_dq:^12.3f} | {r['d_int']:^10.3f} | {r['eg_int']:^10.3f} | {r['mag']:^8.3f}\n")

            f.write("-" * 175 + "\n")

        f.write("\n" + "=" * 175 + "\n")
        f.write(" Note: Boundaries are mathematically extracted from zero-DOS midpoints to isolate sub-band physics.\n")
        f.write("=" * 175 + "\n")

    return total_rpt_path


def run_dbc_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW DBC: 过渡金属 d-带中心与动态平谷自适应分析")
    print("=" * 95)

    poscar_f = base_dir / "POSCAR"
    doscar_f = base_dir / "DOSCAR"
    outcar_f = base_dir / "OUTCAR"
    incar_f = base_dir / "INCAR"

    if not poscar_f.exists() or not doscar_f.exists():
        print("[-] 错误: 缺失 POSCAR 或 DOSCAR！")
        return

    elem_order, atom_map = parse_poscar_elements(poscar_f)
    mag_moments = parse_outcar_last_magnetic_moments(outcar_f)
    hubbard_info = parse_incar_hubbard(incar_f, poscar_f)

    if hubbard_info:
        print("[+] 成功从 INCAR 识别到 DFT+U 参数:")
        for el, p_data in hubbard_info.items():
            if p_data['LDAUU'] > 0:
                print(f"    • {el:<4s}: U = {p_data['LDAUU']:.2f} eV (l = {p_data['LDAUL']})")

    raw_target = input("\n[?] 请输入目标过渡金属 (如 'Fe' 或 'Fe, Co'): ").strip()
    if not raw_target:
        print("[-] 未输入元素，退出。")
        return

    tokens = [x.strip() for x in re.split(r'[,;\s]+', raw_target) if x.strip()]
    element_groups = []
    for t in tokens:
        matched = next((k for k in elem_order if k.lower() == t.lower()), None)
        if matched:
            element_groups.append((matched, atom_map[matched]))

    if not element_groups:
        print("[-] 无有效目标原子，退出。")
        return

    atom_file_tasks = []
    for el, atoms in element_groups:
        el_folder = base_dir / f"{el}_pdos"
        el_folder.mkdir(parents=True, exist_ok=True)
        for a in atoms:
            g_idx, tag = a['global_idx'], a['tag']
            dest = el_folder / f"{tag}_pdos.dat"
            atom_file_tasks.append((g_idx, tag, dest))
            if dest.exists() and dest.stat().st_size > 0:
                continue
            extract_single_atom_d_dos(g_idx, tag, dest, cwd=base_dir)

    d_orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    atom_data_cache = []
    sum_total_dos = None
    common_energy = None

    for g_idx, tag, dat_file in atom_file_tasks:
        if not dat_file.exists():
            continue
        energy, col_names, data = parse_pdos_file(dat_file)
        if energy is None:
            continue

        if common_energy is None:
            common_energy = energy
            sum_total_dos = np.zeros_like(energy)

        dos_up_map = {}
        dos_dw_map = {}
        for orb in d_orbitals:
            up_col, dw_col = find_d_orbital_cols(col_names, g_idx, orb)
            dos_up_map[orb] = np.abs(data[:, up_col]) if up_col is not None else np.zeros_like(energy)
            dos_dw_map[orb] = np.abs(data[:, dw_col]) if dw_col is not None else np.zeros_like(energy)

        eg_tot = (dos_up_map['dz2'] + dos_dw_map['dz2']) + (dos_up_map['dx2-y2'] + dos_dw_map['dx2-y2'])
        t2g_tot = (dos_up_map['dxy'] + dos_dw_map['dxy']) + (dos_up_map['dxz'] + dos_dw_map['dxz']) + (dos_up_map['dyz'] + dos_dw_map['dyz'])
        all_d = eg_tot + t2g_tot

        sum_total_dos += all_d
        atom_data_cache.append({
            'tag': tag,
            'global_idx': g_idx,
            'mag': mag_moments.get(g_idx, 0.0),
            'eg_dos': eg_tot,
            't2g_dos': t2g_tot,
            'd_dos': all_d
        })

    # 若没有任何原子文件可用，sum_total_dos/common_energy 仍是 None；
    # 旧实现在这里 len(None) 直接 TypeError，后面还会把 None 传给 np.min。
    if common_energy is None or sum_total_dos is None:
        print("[-] 错误: 未能解析到任何有效的 PDOS 数据（文件缺失或缺少 #Energy 表头），流程中止。")
        return

    max_d = float(np.max(sum_total_dos)) if len(sum_total_dos) > 0 else 1.0
    rec_tol = max(0.05, round(max_d * 0.008, 4))
    rec_width = 0.15

    print("\n" + "=" * 95)
    print(" 🔍 【平谷判定标准控制 (Zero-DOS Valley Parameter Control)】:")
    print(f"    • 当前金属综合态密度最大峰值: {max_d:.2f} states/eV")
    print(f"    • 推荐平谷判定态密度阈值    : {rec_tol:.4f} states/eV (约占峰高 0.8%)")
    print(f"    • 推荐平谷最小连续能量宽度  : {rec_width:.2f} eV")
    print("=" * 95)

    tol_in = input(f"  [?] 输入平谷判定态密度阈值 (states/eV, 回车默认 {rec_tol:.4f}): ").strip()
    tol = float(tol_in) if tol_in else rec_tol

    width_in = input(f"  [?] 输入平谷最小连续能量宽度 (eV, 回车默认 {rec_width:.2f}): ").strip()
    min_gap_width = float(width_in) if width_in else rec_width

    auto_windows, zero_regions = construct_d_subband_windows(common_energy, sum_total_dos, tol=tol, min_gap_width=min_gap_width)

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙】:")
    for idx, r in enumerate(zero_regions, 1):
        print(f"    [{idx}] 区间: [{r[0]:.3f}, {r[1]:.3f}] eV (跨度 {r[1]-r[0]:.3f} eV, 谷底极小 {r[3]:.4f})  -->  中点: {r[2]:.3f} eV")
    print("=" * 95)

    print("\n📋 自动规划的子带积分方案:")
    for i, w in enumerate(auto_windows, 1):
        print(f"    方案 {i}: {w['label']:<65} | [{w['e_min']:.2f}, {w['e_max']:.2f}] eV")

    raw_user = input("\n[?] 直接回车执行全部物理子带分段计算，或输入自定义范围 (如 '-2.5, 0.0'): ").strip()
    if raw_user:
        try:
            parts = [float(x) for x in re.split(r'[,;\s]+', raw_user) if x]
            active_windows = [{'label': f'User [{parts[0]:.2f}, {parts[1]:.2f}] eV', 'type': 'User', 'e_min': parts[0], 'e_max': parts[1]}]
        except Exception:
            active_windows = auto_windows
    else:
        active_windows = auto_windows

    window_results = []
    for win in active_windows:
        w_min, w_max = win['e_min'], win['e_max']
        sub_res = []
        for a in atom_data_cache:
            cd, intd = calc_band_moments(common_energy, a['d_dos'], w_min, w_max)
            ceg, integ = calc_band_moments(common_energy, a['eg_dos'], w_min, w_max)
            ct2g, intt2g = calc_band_moments(common_energy, a['t2g_dos'], w_min, w_max)
            sub_res.append({
                'tag': a['tag'],
                'global_idx': a['global_idx'],
                'mag': a['mag'],
                'd_center': cd,
                'd_int': intd,
                'eg_center': ceg,
                'eg_int': integ,
                't2g_center': ct2g,
                't2g_int': intt2g
            })
        window_results.append({'info': win, 'results': sub_res})

    rpt_path = generate_dbc_dynamic_reports(window_results, cwd=base_dir)

    print("\n" + "=" * 95)
    print(f"[√] 分析大功告成！报告已导出至: {rpt_path.resolve()}")
    print("=" * 95)

    for win in window_results:
        info = win['info']
        res = win['results']
        print("\n" + "-" * 95)
        print(f" 📌 区域: {info['label']}  |  窗口: [{info['e_min']:.3f}, {info['e_max']:.3f}] eV")
        print("-" * 95)
        print(f"{'Atom':^8} | {'Line#':^6} | {'d-Center':^12} | {'eg-Center':^12} | {'t2g-Center':^12} | {'10Dq_split':^12} | {'N_d(int)':^10}")
        print("-" * 95)
        for r in res[:8]:
            ten_dq = r['eg_center'] - r['t2g_center']
            print(f"{r['tag']:^8} | {r['global_idx']:^6d} | {r['d_center']:^12.3f} | {r['eg_center']:^12.3f} | {r['t2g_center']:^12.3f} | {ten_dq:^12.3f} | {r['d_int']:^10.3f}")
        if len(res) > 8:
            print(f"{'...':^95} (共 {len(res)} 条数据，完整见 DBC_REPORT_TOTAL.txt)")
    print("-" * 95 + "\n")


if __name__ == "__main__":
    run_dbc_workflow(sys.argv[1:])