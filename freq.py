# -*- coding: utf-8 -*-
import os
import sys
import shutil
import subprocess
import numpy as np
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.geometry import find_mic
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import (parse_poscar, get_fft_grid_from_outcar, smart_modify_incar,
                  get_inherited_algo)
from external import run_vaspkit
from ui import TaskSubmitter


def analyze_system_geometry(atoms):
    """
    分析晶胞几何特征：
    1. 判断是孤立分子体系还是表面 Slab 体系；
    2. 若是表面，识别真空层法向轴 (x/y/z)；
    3. 利用密度梯度识别表面的吸附质原子。
    """
    cell = atoms.get_cell()
    pos = atoms.get_positions()
    total_atoms = len(atoms)

    # 扫描三轴真空空隙
    axis_names = ['x', 'y', 'z']
    gaps = []
    for i in range(3):
        coords_i = np.sort(pos[:, i])
        cell_l = np.linalg.norm(cell[i])
        max_internal = np.max(np.diff(coords_i)) if len(coords_i) > 1 else 0.0
        p_gap = (coords_i[0] + cell_l) - coords_i[-1]
        gaps.append(max(max_internal, p_gap))

    # 若三轴均有显著真空 (> 6.0 A)，视为孤立分子
    vacuum_axes = [i for i, g in enumerate(gaps) if g > 6.0]
    if len(vacuum_axes) >= 3:
        return "molecule", None, list(range(total_atoms)), []

    # 表面体系：取真空最大的轴为法向轴
    vac_axis = int(np.argmax(gaps))
    vac_axis_name = axis_names[vac_axis]

    coords = pos[:, vac_axis]
    min_c, max_c = np.min(coords), np.max(coords)

    bins = np.arange(min_c - 0.1, max_c + 1.0, 0.5)
    counts, edges = np.histogram(coords, bins=bins)

    nonzero_bins = np.where(counts > 0)[0]
    if len(nonzero_bins) == 0:
        return "surface", vac_axis, [], list(range(total_atoms))

    top_bin_idx = nonzero_bins[-1]
    top_edge = edges[top_bin_idx + 1]

    adsorbate_indices = []
    for idx, c in enumerate(coords):
        if c >= top_edge - 2.8:
            adsorbate_indices.append(idx)

    if len(adsorbate_indices) >= total_atoms or len(adsorbate_indices) == 0:
        adsorbate_indices = [int(np.argmax(coords))]

    substrate_indices = [i for i in range(total_atoms) if i not in adsorbate_indices]
    return "surface", vac_axis, adsorbate_indices, substrate_indices


def find_bonded_substrate_atoms(atoms, adsorbate_indices, substrate_indices, cutoff=2.3):
    """搜索与吸附质成键的基底第一层原子 (使用 MIC 周期性最小间距)"""
    cell = atoms.get_cell()
    pbc = atoms.get_pbc()
    positions = atoms.get_positions()
    bonded_sub = set()

    for ads_idx in adsorbate_indices:
        p_ads = positions[ads_idx]
        for sub_idx in substrate_indices:
            p_sub = positions[sub_idx]
            diff_mic, _ = find_mic(p_sub - p_ads, cell, pbc)
            dist = np.linalg.norm(diff_mic)
            if dist <= cutoff:
                bonded_sub.add(sub_idx)

    return sorted(list(bonded_sub))


def write_freq_poscar(output_path, atoms, free_indices, comment="Frequency Analysis Structure"):
    """导出包含 Selective Dynamics 的振动分析 POSCAR"""
    cell = atoms.get_cell()
    symbols = atoms.get_chemical_symbols()
    coords = atoms.get_positions()

    element_order = []
    counts_dict = {}
    for s in symbols:
        if s not in counts_dict:
            element_order.append(s)
            counts_dict[s] = 0
        counts_dict[s] += 1
    counts = [counts_dict[e] for e in element_order]

    sorted_indices = []
    for el in element_order:
        for idx, s in enumerate(symbols):
            if s == el:
                sorted_indices.append(idx)

    free_set = set(free_indices)

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"{comment}\n")
        f.write("1.0\n")
        for vec in cell:
            f.write(f"  {vec[0]:21.16f} {vec[1]:21.16f} {vec[2]:21.16f}\n")
        f.write("  " + "  ".join(element_order) + "\n")
        f.write("  " + "  ".join(map(str, counts)) + "\n")
        f.write("Selective dynamics\n")
        f.write("Cartesian\n")
        for idx in sorted_indices:
            coord = coords[idx]
            flag = "T   T   T" if idx in free_set else "F   F   F"
            f.write(f"  {coord[0]:21.16f} {coord[1]:21.16f} {coord[2]:21.16f}   {flag}\n")


def run_freq_workflow(args=None):
    """🚀 VASPFLOW FREQ: 体系自适应识别、选择性振动自由度分配与频率计算构建"""
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "freq"
    target_dir = base_dir / target_folder

    print("\n" + "=" * 90)
    print(f" 🎵 VASPFLOW FREQ: 振动频率与热力学自由能环境构建 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 90)

    if not ASE_AVAILABLE:
        print("[-] 错误: 频率分析模块强依赖 ASE 库，请先安装: pip install ase")
        return

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构！")
        return

    print(f"[*] 载入输入母版构型: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    total_atoms = len(atoms)

    sys_type, vac_axis, adsorbate_idx, substrate_idx = analyze_system_geometry(atoms)
    free_atoms_indices = []

    if sys_type == "molecule":
        print(f"\n[+] 【孤立分子/团簇体系】检出 (三维真空环境):")
        print(f"    • 全晶胞共包含 {total_atoms} 个原子，全部放开振动自由度 (T T T)。")
        free_atoms_indices = list(range(total_atoms))

    else:
        axis_str = ['X', 'Y', 'Z'][vac_axis]
        ads_labels = [f"{atoms[i].symbol}{i+1}" for i in adsorbate_idx]
        print(f"\n[+] 【表面吸附 Slab 体系】检出 (真空层指向: {axis_str} 轴):")
        print(f"    • 自动识别吸附质原子 ({len(adsorbate_idx)} 个): {', '.join(ads_labels)}")
        print(f"    • 基底原子数: {len(substrate_idx)} 个")

        print("\n" + "-" * 75)
        print(" 🕹️  基底选择性固定振动策略选择:")
        print("  [1] 完全固定基底 (推荐: 仅允许吸附分子振动，消除基底虚频与热力学噪声)")
        print("  [2] 微调放开表层 (放开吸附分子 + 直接与其成键的基底第一层原子)")
        print("-" * 75)
        mode_choice = input("  请选择方案序号 (1/2, 回车默认 1): ").strip() or "1"

        if mode_choice == "2":
            cutoff_in = input("  [?] 请输入成键判定截断距离 (单位 Å, 回车默认 2.3): ").strip() or "2.3"
            bonded_sub = find_bonded_substrate_atoms(atoms, adsorbate_idx, substrate_idx, cutoff=float(cutoff_in))
            free_atoms_indices = sorted(adsorbate_idx + bonded_sub)
            bonded_labels = [f"{atoms[i].symbol}{i+1}" for i in bonded_sub]
            print(f"  [√] 成功检索到 {len(bonded_sub)} 个成键基底原子: {', '.join(bonded_labels)}")
            print(f"  [√] 最终放开振动原子总数: {len(free_atoms_indices)} 个 (吸附分子 + 成键基底)")
        else:
            free_atoms_indices = adsorbate_idx
            print(f"  [√] 策略应用: 彻底冻结全部基底，仅放开吸附质 {len(adsorbate_idx)} 个原子振动。")

    target_dir.mkdir(parents=True, exist_ok=True)
    out_poscar = target_dir / "POSCAR"
    write_freq_poscar(
        output_path=out_poscar,
        atoms=atoms,
        free_indices=free_atoms_indices,
        comment=f"VASPFLOW Freq - {len(free_atoms_indices)}/{total_atoms} free atoms"
    )
    print(f"\n[+] 结构已写入: ./{target_folder}/POSCAR (含精确 Selective dynamics 标记)")

    for f in ["POTCAR", "KPOINTS", "vasp_slurm.sh"]:
        if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
            shutil.copy2(base_dir / f, target_dir / f)

    if not (target_dir / "POTCAR").exists():
        ok, msg = run_vaspkit(target_dir, "103\n")
        if not ok:
            print(f"  [!] vaspkit 生成 POTCAR 失败: {msg}")

    dest_incar = target_dir / "INCAR"
    if (base_dir / "INCAR").exists():
        shutil.copy2(base_dir / "INCAR", dest_incar)
    else:
        dest_incar.touch()

    inherited_algo = get_inherited_algo()
    freq_overrides = {
        'PREC': 'Accurate',
        'IBRION': 5,
        'POTIM': 0.015,
        'NFREE': 2,
        'NSW': 1,
        'EDIFF': '1E-06',
        'ALGO': inherited_algo,
        'LWAVE': '.FALSE.',
        'LCHARG': '.FALSE.'
    }

    grid = get_fft_grid_from_outcar(".")
    if grid:
        freq_overrides.update(grid)

    to_disable = [
        'ISIF', 'EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB',
        'ICHAIN', 'IOPT', 'MDALGO', 'SMASS', 'TEBEG', 'TEEND',
        'LVTOT', 'LVHAR'
    ]
    smart_modify_incar(dest_incar, freq_overrides, to_disable=to_disable)
    print(f"[√] 频率计算专用 INCAR 配置完成 (已激活 IBRION=5, POTIM=0.015, NFREE=2, NSW=1, EDIFF=1E-6)")

    print("\n" + "=" * 90)
    print(f"[√] 🎉 频率计算环境准备就绪！执行目录: {target_dir.resolve()}/")
    print(f"    💡 计算收敛后，可使用以下方案一键提取自由能修正 (ZPE, H_thermal, -TS):")
    print(f"       👉 cd ./{target_folder} && vaspkit -task 501  (吸附质热力学修正)")
    print(f"       👉 cd ./{target_folder} && vaspkit -task 502  (气态分子自由能修正)")
    print("=" * 90)

    # 统一使用 TaskSubmitter 提交
    slurm_script = target_dir / "vasp_slurm.sh"
    if slurm_script.exists():
        if TaskSubmitter.confirm_submit("\n[?] 是否立即调用 sbatch 提交该作业？ (y/n, 回车默认 y): "):
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="Frequency Calculation")
    return 0
