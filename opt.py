# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

# 从核心工具库中引入基础配置数据库与底层流式编辑引擎
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, TM_DATA, smart_modify_incar

def run_cell_workflow(args=None):
    """🚀 VASPFLOW CELL: Automated variable cell relaxation environment setup (ISIF=3)"""
    base_dir = Path(".")
    
    print("\n" + "="*80)
    print(" ⚙️  VASPFLOW Variable Cell Volume Relaxation Workflow Panel (ISIF=3)")
    print("="*80)
    
    # 🛡️ 基础资产自检防线
    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW Error: Master POSCAR file missing from current execution directory!")
        return
        
    # 🔍 解析传入的指令参数，判断是否开启原地无文件级就地熔炼模式
    is_non_file = args and "non_file" in [a.lower() for a in args]
    
    # 🔒 安全防线：如果是原地熔炼模式，必须在 vaspkit 覆盖前把当前路径下的原装输入资产加载快照备份
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU':
                        parent_ldauu_vals = v.split()
                        break
        except Exception:
            pass

    k_input_val = "0.04"
    if (base_dir / "KPOINTS").exists():
        try:
            with open(base_dir / "KPOINTS", 'r', encoding='utf-8', errors='ignore') as kf:
                first_line = kf.readline()
            match = re.search(r"K-Spacing\s+Value\s+to\s+Generate\s+K-Mesh:\s*([\d\.]+)", first_line, re.IGNORECASE)
            if match:
                k_input_val = match.group(1).strip()
        except Exception:
            pass

    print("-" * 80)
    # 1. 动态感应并截断自旋开关
    spin_choice = input("[?] Enable spin polarization for cell relaxation? (y/n, default y): ").strip().lower() or 'y'
    
    # 2. 分支控制：确定具体的执行目标靶向路径
    if is_non_file:
        target_dir = base_dir
        print(f"[*] 🚀 [NON_FILE 模式激活] 将直接在当前路径下原位生成并覆盖相关计算输入文件。")
    else:
        if spin_choice == 'y':
            target_folder = "cell"
        else:
            target_folder = "non_spin"
        target_dir = base_dir / target_folder
        print(f"[*] Deploying clean variable-cell workspace into: ./{target_folder}/")
        target_dir.mkdir(exist_ok=True)
        shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
        if (base_dir / "vasp_slurm.sh").exists():
            shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
    # 3. 唤醒 vaspkit 管道流 (01 -> 101 -> MGPUSR) 原位熔炼高度结构化的初始 INCAR 骨架
    print(f"  [*] Invoking vaspkit pipeline (01->101->MGPUSR) to forge structured base INCAR...")
    subprocess.run(['vaspkit'], cwd=target_dir, input="01\n101\nMGPUSR\n", text=True, capture_output=True)
    
    print(f"  [*] Invoking vaspkit (103) for automated POTCAR generation...")
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    print(f"  [*] Invoking vaspkit (102->2) for KPOINTS generation (K-Spacing: {k_input_val})...")
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{k_input_val}\n", text=True, capture_output=True)
    
    # 4. 🎛️ 全面接管高阶计算收敛参数与对称性控制的交互向导
    print("-" * 80)
    print(" 🕹️  VASPFLOW CELL CONVERGENCE PARAMETER INTERACTIVE MESH (Press Enter for Default)")
    print("-" * 80)
    
    user_algo  = input("  -> Enter ALGO electronic optimizer (Normal/Fast/VeryFast, default Normal): ").strip() or "Normal"
    user_nelm  = input("  -> Enter max electronic SCF steps NELM (default 200): ").strip() or "200"
    user_nsw   = input("  -> Enter max ionic steps NSW (default 200): ").strip() or "200"
    user_ediff = input("  -> Enter electronic convergence threshold EDIFF (default 1E-05): ").strip() or "1E-05"
    user_ediffg = input("  -> Enter ionic force convergence threshold EDIFFG (default -3E-02): ").strip() or "-3E-02"
    user_isym  = input("  -> Enter symmetry control ISYM (0=none, 2=GGA, 3=hybrids, default 0): ").strip() or "0"
    # 👑 核心改动：LREAL 交互向导挂载，默认值死锁为 Auto
    user_lreal = input("  -> Enter LREAL projection operators (Auto/.FALSE./.TRUE., default Auto): ").strip() or "Auto"
    print("-" * 80)

    # 5. 解析目标拓扑结构并量身定制 INCAR 覆写配置字典
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
    
    overrides = {
        'IBRION': 2,
        'ISIF': 3,
        'ALGO': user_algo,
        'NELM': int(user_nelm),
        'NSW': int(user_nsw),
        'EDIFF': user_ediff,
        'EDIFFG': user_ediffg,
        'ISYM': int(user_isym),
        'LREAL': user_lreal  # 完美的注入覆盖
    }
    to_disable = []
    
    # 自适应 1.3 倍 ENCUT 动能截断防线
    potcar_path = target_dir / "POTCAR"
    if potcar_path.exists():
        enmax_vals = []
        with open(potcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "ENMAX" in line:
                    match = re.search(r"ENMAX\s*=\s*([\d\.]+)", line)
                    if match:
                        enmax_vals.append(float(match.group(1)))
        if enmax_vals:
            max_enmax = max(enmax_vals)
            overrides['ENCUT'] = int(max_enmax * 1.3)
            print(f"  [√] [ENCUT Adaptive] Max ENMAX = {max_enmax} eV. Set ENCUT to {overrides['ENCUT']} eV (1.3x).")

    # 6. 根据自旋极化决断，对生成的 INCAR 实施分支多写或彻底清空
    if spin_choice == 'y':
        if p_only_metals:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        else:
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            if parent_ldauu_vals and len(parent_ldauu_vals) == len(p_elements):
                for el, u_val_str in zip(p_elements, parent_ldauu_vals):
                    try: shared_u_dict[el] = float(u_val_str)
                    except ValueError: pass
                    
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="CELL-Optimization", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        print(f"  [√] Spin-polarized fully active under INCAR.")
    else:
        overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        print(f"  [√] Non-spin polarized constraints enforced. Stripping all magnetic/Hubbard U tags.")
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=to_disable)
    
    print("=" * 80)
    print(f"[√] 🎉 Variable cell relaxation environment successfully deployed!")
    if is_non_file:
        print(f"    👉 Workspace Target Location: Current Directory (In-place)")
    else:
        print(f"    👉 Workspace Target Location: ./{target_folder}/")
    print("=" * 80 + "\n")


def run_geo_workflow():
    """🚀 VASPFLOW GEO: Fixed-cell geometry ionic relaxation environment setup (ISIF=2)"""
    base_dir = Path(".")
    target_dir = base_dir / "geo"
    
    print("\n" + "="*80)
    print(f" ⚙️  VASPFLOW Geometry Optimization Workflow -> [ Target Workspace: ./{target_dir.name}/ ]")
    print("="*80)
    
    if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
        src_structure = base_dir / "CONTCAR"
        print(f"  [+] Found high-quality structural asset from previous run: ./CONTCAR")
    elif (base_dir / "POSCAR").exists():
        src_structure = base_dir / "POSCAR"
        print(f"  [-] Warning: CONTCAR not found. Falling back to initial structure: ./POSCAR")
    else:
        print("[-] VASPFLOW Error: No valid POSCAR or CONTCAR found in the current directory!")
        return
        
    target_dir.mkdir(exist_ok=True)
    shutil.copy2(src_structure, target_dir / "POSCAR")
    print(f"  [√] Structure deployment completed: ./{target_dir.name}/POSCAR")
    
    for f in ["POTCAR", "KPOINTS", "INCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists():
            shutil.copy2(base_dir / f, target_dir / f)
            
    # 👑 核心改动：全面将 GEO 固定单胞结构弛豫的收敛控制台升级为手动交互矩阵，完全看齐 cell
    print("-" * 80)
    print(" 🕹️  VASPFLOW GEO CONVERGENCE PARAMETER INTERACTIVE MESH (Press Enter for Default)")
    print("-" * 80)
    
    user_algo  = input("  -> Enter ALGO electronic optimizer (Normal/Fast/VeryFast, default Normal): ").strip() or "Normal"
    user_nelm  = input("  -> Enter max electronic SCF steps NELM (default 200): ").strip() or "200"
    user_nsw   = input("  -> Enter max ionic steps NSW (default 500): ").strip() or "500"  # GEO默认步数通常略高
    user_ediff = input("  -> Enter electronic convergence threshold EDIFF (default 1E-05): ").strip() or "1E-05"
    user_ediffg = input("  -> Enter ionic force convergence threshold EDIFFG (default -3E-02): ").strip() or "-3E-02"
    user_isym  = input("  -> Enter symmetry control ISYM (0=none, 2=GGA, 3=hybrids, default 2): ").strip() or "2"  # GEO默认保留高对称加速
    user_lreal = input("  -> Enter LREAL projection operators (Auto/.FALSE./.TRUE., default Auto): ").strip() or "Auto"
    print("-" * 80)
            
    grid = get_fft_grid_from_outcar(".")
    
    overrides = {
        'IBRION': 2,
        'ISIF': 2,
        'ALGO': user_algo,
        'NELM': int(user_nelm),
        'NSW': int(user_nsw),
        'EDIFF': user_ediff,
        'EDIFFG': user_ediffg,
        'ISYM': int(user_isym),
        'LREAL': user_lreal
    }
    
    if grid:
        overrides.update(grid)
        print(f"  [√] [FFT Mesh Stitching] Successfully locked parent FFT grid dimensions: {grid}")
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=[])
    print("=" * 80)
    print(f"[√] 🎉 Geometry relaxation environment assembled successfully under ./{target_dir.name}/")
    print("=" * 80 + "\n")