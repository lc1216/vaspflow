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
            atom_map[el].append((current_idx, tag))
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


def extract_single_atom_pdos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    subprocess.run(['vaspkit'], input=input_str, cwd=cwd, text=True, capture_output=True)
    src_file = Path(cwd) / "PDOS_USER.dat"
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] VASPKIT 提取 {tag} (#{g_idx}) 失败！")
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
    return raw_data[:, 0], col_names, raw_data


def calc_band_center(energy, dos, emin, emax):
    mask = (energy >= emin) & (energy <= emax)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    integral_dos = integrate_curve(sub_dos, sub_e)
    occ_mask = (sub_e <= 0.0)
    n_occ = integrate_curve(sub_dos[occ_mask], sub_e[occ_mask]) if np.any(occ_mask) else 0.0
    if integral_dos < 1e-4:
        return 0.0, 0.0, 0.0
    center = integrate_curve(sub_e * sub_dos, sub_e) / integral_dos
    return center, integral_dos, n_occ


def find_orbital_cols(col_names, g_idx, orb_name):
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
        if any(kw in col_lower for kw in keywords):
            if col_lower.startswith("up"):
                up_idx = idx
            elif col_lower.startswith("dw"):
                dw_idx = idx
            elif up_idx is None and dw_idx is None:
                up_idx = idx
    return up_idx, dw_idx


def suggest_configuration(tag, total_d_occ, mag, p_avg, delta_10dq):
    n_d_sugg = int(np.clip(np.round(total_d_occ), 1, 9))
    unpaired = abs(mag)

    if delta_10dq > p_avg * 1.05 and unpaired < 1.6:
        state_sugg = "Low-Spin"
    else:
        state_sugg = "High-Spin"

    if state_sugg == "Low-Spin":
        n_t2g = min(6, n_d_sugg)
        n_eg = max(0, n_d_sugg - 6)
    else:
        if n_d_sugg <= 3:
            n_t2g, n_eg = n_d_sugg, 0
        elif n_d_sugg <= 5:
            n_t2g, n_eg = 3, n_d_sugg - 3
        elif n_d_sugg <= 7:
            n_t2g, n_eg = 3 + (n_d_sugg - 5), 2
        else:
            n_t2g, n_eg = 6, n_d_sugg - 6

    note = f"积分n_d≈{total_d_occ:.2f}(含RWIGS截断), 磁矩={mag:.2f}"
    return n_d_sugg, state_sugg, n_t2g, n_eg, note


def compute_cfse(n_t2g, n_eg, delta_10dq, p_val, n_d):
    base_pairs = max(0, n_d - 5)
    actual_pairs = max(0, n_t2g - 3) + max(0, n_eg - 2)
    delta_npair = max(0, actual_pairs - base_pairs)
    cfse = (-0.4 * n_t2g + 0.6 * n_eg) * delta_10dq + delta_npair * p_val
    cfse_per_d = cfse / float(n_d) if n_d > 0 else 0.0
    return cfse, cfse_per_d


def generate_reports(results, emin, emax, cwd="."):
    cwd_path = Path(cwd)
    total_rpt = cwd_path / "CFS_REPORT_TOTAL.txt"
    spin_rpt = cwd_path / "CFS_REPORT_SPIN.txt"

    with open(total_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 165 + "\n")
        f.write("                    CRYSTAL FIELD SPLITTING (10Dq_approx) & CFSE REPORT\n")
        f.write(f" Integration Energy Window: [{emin:.3f}, {emax:.3f}] eV\n")
        f.write("=" * 165 + "\n")
        f.write(f"{'Atom':^8} | {'eg_center':^11} | {'t2g_center':^11} | {'10Dq_approx':^12} | {'P_avg':^8} | "
                f"{'Spin State':^11} | {'n_d':^5} | {'CFSE':^9} | {'CFSE/d':^8} | {'Mag':^7} | {'Configuration Note':^22}\n")
        f.write("-" * 165 + "\n")
        for r in results:
            tot = r['total']
            f.write(f"{r['tag']:^8} | {tot['eg_center']:^11.3f} | {tot['t2g_center']:^11.3f} | "
                    f"{tot['10Dq_Oh']:^12.3f} | {r['p_avg']:^8.3f} | {r['state_str']:^11} | {r['n_d']:^5d} | "
                    f"{r['cfse']:^9.3f} | {r['cfse_per_d']:^8.3f} | {r['mag']:^7.3f} | {r.get('config_note','')[:22]:^22}\n")
        f.write("=" * 165 + "\n")
        f.write(" [IMPORTANT PHYSICAL NOTES]\n")
        f.write("  1. 10Dq_approx = eg_center - t2g_center (Evaluated over full manifold centers; robust to multi-axis tilted octahedra).\n")
        f.write("  2. Coordinate-dependent single-orbital split (Ds, Dt) removed to prevent orientation artifacts.\n")
        f.write("  3. CFSE computed with user-confirmed electron configuration (n_t2g, n_eg).\n")
        f.write("  4. Spin-pairing P derived from exchange splitting across t2g and eg manifolds.\n")
        f.write("=" * 165 + "\n")

    with open(spin_rpt, 'w', encoding='utf-8') as f:
        f.write("=" * 135 + "\n")
        f.write("                     SPIN-RESOLVED eg / t2g MANIFOLD CENTERS\n")
        f.write(f" Window: [{emin:.3f}, {emax:.3f}] eV\n")
        f.write("=" * 135 + "\n")
        f.write(f"{'Atom':^8} | {'Spin':^5} | {'eg_center':^11} | {'t2g_center':^11} | {'10Dq_approx':^12} | "
                f"{'P(t2g)':^9} | {'State':^11}\n")
        f.write("-" * 135 + "\n")
        for r in results:
            p_t2g = r['DW']['t2g_center'] - r['UP']['t2g_center']
            for spin in ['UP', 'DW']:
                s = r[spin]
                pt = f"{p_t2g:.3f}" if spin == 'DW' else "-"
                st = r['state_str'] if spin == 'DW' else "-"
                f.write(f"{r['tag']:^8} | {spin:^5} | {s['eg_center']:^11.3f} | {s['t2g_center']:^11.3f} | "
                        f"{s['10Dq_Oh']:^12.3f} | {pt:^9} | {st:^11}\n")
            f.write("-" * 135 + "\n")
        f.write("=" * 135 + "\n")

    return total_rpt, spin_rpt


def run_cfs_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW CFS: 晶体场分裂 (10Dq_approx) 与 CFSE 分析（流形不变量精简版）")
    print("=" * 90)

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
        print("[+] 成功从 INCAR 自动读取到 DFT+U 参数:")
        for el, p_data in hubbard_info.items():
            if p_data['LDAUU'] > 0:
                print(f"    • {el:<4s}: U = {p_data['LDAUU']:.2f} eV (l = {p_data['LDAUL']})")

    raw = input("\n[?] 请输入目标过渡金属元素 (如 'Fe' 或 'Fe, Co'): ").strip()
    if not raw:
        print("[-] 未输入，退出。")
        return

    targets = [x.strip() for x in re.split(r'[,;\s]+', raw) if x.strip()]
    element_groups = []
    for t in targets:
        matched = next((k for k in elem_order if k.lower() == t.lower()), None)
        if matched:
            element_groups.append((matched, atom_map[matched]))
        else:
            print(f"[-] '{t}' 不在结构中，跳过")

    if not element_groups:
        print("[-] 无有效原子。")
        return

    # 提取 PDOS
    atom_tasks = []
    for el, atoms in element_groups:
        folder = base_dir / f"{el}_pdos"
        folder.mkdir(exist_ok=True)
        for g_idx, tag in atoms:
            dest = folder / f"{tag}_pdos.dat"
            atom_tasks.append((g_idx, tag, dest))
            if dest.exists() and dest.stat().st_size > 0:
                continue
            extract_single_atom_pdos(g_idx, tag, dest, cwd=base_dir)

    print("\n" + "=" * 90)
    print(" 💡 【CFS 能量窗口原则】:")
    print("    • 必须包含导带未占反键峰 (E_max 推荐 +5 ~ +6 eV)，避免截断导致 10Dq 符号倒置")
    print("    • 强共价低自旋体系 (如 PBA Fe-C) 可将 E_min 提高至 -2.50 eV 排除深层配体成键带")
    print("=" * 90)

    emin_in = input("  [?] CFS 能量下限 E_min (eV, 常规弱共价默认 -10.0, 强共价建议 -2.50): ").strip()
    emax_in = input("  [?] CFS 能量上限 E_max (eV, 必须覆盖导带, 回车默认 6.00): ").strip()
    emin = float(emin_in) if emin_in else -10.0
    emax = float(emax_in) if emax_in else 6.00

    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    results = []

    print("\n" + "=" * 90)
    print(" 📋 逐原子能级计算与组态确认")
    print("=" * 90)

    for g_idx, tag, dat_file in atom_tasks:
        if not dat_file.exists():
            continue
        energy, col_names, data = parse_pdos_file(dat_file)
        if energy is None:
            continue

        mag = mag_moments.get(g_idx, 0.0)
        atom_res = {'tag': tag, 'global_idx': g_idx, 'mag': mag, 'total': {}, 'UP': {}, 'DW': {}}
        dos_dict = {'UP': {}, 'DW': {}, 'TOTAL': {}}

        for orb in orbitals:
            up_c, dw_c = find_orbital_cols(col_names, g_idx, orb)
            dos_up = np.abs(data[:, up_c]) if up_c is not None else np.zeros_like(energy)
            dos_dw = np.abs(data[:, dw_c]) if dw_col is not None else np.zeros_like(energy)
            dos_tot = dos_up + dos_dw
            dos_dict['UP'][orb] = dos_up
            dos_dict['DW'][orb] = dos_dw
            dos_dict['TOTAL'][orb] = dos_tot

            for sk, dos in [('total', dos_tot), ('UP', dos_up), ('DW', dos_dw)]:
                c, integ, n_occ = calc_band_center(energy, dos, emin, emax)
                atom_res[sk][orb] = (c, integ, n_occ)

        for sk in ['total', 'UP', 'DW']:
            target = dos_dict['TOTAL'] if sk == 'total' else dos_dict[sk]
            eg_dos = target['dz2'] + target['dx2-y2']
            t2g_dos = target['dxy'] + target['dxz'] + target['dyz']
            eg_c, _, n_eg = calc_band_center(energy, eg_dos, emin, emax)
            t2g_c, _, n_t2g = calc_band_center(energy, t2g_dos, emin, emax)
            atom_res[sk]['eg_center'] = eg_c
            atom_res[sk]['t2g_center'] = t2g_c
            atom_res[sk]['10Dq_Oh'] = eg_c - t2g_c
            atom_res[sk]['n_occ_eg'] = n_eg
            atom_res[sk]['n_occ_t2g'] = n_t2g

        p_t2g = atom_res['DW']['t2g_center'] - atom_res['UP']['t2g_center']
        p_eg = atom_res['DW']['eg_center'] - atom_res['UP']['eg_center']
        p_avg = (p_t2g * 3.0 + p_eg * 2.0) / 5.0
        delta_10dq = atom_res['total']['10Dq_Oh']
        total_d_occ = atom_res['total']['n_occ_t2g'] + atom_res['total']['n_occ_eg']

        n_d_sugg, state_sugg, n_t2g_s, n_eg_s, note = suggest_configuration(
            tag, total_d_occ, mag, p_avg, delta_10dq
        )

        print(f"\n--- 位点 【{tag}】 (#{g_idx}) ---")
        print(f"  10Dq_approx = {delta_10dq:.3f} eV | P_avg ≈ {p_avg:.3f} eV | 局域磁矩 = {mag:.3f} μB")
        print(f"  积分电子占据: n_d ≈ {total_d_occ:.2f} (含RWIGS漏算; eg ≈ {atom_res['total']['n_occ_eg']:.2f}, t2g ≈ {atom_res['total']['n_occ_t2g']:.2f})")
        print(f"  脚本初步建议: n_d = {n_d_sugg}, {state_sugg} (t2g={n_t2g_s}, eg={n_eg_s})")

        user_in = input("  [?] 确认组态？直接回车接受，或自定义 'n_d,HS/LS' (例如 '6,LS' 或 '5,HS'): ").strip()
        if not user_in:
            n_d, state_str, n_t2g, n_eg = n_d_sugg, state_sugg, n_t2g_s, n_eg_s
            config_note = "auto-suggested"
        else:
            try:
                parts = re.split(r'[,;\s]+', user_in)
                n_d = int(parts[0])
                state_str = "High-Spin" if "H" in parts[1].upper() else "Low-Spin"
                if state_str == "Low-Spin":
                    n_t2g, n_eg = min(6, n_d), max(0, n_d - 6)
                else:
                    if n_d <= 3:
                        n_t2g, n_eg = n_d, 0
                    elif n_d <= 5:
                        n_t2g, n_eg = 3, n_d - 3
                    elif n_d <= 7:
                        n_t2g, n_eg = 3 + (n_d - 5), 2
                    else:
                        n_t2g, n_eg = 6, n_d - 6
                config_note = "user-confirmed"
            except Exception:
                n_d, state_str, n_t2g, n_eg = n_d_sugg, state_sugg, n_t2g_s, n_eg_s
                config_note = "auto-suggested (fallback)"

        cfse, cfse_per_d = compute_cfse(n_t2g, n_eg, delta_10dq, p_avg, n_d)
        atom_res.update({
            'p_avg': p_avg, 'state_str': state_str, 'n_d': n_d,
            'cfse': cfse, 'cfse_per_d': cfse_per_d, 'config_note': config_note
        })
        results.append(atom_res)
        print(f"  → 最终采纳: n_d={n_d}, {state_str} → CFSE = {cfse:.3f} eV ({config_note})")

    rpt_tot, rpt_spin = generate_reports(results, emin, emax, cwd=base_dir)

    print("\n" + "=" * 90)
    print(f"[√] 分析大功告成！报告已导出:")
    print(f"    • 晶体场与稳定化能总览 : {rpt_tot.resolve()}")
    print(f"    • 自旋分解中心明细表   : {rpt_spin.resolve()}")
    print("=" * 90)

    print("\n📋 【计算结果预览】")
    print(f"{'Atom':^8} | {'10Dq_approx':^12} | {'Spin State':^11} | {'n_d':^5} | {'CFSE(eV)':^10} | {'CFSE/d':^8} | {'Mag(mu_B)':^10}")
    print("-" * 80)
    for r in results[:12]:
        print(f"{r['tag']:^8} | {r['total']['10Dq_Oh']:^12.3f} | {r['state_str']:^11} | {r['n_d']:^5d} | "
              f"{r['cfse']:^10.3f} | {r['cfse_per_d']:^8.3f} | {r['mag']:^10.3f}")
    print("-" * 80 + "\n")


if __name__ == "__main__":
    run_cfs_workflow(sys.argv[1:])