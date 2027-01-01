# -*- coding: utf-8 -*-
"""
VASPFLOW BCA: 过渡金属 d 带中心 与 配体 p 带中心 的能级错位分析

给出每个 TM 位点的 d 带中心与各配体元素 p 带中心之差 Δ_CT(d−p)，即
Zaanen–Sawatzky–Allen 图意义上的电荷转移能代理量。窗口构造与积分内核来自
esc/pdos_common.py，与 pbc/dbc 共用同一份实现。

【已移除】原先按 |Δ| 的 0.85 / 1.50 eV 阈值给位点贴
"Strong Covalent / Moderate Covalency / Deep-Weak Coupling" 标签。那两个阈值是
体系相关的经验数；而且把"能级错位"直接等同于"共价性"在概念上并不成立
（共价性应由 COHP/COOP 积分或杂化矩阵元度量）。现在只如实输出 Δ_CT 数值。
"""

import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path
from external import run_vaspkit

from .pdos_common import (
    has_content as _has_content,
    integrate_curve,
    parse_outcar_last_magnetic_moments,
    parse_incar_hubbard,
    parse_pdos_file,
    find_orbital_cols,
    detect_zero_dos_midpoints,
    construct_band_windows,
    valley_diagnostics,
    calc_band_moments,
    resolve_energy_reference,
    format_reference,
    active_window_params,
    parse_param_overrides,
    format_window_params,
    read_poscar_full,
    mic_distance,
)


def extract_single_atom_dos(g_idx, tag, dest_file, orbitals, cwd="."):
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    src_file = Path(cwd) / "PDOS_USER.dat"
    # 避免调用失败时误读上一次残留的 PDOS_USER.dat
    if src_file.exists():
        src_file.unlink()
    ok, msg = run_vaspkit(cwd, input_str)
    if not ok:
        print(f"[-] 错误: VASPKIT 提取原子 {tag} (#{g_idx}) 失败: {msg}")
        return False
    if not src_file.exists() or src_file.stat().st_size == 0:
        print(f"[-] 错误: VASPKIT 提取原子 {tag} (#{g_idx}) 失败！")
        return False
    shutil.copy2(src_file, dest_file)
    return True


def build_neighbor_map(atom_map, tm_elements, lig_elements, cart, lattice, r_cut):
    """为每个 TM 原子列出它在 R_cut 内的近邻配体原子。

    返回 {tm_tag: {lig_elem: [lig_tag, ...]}}。坐标不可用时返回 {}（调用方退回元素级平均）。
    """
    neighbor_map = {}
    if lattice is None or cart is None:
        return neighbor_map
    for tm in tm_elements:
        for a in atom_map.get(tm, []):
            near = {}
            for lig in lig_elements:
                for la in atom_map.get(lig, []):
                    try:
                        d = mic_distance(cart[a['global_idx'] - 1], cart[la['global_idx'] - 1], lattice)
                    except Exception:
                        continue
                    if d <= r_cut:
                        near.setdefault(lig, []).append(la['tag'])
            neighbor_map[a['tag']] = near
    return neighbor_map


def generate_multi_window_bca_reports(window_results, cwd=".", ref_info=None, win_params=None):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "BCA_REPORT_TOTAL.txt"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 160 + "\n")
        f.write("        TM d-BAND CENTER  vs  LIGAND p-BAND CENTER   (Δ_CT ENERGY OFFSET REPORT)\n")
        f.write("=" * 160 + "\n")
        f.write(" Note: Δ_CT(d−p) = ε_d − ε_p 是金属/配体的能级错位，即 Zaanen–Sawatzky–Allen\n")
        f.write("       图意义上的电荷转移能代理量。它**不是**共价性的直接度量（共价性应由\n")
        f.write("       COHP/COOP 积分或杂化矩阵元给出），因此这里不再按 Δ 的绝对阈值给位点贴\n")
        f.write("       \"强共价 / 中等 / 弱耦合\" 标签 —— 那类阈值是体系相关的经验数。\n")
        f.write("       粒度: TM 侧逐原子；配体侧取**该 TM 位点在 R_cut 内的配体原子平均**\n")
        f.write("       （Ligand 列的 _xN 即参与平均的配体原子数；_elemmean 表示退回了元素级平均，\n")
        f.write("        此时两侧粒度不一致，Δ_CT 只能粗略参考）。\n")
        f.write("=" * 160 + "\n")
        f.write(" [能量轴参考系]\n")
        f.write((format_reference(ref_info) if ref_info else "    (未做能量轴参考系判定)") + "\n")
        f.write("-" * 160 + "\n")
        f.write((format_window_params(win_params) if win_params else "    (未提供窗口参数)") + "\n")
        f.write("=" * 160 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 160 + "\n")
            f.write(f"  [REGION]: {info['label']}\n")
            f.write(f"  [INTEGRATION RANGE]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV\n")
            f.write("#" * 160 + "\n")
            f.write(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(eV)':^14} | {'p-Center(eV)':^14} | {'Δ_CT(d-p)':^12} | "
                    f"{'N_d(int)':^10} | {'N_p(int)':^10} | {'Hubbard U':^10}\n")
            f.write("-" * 160 + "\n")

            for r in res:
                u_str = f"{r['u_val']:.2f}" if r['u_val'] > 0 else "-"
                delta_ct = r['d_center'] - r['p_center']
                f.write(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center']:^14.3f} | {r['p_center']:^14.3f} | {delta_ct:^12.3f} | "
                        f"{r['d_int']:^10.3f} | {r['p_int']:^10.3f} | {u_str:^10}\n")

            f.write("-" * 160 + "\n")

        f.write("\n" + "=" * 160 + "\n")
        f.write(" Note: 窗口边界取自零态密度平谷中点；不存在按化学环境硬编码的子带切分点。\n")
        f.write("=" * 160 + "\n")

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

    # POSCAR 解析走共享内核（全仓唯一实现）
    geom = read_poscar_full(poscar_f)
    if geom is None:
        print("[-] 错误: 无法解析 POSCAR（文件缺失或格式异常）。")
        return
    elem_order, atom_map = geom['elements'], geom['atom_map']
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

    # 近邻配对：让配体侧与 TM 侧处在**同一粒度**。
    # 旧实现是"逐原子 d 带中心"减"整类配体的元素平均 p 带中心"，两个数粒度不同，
    # 相减之后没有明确的物理对应物。这里改成：每个 TM 位点只与它自己在 R_cut 内
    # 的那些配体原子求平均比较。
    lattice, cart = geom['lattice'], geom['cart_coords']
    cut_in = input("  [?] TM–配体近邻截断 R_cut (Å, 回车默认 3.00): ").strip()
    try:
        r_cut = float(cut_in) if cut_in else 3.00
    except ValueError:
        r_cut = 3.00

    neighbor_map = build_neighbor_map(atom_map, tm_elements, lig_elements, cart, lattice, r_cut)
    if neighbor_map:
        n_pairs = sum(len(v) for near in neighbor_map.values() for v in near.values())
        print(f"    • 近邻配对: R_cut = {r_cut:.2f} Å，共 {n_pairs} 对 TM–配体原子接触")
    else:
        print("    [!] 提示: 无法解析 POSCAR 的晶格/坐标，配体侧将退回元素级平均"
              "（此时两侧粒度不一致，请谨慎解读 Δ_CT）。")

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

    # 能量轴参考系判定：窗口上界硬编码 0.00 eV 隐含"已减费米能"，这里显式校验而不是默默假设
    ref = resolve_energy_reference(energy, sum_pdos, outcar_path=base_dir / "OUTCAR",
                                   doscar_path=base_dir / "DOSCAR")
    print("\n" + "=" * 95)
    print(" 🧭 【能量轴参考系判定】")
    print(format_reference(ref))
    print("=" * 95)
    if ref['shift']:
        energy = energy + ref['shift']
        print(f"  [*] 已把能量轴平移 {ref['shift']:+.4f} eV，后续窗口统一按 E − E_F = 0 划定。")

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

    par_in = input("  [?] 其余窗口参数 (格式 k=v,k=v；直接回车用默认): ").strip()
    win_params = active_window_params(parse_param_overrides(par_in))
    print(format_window_params(win_params, indent="      "))

    auto_windows, zero_regions = construct_band_windows(
        energy, sum_pdos, tol=tol, min_gap_width=min_gap_width,
        full_label='Full Occupied Valence Band (完整已占据价带)', full_type='Valence-Full',
        cond_label='Frontier Conduction Band (前线导带未占据受体带)', cond_type='Conduction-Frontier',
        params=win_params,
    )

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙（仅作诊断，不参与切窗）】:")
    print(valley_diagnostics(zero_regions))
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
            u_val = hubbard_info.get(tm, {}).get('U_eff', 0.0)

            for a_tag, a_data in tm_data_cache[tm].items():
                c_d, int_d = calc_band_moments(energy, a_data['dos'], w_min, w_max)

                # 配体侧优先取"该 TM 位点近邻"的配体原子平均（与 d 侧同粒度）
                near_tags = neighbor_map.get(a_tag, {}).get(lig, [])
                centers, occs = [], []
                for lt in near_tags:
                    ld = lig_data_cache.get(lig, {}).get(lt)
                    if not ld:
                        continue
                    cc, oo = calc_band_moments(energy, ld['dos'], w_min, w_max)
                    centers.append(cc)
                    occs.append(oo)
                valid_near = [c for c in centers if not np.isnan(c)]

                if valid_near:
                    p_center = float(np.mean(valid_near))
                    p_int = float(np.mean(occs)) if occs else 0.0
                    lig_tag = f"<{lig}>_x{len(valid_near)}"
                else:
                    # 该 TM 在 R_cut 内没有此配体（或坐标不可用）-> 退回元素级平均并明确标注
                    p_center = lig_mean_stats[lig]['p_center']
                    p_int = lig_mean_stats[lig]['p_int']
                    lig_tag = f"<{lig}>_elemmean"

                res_list.append({
                    'tm_tag': a_tag,
                    'lig_tag': lig_tag,
                    'd_center': c_d,
                    'p_center': p_center,
                    'd_int': int_d,
                    'p_int': p_int,
                    'u_val': u_val
                })

        window_results.append({'info': win, 'results': res_list})

    rpt_path = generate_multi_window_bca_reports(window_results, cwd=base_dir, ref_info=ref,
                                                 win_params=win_params)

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
        print(f"{'TM-Site':^10} | {'Ligand':^10} | {'d-Center(eV)':^14} | {'p-Center(eV)':^14} | {'Δ_CT(d-p)':^12} | {'N_d(int)':^10} | {'N_p(int)':^10}")
        print("-" * 105)
        for r in res[:8]:
            delta_ct = r['d_center'] - r['p_center']
            print(f"{r['tm_tag']:^10} | {r['lig_tag']:^10} | {r['d_center']:^14.3f} | {r['p_center']:^14.3f} | {delta_ct:^12.3f} | {r['d_int']:^10.3f} | {r['p_int']:^10.3f}")
        if len(res) > 8:
            print(f"{'...':^105} (共 {len(res)} 条位点数据，完整见 BCA_REPORT_TOTAL.txt)")

    print("-" * 105 + "\n")


if __name__ == "__main__":
    run_bca_workflow(sys.argv[1:])
