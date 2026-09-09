# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
from pathlib import Path
import numpy as np

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    try:
        from ase.mep import NEB
    except ImportError:
        from ase.neb import NEB
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import smart_modify_incar


def show_neb_endpoint_diff(is_atoms, fs_atoms, threshold=0.8):
    """诊断初末态 (IS -> FS) 经 MIC 修正后的原子位移分布"""
    diff_mic, _ = find_mic(fs_atoms.get_positions() - is_atoms.get_positions(), is_atoms.get_cell(), is_atoms.get_pbc())
    displacements = np.linalg.norm(diff_mic, axis=1)
    symbols = is_atoms.get_chemical_symbols()

    print("\n" + "=" * 90)
    print(" 📊 VASPFLOW NEB 初末态位移拓扑诊断 (IS ➡️ FS, 周期性 MIC 修正)")
    print("=" * 90)
    print(f" {'Index':^7} | {'Element':^9} | {'dx (Å)':^11} | {'dy (Å)':^11} | {'dz (Å)':^11} | {'|d| (Å)':^11} | {'Role':^14} |")
    print("-" * 90)

    moving_records = []
    skeleton_records = []

    for idx, (sym, disp, d_vec) in enumerate(zip(symbols, displacements, diff_mic)):
        role = "Migrating" if disp >= threshold else "Skeleton"
        record = (idx + 1, sym, d_vec[0], d_vec[1], d_vec[2], disp, role)
        if disp >= threshold:
            moving_records.append(record)
        else:
            skeleton_records.append(record)

    for idx_1b, sym, dx, dy, dz, disp, role in moving_records:
        print(f" {idx_1b:^7d} | {sym:^9} | {dx:^11.4f} | {dy:^11.4f} | {dz:^11.4f} | {disp:^11.4f} | {f'🔥 {role}':^14} |")

    skeleton_records.sort(key=lambda x: x[5], reverse=True)
    if skeleton_records:
        print("-" * 90)
        print("  [骨架微扰参考 (位移前 5 位)]: ")
        for idx_1b, sym, dx, dy, dz, disp, role in skeleton_records[:5]:
            print(f" {idx_1b:^7d} | {sym:^9} | {dx:^11.4f} | {dy:^11.4f} | {dz:^11.4f} | {disp:^11.4f} | {role:^14} |")

    print("-" * 90)
    max_idx = int(np.argmax(displacements))
    print(f"  • 最大位移原子 : #{max_idx + 1} ({symbols[max_idx]}), 位移模长 = {displacements[max_idx]:.4f} Å")
    print(f"  • 显著位移原子 : 共 {len(moving_records)} 个 (阈值 >= {threshold:.2f} Å)")
    if skeleton_records:
        print(f"  • 骨架平均弛豫 : {np.mean([r[5] for r in skeleton_records]):.4f} Å")
    print("=" * 90 + "\n")
    return diff_mic, displacements


def run_neb2_workflow(args=None, auto_mode=False, n_replicas=7, interp_method='linear', spring_val=-5.0, nsw_val=500):
    diff_only_mode = False
    specified_method = None
    clean_args = []

    if args:
        for a in args:
            a_lower = str(a).lower()
            if a_lower in ['diff', '-diff', '--diff']:
                diff_only_mode = True
            elif a_lower in ['idpp', 'linear']:
                specified_method = a_lower
            else:
                clean_args.append(a)

    if clean_args:
        neb_dir = Path(clean_args[0])
    elif Path("IS").exists() and Path("FS").exists():
        neb_dir = Path(".")
    elif Path("neb/IS").exists() and Path("neb/FS").exists():
        neb_dir = Path("neb")
    else:
        neb_dir = Path(".")

    if not neb_dir.exists() or not neb_dir.is_dir():
        print("[-] 错误: 未检测到有效的 NEB 工作空间！")
        sys.exit(1)

    current_origin = Path.cwd()
    os.chdir(neb_dir)
    print("\n======================================================================================")
    print(f" 🧭 VASPFLOW NEB 工作流 (二): 跨周期路径插值控制台 ➡️ [ 工作域: {neb_dir.resolve()} ]")
    print("======================================================================================")

    if not Path("IS").exists() or not Path("FS").exists():
        print("[-] 错误: 工作空间内未检测到标准的端点文件夹 IS 或 FS！")
        os.chdir(current_origin)
        sys.exit(1)

    is_structure = Path("IS/CONTCAR") if (Path("IS/CONTCAR").exists() and Path("IS/CONTCAR").stat().st_size > 0) else Path("IS/POSCAR")
    fs_structure = Path("FS/CONTCAR") if (Path("FS/CONTCAR").exists() and Path("FS/CONTCAR").stat().st_size > 0) else Path("FS/POSCAR")

    if not is_structure.exists() or is_structure.stat().st_size == 0:
        print(f"[-] 致命错误: 未检测到有效的初态结构 {is_structure.resolve()}！")
        os.chdir(current_origin)
        sys.exit(1)

    if not fs_structure.exists() or fs_structure.stat().st_size == 0:
        print(f"[-] 致命错误: 未检测到有效的末态结构 {fs_structure.resolve()}！")
        os.chdir(current_origin)
        sys.exit(1)

    print(f"  [+] 捕获初态结构资产: {is_structure}")
    print(f"  [+] 捕获末态结构资产: {fs_structure}")

    is_atoms = ase_read(str(is_structure))
    fs_atoms = ase_read(str(fs_structure))

    # 执行端点位移诊断
    diff_mic, pbc_displacements = show_neb_endpoint_diff(is_atoms, fs_atoms, threshold=0.8)

    if diff_only_mode:
        print("[√] diff 位移诊断完成，安全退出（未生成/覆盖任何 path 镜像文件）。\n")
        os.chdir(current_origin)
        return

    if not auto_mode:
        n_replicas = int(input("[?] 请输入期望的 NEB 路径总图像数 NUMBER_OF_REPLICA (含端点IS/FS, 默认 7): ").strip() or 7)

    end_folder = f"{n_replicas - 1:02d}"
    images_count = n_replicas - 2

    # 消除跨周期边界撕裂
    fs_atoms.set_positions(is_atoms.get_positions() + diff_mic)

    # 核心：交互式插值方法选择
    if specified_method:
        interp_method = specified_method
        print(f"\n[+] 采用指令指定的插值算法: 【{interp_method.upper()}】")
    elif not auto_mode:
        print("\n" + "-" * 70)
        print(" [插值算法方案选择]")
        print("  [1] Linear : 标准笛卡尔直线插值 (简单稳健，默认)")
        print("  [2] IDPP   : 改进型势能驱动插值 (避免原子重叠碰撞，推荐用于多原子协同扩散)")
        choice = input(" 请选择插值算法序号 (1/2, 回车默认 1): ").strip() or "1"
        interp_method = 'idpp' if choice == '2' else 'linear'
        print(f" -> 已锁定插值算法: 【{interp_method.upper()}】")
        print("-" * 70)

    print(f"\n[*] 正在启动 ASE 【{interp_method.upper()}】 路径矩阵插值计算...")
    images = [is_atoms] + [is_atoms.copy() for _ in range(images_count)] + [fs_atoms]

    neb_obj = NEB(images, method='improvedtangent')
    try:
        neb_obj.interpolate(method=interp_method, mic=False)
    except Exception as e:
        print(f"[-] 提示: {interp_method.upper()} 插值异常 ({e})，已降级为 Linear 笛卡尔模式...")
        images = [is_atoms] + [is_atoms.copy() for _ in range(images_count)] + [fs_atoms]
        neb_obj = NEB(images, method='improvedtangent')
        neb_obj.interpolate(method='linear', mic=False)

    path_base = Path("path")
    path_base.mkdir(exist_ok=True)

    print(f"\n>>> 正在向 path/00 - path/{end_folder} 序列派发镜像结构...")
    for idx in range(n_replicas):
        img_dir = path_base / f"{idx:02d}"
        img_dir.mkdir(parents=True, exist_ok=True)

        if idx == 0:
            shutil.copy2(is_structure, img_dir / "POSCAR")
        elif idx == n_replicas - 1:
            shutil.copy2(fs_structure, img_dir / "POSCAR")
        else:
            ase_write(str(img_dir / "POSCAR"), images[idx], format="vasp", direct=True)

        for f in ["POTCAR", "KPOINTS"]:
            if Path(f"IS/{f}").exists():
                shutil.copy2(f"IS/{f}", img_dir / f)

    for f in ["INCAR", "KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if Path(f"IS/{f}").exists():
            shutil.copy2(f"IS/{f}", path_base / f)

    shutil.copy2(is_structure, path_base / "POSCAR")
    print(f"  [√] 成功向主干路径域分发主参考结构: ./{path_base}/POSCAR")

    if Path("IS/vasp_slurm.sh").exists():
        with open("IS/vasp_slurm.sh", 'r') as sf:
            slurm_lines = sf.readlines()
        modified_slurm = []
        task_pattern = re.compile(r'^(\s*#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\s*=?\s*)(\d+)(.*)')
        for line in slurm_lines:
            match = task_pattern.match(line)
            if match:
                current_tasks = int(match.group(2))
                new_tasks = (current_tasks // images_count) * images_count
                if new_tasks > 0:
                    modified_slurm.append(f"{match.group(1)}{new_tasks}{match.group(3)}\n")
                    print(f"  [+] [算力对齐] 核心数自适应调整: {current_tasks} 核 ➡️ {new_tasks} 核 (确保负载均衡)")
                    continue
            modified_slurm.append(line)
        with open(path_base / "vasp_slurm.sh", 'w') as sf:
            sf.writelines(modified_slurm)

    if not auto_mode:
        spring_val = float(input("\n[?] 请输入 NEB 弹簧力常量 SPRING (默认 -5.0): ").strip() or -5.0)
        nsw_val = int(input("[?] 请输入 NEB 最大离子弛豫步数 NSW (默认 500): ").strip() or 500)

    tags_to_strip = ["IMAGES", "SPRING", "IBRION", "POTIM", "LCLIMB", "ICHAIN", "IOPT", "LWAVE", "LCHARG", "ISIF", "NSW"]
    smart_modify_incar(path_base / "INCAR", {}, to_disable=tags_to_strip)

    neb_template = f"""
# =====================================================================
# 🧭 NEB & CI-NEB Transition State Search Control Block
# =====================================================================
IMAGES = {images_count}         # Number of intermediate images between IS and FS
SPRING = {spring_val:.1f}       # Spring force constant (eV/A^2) connecting replicas
NSW    = {nsw_val}           # Maximum ion steps for NEB optimization
IBRION = 3            # Quick-Min optimizer for standard VASP NEB (or VTST main switch)
POTIM  = 0.05         # Step size for optimization vector scaling
ISIF   = 2            # Fix cell shape/volume, relax atomic positions only
LCHARG = .FALSE.      # Disable CHGCAR output
LWAVE  = .FALSE.      # Disable WAVECAR output

# --- Climbing Image Control ---
LCLIMB = .FALSE.      # .FALSE. -> Standard NEB, .TRUE. -> CI-NEB
"""
    with open(path_base / "INCAR", "a", encoding="utf-8") as f:
        f.write(neb_template)

    print("\n" + "=" * 80)
    print(f"[√] 🎉 NEB 跨周期路径插值环境组装成功！执行区: {path_base.resolve()}/")
    print("=" * 80)
    os.chdir(current_origin)