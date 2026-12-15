# -*- coding: utf-8 -*-
import os
import re
import sys
from pathlib import Path
import numpy as np


def extract_energies_from_text_file(file_path):
    """从 stdout、vasp.log、OSZICAR、OUTCAR 等任意纯文本中流式提取所有离子步的能量"""
    energies = []
    if not file_path.exists() or file_path.stat().st_size == 0:
        return energies

    step_f_pattern = re.compile(r'^\s*\d+\s+F\s*=\s*([-\d\.E\+]+)', re.IGNORECASE)
    general_f_pattern = re.compile(r'\bF\s*=\s*([-\d\.E\+]+)', re.IGNORECASE)
    toten_pattern = re.compile(r'free\s+energy\s+TOTEN\s*=\s*([-\d\.]+)', re.IGNORECASE)

    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            m = step_f_pattern.search(line)
            if m:
                try:
                    energies.append(float(m.group(1)))
                    continue
                except ValueError:
                    pass

            m = toten_pattern.search(line)
            if m:
                try:
                    energies.append(float(m.group(1)))
                    continue
                except ValueError:
                    pass

            if "F=" in line and "E0=" in line:
                m = general_f_pattern.search(line)
                if m:
                    try:
                        energies.append(float(m.group(1)))
                    except ValueError:
                        pass

    return energies


def find_endpoint_energy(endpoint_dir, fallback_name=""):
    """向上追溯提取 IS / FS 两个边界的真实基态收敛能量"""
    search_dirs = [endpoint_dir, Path("..") / endpoint_dir.name, Path(".") / endpoint_dir.name]
    candidates = []

    for s_dir in search_dirs:
        if s_dir.exists():
            candidates.extend([
                s_dir / "vasp.log",
                s_dir / "OSZICAR",
                s_dir / "OUTCAR"
            ])
            candidates.extend(list(s_dir.glob("vasp_*.out")))

    for cand in candidates:
        if cand.exists() and cand.stat().st_size > 0:
            engs = extract_energies_from_text_file(cand)
            if engs:
                return engs[-1], cand

    return None, None


def harvest_image_energies(img_dir, path_root):
    """自适应提取各镜像的离子步能量变化轨迹 (兼容多节点分布式输出)"""
    dir_name = img_dir.name

    if dir_name == "01":
        root_candidates = [path_root / "vasp.log"] + list(path_root.glob("vasp_*.out"))
        for rc in root_candidates:
            if rc.exists() and rc.stat().st_size > 0:
                engs = extract_energies_from_text_file(rc)
                if engs:
                    return engs, rc

    sub_candidates = [
        img_dir / "stdout",
        img_dir / "OSZICAR",
        img_dir / "OUTCAR",
        img_dir / "vasp.log"
    ]
    sub_candidates.extend(list(img_dir.glob("*.log")))
    sub_candidates.extend(list(img_dir.glob("*.out")))

    for sc in sub_candidates:
        if sc.exists() and sc.stat().st_size > 0:
            engs = extract_energies_from_text_file(sc)
            if engs:
                return engs, sc

    return [], None


def run_neb_energy_workflow(args=None):
    """🚀 独立入口：多源流式提取 NEB 阶梯能量收敛表、滑动窗口统计与几何拓扑诊断"""
    base_dir = Path(".")
    is_dir, fs_dir, path_dir = None, None, None

    # 自主探索当前目录层级与端点位置
    if (Path("../IS").exists() or Path("IS").exists()) and any(d.is_dir() and re.match(r'^\d\d$', d.name) for d in base_dir.iterdir()):
        is_dir = Path("../IS") if Path("../IS").exists() else Path("IS")
        fs_dir = Path("../FS") if Path("../FS").exists() else Path("FS")
        path_dir = base_dir
    elif (base_dir / "IS").exists() and (base_dir / "FS").exists():
        is_dir = base_dir / "IS"
        fs_dir = base_dir / "FS"
        path_dir = base_dir / "path" if (base_dir / "path").exists() else base_dir
    else:
        path_dir = base_dir
        is_dir = Path("../IS")
        fs_dir = Path("../FS")

    img_dirs = [d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)]
    img_dirs.sort(key=lambda x: x.name)

    if len(img_dirs) < 2:
        print("[-] 错误: 当前目录下未检测到合规的 NEB 镜像文件夹序列 (00, 01...)！")
        return

    inter_dirs = img_dirs[1:-1]

    win_size = 15
    if args and len(args) > 0:
        for a in args:
            if str(a).isdigit():
                win_size = int(a)
                break

    print(f"[*] 正在向上回溯提取两端基态参考能 (IS / FS)...")
    is_val, is_src = find_endpoint_energy(is_dir, "IS")
    fs_val, fs_src = find_endpoint_energy(fs_dir, "FS")

    if is_val is not None:
        print(f"  [+] 成功锚定 IS 参考能量: {is_val:.6f} eV (来源: {is_src})")
    else:
        print(f"  [-] 警告: 未能提取到 IS 终态能量，将置为 0.0000")
        is_val = 0.0

    if fs_val is not None:
        print(f"  [+] 成功锚定 FS 参考能量: {fs_val:.6f} eV (来源: {fs_src})")
    else:
        print(f"  [-] 警告: 未能提取到 FS 终态能量，将置为 0.0000")
        fs_val = 0.0

    matrix_data = {}
    max_steps = 0

    # 修复缺陷 1: 避免当 inter_dirs 为空时引起 IndexError
    if inter_dirs:
        print(f"\n[*] 正在流式扫描各演化镜像 (01 ~ {inter_dirs[-1].name}) 的分散式标准输出流...")
        for d in inter_dirs:
            engs, src_file = harvest_image_energies(d, path_dir)
            matrix_data[d.name] = engs
            if engs:
                print(f"  [√] 镜像 [{d.name}]: 成功捕获 {len(engs):3d} 个离子步 (捕获自: {src_file.name})")
                if len(engs) > max_steps:
                    max_steps = len(engs)
            else:
                print(f"  [-] 镜像 [{d.name}]: 暂未提取到有效离子步输出。")
    else:
        print("\n[*] 提示: 当前路径仅包含两端端点镜像 (无中间中间镜像)。")

    if max_steps == 0:
        max_steps = 1

    header = f" {'Step':^6} | {'IS (eV)':^12} |"
    for d in inter_dirs:
        header += f" {d.name + ' (eV)':^12} |"
    header += f" {'FS (eV)':^12} | {'Ea_fwd(eV)':^12} | {'Ea_rev(eV)':^12} | {'Shape':^10} |"

    sep_len_main = len(header)
    print("\n" + "=" * sep_len_main)
    print(f" 📊 VASPFLOW NEB 反应路径阶梯能量收敛透视大表 (自适应多节点输出)")
    print("=" * sep_len_main)
    print(header)
    print("-" * sep_len_main)

    all_ea_fwd = []
    all_ea_rev = []
    all_shapes = []

    for step_idx in range(max_steps):
        row_vals = [is_val]
        row_str = f" {step_idx + 1:^6} | {f'{is_val:.4f}':^12} |"

        for d in inter_dirs:
            eng_list = matrix_data[d.name]
            if not eng_list:
                row_str += f" {'N/A':^12} |"
            elif step_idx < len(eng_list):
                v = eng_list[step_idx]
                row_vals.append(v)
                row_str += f" {f'{v:.4f}':^12} |"
            else:
                v = eng_list[-1]
                row_vals.append(v)
                row_str += f" {f'{v:.4f}*':^12} |"

        row_vals.append(fs_val)

        # 修复缺陷 4: 正规物理活化能垒计算（以初态/末态为基准，非峰谷极差）
        max_e = max(row_vals)
        ea_fwd = max(0.0, max_e - is_val)
        ea_rev = max(0.0, max_e - fs_val)
        all_ea_fwd.append(ea_fwd)
        all_ea_rev.append(ea_rev)

        num_peaks, num_valleys = 0, 0
        for i in range(1, len(row_vals) - 1):
            if row_vals[i] > row_vals[i - 1] and row_vals[i] > row_vals[i + 1]:
                num_peaks += 1
            elif row_vals[i] < row_vals[i - 1] and row_vals[i] < row_vals[i + 1]:
                num_valleys += 1

        if num_peaks == 1 and num_valleys == 0:
            shape_str = "Hump"
        elif num_peaks == 0 and num_valleys == 1:
            shape_str = "Valley"
        elif num_peaks > 1 or num_valleys > 0:
            shape_str = "Mixed"
        else:
            shape_str = "Flat"

        all_shapes.append(shape_str)
        row_str += f" {f'{fs_val:.4f}':^12} | {f'{ea_fwd:.4f}':^12} | {f'{ea_rev:.4f}':^12} | {shape_str:^10} |"
        print(row_str)

    print("-" * sep_len_main)

    total_steps = len(all_ea_fwd)
    if total_steps >= win_size:
        last_window = all_ea_fwd[-win_size:]
        mean_last = np.mean(last_window)
        std_last = np.std(last_window)
        amp_last = max(last_window) - min(last_window)

        best_std = float('inf')
        best_window = None
        best_start_idx = 0
        for i in range(total_steps - win_size + 1):
            cur = all_ea_fwd[i : i + win_size]
            c_std = np.std(cur)
            if c_std < best_std:
                best_std, best_window, best_start_idx = c_std, cur, i

        mean_best = np.mean(best_window)
        amp_best = max(best_window) - min(best_window)

        w_type, w_steps, w_mean, w_std, w_amp = 16, 15, 13, 13, 14
        header_summary = f" {'Type':^{w_type}} | {'Steps':^{w_steps}} | {'Mean (eV)':^{w_mean}} | {'Std Dev (eV)':^{w_std}} | {'Amp (eV)':^{w_amp}} |"
        sep_len_summary = len(header_summary)

        print(f"\n📊 正向能垒 (Ea_fwd) 滚动统计面板 (采样步长: {win_size} 步)")
        print("=" * sep_len_summary)
        print(header_summary)
        print("-" * sep_len_summary)
        print(f" {'Last Window':<{w_type}} | {f'{total_steps - win_size + 1}-{total_steps}':^{w_steps}} | {f'{mean_last:.4f}':^{w_mean}} | {f'{std_last:.6f}':^{w_std}} | {f'{amp_last:.4f}':^{w_amp}} |")
        print(f" {'Best Window':<{w_type}} | {f'{best_start_idx + 1}-{best_start_idx + win_size}':^{w_steps}} | {f'{mean_best:.4f}':^{w_mean}} | {f'{best_std:.6f}':^{w_std}} | {f'{amp_best:.4f}':^{w_amp}} |")
        print("=" * sep_len_summary)

    rec_barrier_fwd = all_ea_fwd[-1]
    rec_barrier_rev = all_ea_rev[-1]
    rxn_energy = fs_val - is_val
    rec_shape = all_shapes[-1]
    w_box = max(sep_len_main, 72)
    print(f"\n🎯 过渡态寻径拓扑诊断建议")
    print("=" * w_box)
    print(f"  当前最优演化步数 : Step {total_steps}")
    print(f"  正向活化能垒 Ea  : {rec_barrier_fwd:.4f} eV (TS - IS)")
    print(f"  逆向活化能垒 Er  : {rec_barrier_rev:.4f} eV (TS - FS)")
    print(f"  反应自由能变 ΔE  : {rxn_energy:.4f} eV (FS - IS)")
    print(f"  能带几何拓扑形态 : {rec_shape}")
    print("-" * w_box)
    if rec_shape == "Hump":
        print("  物理评估: 标准单峰过渡态构型，满足经典过渡态扩散特征。")
    elif rec_shape == "Valley":
        print("  物理评估: 检测到深层热力学能量阱，离子极可能落入了中间稳定亚稳态位点。")
    elif rec_shape == "Mixed":
        print("  物理评估: 出现多峰震荡或局域涨落，建议运行 'vaspflow.py conv neb_traj' 排查坐标跳转。")
    print("=" * w_box + "\n")