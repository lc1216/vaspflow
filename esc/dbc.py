# -*- coding: utf-8 -*-
"""
VASPFLOW DBC: 过渡金属 d-带中心分析引擎

分析完整已占据 d 带的一阶矩（标准 d-band center）。窗口构造与积分内核来自
esc/pdos_common.py，与 pbc/bca 共用同一份实现。

【已移除】原先基于"投影 PDOS 的 eg/t2g 中心之差"给出的 10Dq_split。低对称性 /
八面体倾角体系下，在全局笛卡尔框架对投影态密度积分会产生几何投影混叠导致的
虚假分裂（见 docs/README.md 第七节）—— 这正是 cfs.py 存在的理由。在 dbc 里再报
一个同源不可靠的 10Dq，只会与 cfs 的结论互相打架。需要本征 10Dq 请用 `cfs`。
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
)


def extract_single_atom_d_dos(g_idx, tag, dest_file, cwd="."):
    orbitals = ['dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz']
    input_str = "115\n"
    for orb in orbitals:
        input_str += f"{g_idx}\n{orb}\n"
    input_str += "\n"
    src_file = Path(cwd) / "PDOS_USER.dat"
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


def generate_dbc_dynamic_reports(window_results, cwd=".", ref_info=None, win_params=None):
    cwd_path = Path(cwd)
    total_rpt_path = cwd_path / "DBC_REPORT_TOTAL.txt"

    with open(total_rpt_path, 'w', encoding='utf-8') as f:
        f.write("=" * 140 + "\n")
        f.write("                    TRANSITION METAL d-BAND CENTER REPORT\n")
        f.write("=" * 140 + "\n")
        f.write(" Note: d-Center 为窗口内一阶矩 (∫E·ρ / ∫ρ)。本报告不再给出 eg/t2g 中心与 10Dq：\n")
        f.write("       在全局笛卡尔框架对投影态密度积分，会在低对称 / 八面体倾角体系下产生\n")
        f.write("        ~~~~ 需要本征 10Dq 请使用 `cfs`（实空间在位对角化）。\n")
        f.write("=" * 140 + "\n")
        f.write(" [能量轴参考系]\n")
        f.write((format_reference(ref_info) if ref_info else "    (未做能量轴参考系判定)") + "\n")
        f.write("-" * 140 + "\n")
        f.write((format_window_params(win_params) if win_params else "    (未提供窗口参数)") + "\n")
        f.write("=" * 140 + "\n")

        for win in window_results:
            info = win['info']
            res = win['results']
            f.write("\n" + "#" * 140 + "\n")
            f.write(f"  [REGION]: {info['label']}\n")
            f.write(f"  [INTEGRATION RANGE]: E_min = {info['e_min']:.3f} eV  --->  E_max = {info['e_max']:.3f} eV\n")
            f.write("#" * 140 + "\n")
            f.write(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(eV)':^14} | {'N_d(int)':^12} | {'Mag':^8}\n")
            f.write("-" * 140 + "\n")

            for r in res:
                f.write(f"{r['tag']:^8} | {r['global_idx']:^6d} | {r['d_center']:^14.3f} | "
                        f"{r['d_int']:^12.3f} | {r['mag']:^8.3f}\n")

            f.write("-" * 140 + "\n")

        f.write("\n" + "=" * 140 + "\n")
        f.write(" Note: 窗口边界取自零态密度平谷中点；不存在按化学环境硬编码的子带切分点。\n")
        f.write("=" * 140 + "\n")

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

    # POSCAR 解析走共享内核（全仓唯一实现）
    geom = read_poscar_full(poscar_f)
    if geom is None:
        print("[-] 错误: 无法解析 POSCAR（文件缺失或格式异常）。")
        return
    elem_order, atom_map = geom['elements'], geom['atom_map']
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

        # 只求 5 个 d 轨道的总和（含双自旋）。不再分 eg / t2g：那套分组只在局域
        # 八面体轴与全局轴重合时成立，且其唯一用途是产出 10Dq —— 已移除。
        all_d = np.zeros_like(energy)
        for orb in d_orbitals:
            up_col, dw_col = find_orbital_cols(col_names, g_idx, orb)
            if up_col is not None:
                all_d += np.abs(data[:, up_col])
            if dw_col is not None:
                all_d += np.abs(data[:, dw_col])

        sum_total_dos += all_d
        atom_data_cache.append({
            'tag': tag,
            'global_idx': g_idx,
            'mag': mag_moments.get(g_idx, 0.0),
            'd_dos': all_d
        })

    # 若没有任何原子文件可用，sum_total_dos/common_energy 仍是 None；
    # 旧实现在这里 len(None) 直接 TypeError，后面还会把 None 传给 np.min。
    if common_energy is None or sum_total_dos is None:
        print("[-] 错误: 未能解析到任何有效的 PDOS 数据（文件缺失或缺少 #Energy 表头），流程中止。")
        return

    # 能量轴参考系判定：窗口上界硬编码 0.00 eV 隐含"已减费米能"，这里显式校验而不是默默假设
    ref = resolve_energy_reference(common_energy, sum_total_dos,
                                   outcar_path=base_dir / "OUTCAR",
                                   doscar_path=base_dir / "DOSCAR")
    print("\n" + "=" * 95)
    print(" 🧭 【能量轴参考系判定】")
    print(format_reference(ref))
    print("=" * 95)
    if ref['shift']:
        common_energy = common_energy + ref['shift']
        print(f"  [*] 已把能量轴平移 {ref['shift']:+.4f} eV，后续窗口统一按 E − E_F = 0 划定。")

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

    par_in = input("  [?] 其余窗口参数 (格式 k=v,k=v；直接回车用默认): ").strip()
    win_params = active_window_params(parse_param_overrides(par_in))
    print(format_window_params(win_params, indent="      "))

    auto_windows, zero_regions = construct_band_windows(
        common_energy, sum_total_dos, tol=tol, min_gap_width=min_gap_width,
        full_label='Full Occupied d-Band (完整已占据 d-带)', full_type='d-Full',
        cond_label='Frontier Conduction d-Band (前线导带未占据受体带)', cond_type='d-Conduction',
        params=win_params,
    )

    print("\n" + "=" * 95)
    print(f" 🔍 【根据阈值 (DOS <= {tol:.4f}) 探测到的物理平谷/能隙（仅作诊断，不参与切窗）】:")
    print(valley_diagnostics(zero_regions))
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
            sub_res.append({
                'tag': a['tag'],
                'global_idx': a['global_idx'],
                'mag': a['mag'],
                'd_center': cd,
                'd_int': intd,
            })
        window_results.append({'info': win, 'results': sub_res})

    rpt_path = generate_dbc_dynamic_reports(window_results, cwd=base_dir, ref_info=ref,
                                            win_params=win_params)

    print("\n" + "=" * 95)
    print(f"[√] 分析大功告成！报告已导出至: {rpt_path.resolve()}")
    print("=" * 95)

    for win in window_results:
        info = win['info']
        res = win['results']
        print("\n" + "-" * 95)
        print(f" 📌 区域: {info['label']}  |  窗口: [{info['e_min']:.3f}, {info['e_max']:.3f}] eV")
        print("-" * 95)
        print(f"{'Atom':^8} | {'Line#':^6} | {'d-Center(eV)':^14} | {'N_d(int)':^12}")
        print("-" * 60)
        for r in res[:8]:
            print(f"{r['tag']:^8} | {r['global_idx']:^6d} | {r['d_center']:^14.3f} | {r['d_int']:^12.3f}")
        if len(res) > 8:
            print(f"{'...':^95} (共 {len(res)} 条数据，完整见 DBC_REPORT_TOTAL.txt)")
    print("-" * 95 + "\n")


if __name__ == "__main__":
    run_dbc_workflow(sys.argv[1:])
