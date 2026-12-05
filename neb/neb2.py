# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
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


def _node_cpu_total():
    """取本节点 CPU 总核数（优先 scontrol 的 CPUTot，退回 os.cpu_count()）。"""
    cores = os.cpu_count() or 0
    try:
        node = subprocess.run(["hostname", "-s"], capture_output=True, text=True, timeout=10).stdout.strip()
        out = subprocess.run(["scontrol", "show", "node", node or "localhost"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"CPUTot=(\d+)", out)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    return cores


def run_neb2_workflow(args=None, auto_mode=False, n_replicas=7, interp_method='linear',
                      spring_val=-5.0, nsw_val=500, out_dir=None, is_path=None, fs_path=None):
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

    # 分段模式（供 multi_neb 这类逐段推进的流水线使用）：调用方显式给出本段的
    # 起止结构与输出目录。不传时完全保持原有的 IS/FS + path/ 行为。
    if (is_path is None) != (fs_path is None):
        print("[-] 错误: is_path 与 fs_path 必须成对提供！")
        sys.exit(1)
    explicit_endpoints = (is_path is not None) and (fs_path is not None)
    # 必须在 chdir(neb_dir) 之前解析成绝对路径，否则相对路径会以新工作目录为基准
    resolved_is = Path(is_path).expanduser().resolve() if explicit_endpoints else None
    resolved_fs = Path(fs_path).expanduser().resolve() if explicit_endpoints else None
    resolved_out = Path(out_dir).expanduser().resolve() if out_dir is not None else None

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

    if explicit_endpoints:
        is_structure = resolved_is
        fs_structure = resolved_fs
        # 模板资产 (POTCAR/KPOINTS/INCAR/vasp_slurm.sh) 从起点的同级目录取
        template_dir = is_structure.parent
    else:
        if not Path("IS").exists() or not Path("FS").exists():
            print("[-] 错误: 工作空间内未检测到标准的端点文件夹 IS 或 FS！")
            os.chdir(current_origin)
            sys.exit(1)

        is_structure = Path("IS/CONTCAR") if (Path("IS/CONTCAR").exists() and Path("IS/CONTCAR").stat().st_size > 0) else Path("IS/POSCAR")
        fs_structure = Path("FS/CONTCAR") if (Path("FS/CONTCAR").exists() and Path("FS/CONTCAR").stat().st_size > 0) else Path("FS/POSCAR")
        template_dir = Path("IS")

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
        n_replicas_in = input("[?] 请输入期望的 NEB 路径总图像数 NUMBER_OF_REPLICA (含端点IS/FS, 默认 7): ").strip() or "7"
        try:
            n_replicas = int(n_replicas_in)
        except ValueError:
            print(f"[-] 错误: 图像数必须是整数，收到 '{n_replicas_in}'。")
            os.chdir(current_origin)
            return

    # 至少 3 个图像（IS + 至少一个中间态 + FS）；否则 images_count <= 0，
    # 下游 `current_tasks // images_count` 会抛 ZeroDivisionError。
    if n_replicas < 3:
        print(f"[-] 错误: NUMBER_OF_REPLICA 至少为 3（含两端端点），当前为 {n_replicas}。")
        os.chdir(current_origin)
        return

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

    path_base = resolved_out if resolved_out is not None else Path("path")
    path_base.mkdir(parents=True, exist_ok=True)

    print(f"\n>>> 正在向 {path_base.name}/00 - {path_base.name}/{end_folder} 序列派发镜像结构...")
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
            src_f = template_dir / f
            if src_f.exists():
                shutil.copy2(src_f, img_dir / f)

    for f in ["INCAR", "KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        src_f = template_dir / f
        if src_f.exists():
            shutil.copy2(src_f, path_base / f)

    shutil.copy2(is_structure, path_base / "POSCAR")
    print(f"  [√] 成功向主干路径域分发主参考结构: ./{path_base}/POSCAR")

    slurm_src = template_dir / "vasp_slurm.sh"
    if slurm_src.exists():
        with open(slurm_src, 'r') as sf:
            slurm_lines = sf.readlines()
        modified_slurm = []
        task_pattern = re.compile(r'^(\s*#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\s*=?\s*)(\d+)(.*)')
        for line in slurm_lines:
            match = task_pattern.match(line)
            if match:
                current_tasks = int(match.group(2))
                # 实测：VASP 把 MPI rank 分给 IMAGES 个可动像（端点由主 rank 处理），
                # 因此 rank 数必须是 IMAGES 的整数倍，且至少 IMAGES 个。
                # 给 7 个（IMAGES+2）会报 M_divide: can not subdivide 7 nodes by 5。
                n_conf = images_count
                k = max(1, current_tasks // n_conf)
                new_tasks = n_conf * k
                modified_slurm.append(f"{match.group(1)}{new_tasks}{match.group(3)}\n")
                if new_tasks != current_tasks:
                    print(f"  [+] [算力对齐] {current_tasks} 核 ➡️ {new_tasks} 核 "
                          f"= IMAGES({n_conf}) × {k} rank")
                else:
                    print(f"  [i] 核数 {current_tasks} 已是 IMAGES({n_conf}) × {k} rank")
                if k == 1 and n_conf > 1:
                    print(f"      提示: VASP 要求 rank 数是 IMAGES({n_conf}) 的整数倍；"
                          f"建议 --gres=gpu:{n_conf} 与 --cpus-per-task=<每卡线程数>")
                continue
            modified_slurm.append(line)
        # ---- 总核数校验：ntasks × cpus-per-task 不能超过节点核数 ----
        # 超了 Slurm 会一直 PD 且 REASON=PartitionConfig（如 5×32=160 > 128 核）
        cores = _node_cpu_total()
        cpt_now = None
        for line in modified_slurm:
            m = re.match(r'^\s*#SBATCH\s+(?:--cpus-per-task|-c)\s*=?\s*(\d+)', line)
            if m:
                cpt_now = int(m.group(1))
                break
        tasks_now = None
        for line in modified_slurm:
            m = re.match(r'^\s*#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\s*=?\s*(\d+)', line)
            if m:
                tasks_now = int(m.group(1))
                break
        if cores and tasks_now and cpt_now and tasks_now * cpt_now > cores:
            cpt_new = max(1, cores // tasks_now)
            fixed = []
            for line in modified_slurm:
                if re.match(r'^\s*#SBATCH\s+(?:--cpus-per-task|-c)\b', line):
                    line = re.sub(r'(#SBATCH\s+(?:--cpus-per-task|-c)\s*=?\s*)\d+',
                                  rf'\g<1>{cpt_new}', line)
                fixed.append(line)
            modified_slurm = fixed
            print(f"  [+] [核数保护] ntasks {tasks_now} × cpus-per-task {cpt_now} = "
                  f"{tasks_now * cpt_now} 超过节点 {cores} 核 -> cpus-per-task 改为 {cpt_new}"
                  f"（{tasks_now} × {cpt_new} = {tasks_now * cpt_new}）")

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