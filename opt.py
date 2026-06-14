# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

# 从核心工具库中引入基础配置数据库与底层流式编辑引擎
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, smart_modify_incar, TM_DATA

def run_cell_workflow():
    """🚀 VASPFLOW CELL: Automated variable cell relaxation environment setup (ISIF=3)"""
    base_dir = Path(".")
    
    print("\n" + "="*80)
    print(" ⚙️  VASPFLOW Variable Cell Volume Relaxation Workflow Panel (ISIF=3)")
    print("="*80)
    
    # 🛡️ 基础资产自检防线
    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW Error: Master POSCAR file missing from current execution directory!")
        return
        
    print("-" * 80)
    # 🛰️ 核心交互点：动态感应并截断自旋开关
    spin_choice = input("[?] Enable spin polarization for cell relaxation? (y/n, default y): ").strip().lower() or 'y'
    
    if spin_choice == 'y':
        target_folder = "cell"
    else:
        target_folder = "non_spin"
        
    target_dir = base_dir / target_folder
    print(f"[*] Deploying clean variable-cell workspace into: ./{target_folder}/")
    target_dir.mkdir(exist_ok=True)
    
    # 1. 流式分发基础输入资产
    shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
    if (base_dir / "INCAR").exists():
        shutil.copy2(base_dir / "INCAR", target_dir / "INCAR")
    if (base_dir / "vasp_slurm.sh").exists():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
    # 2. 智能提取或回显标准 K-Spacing 步长并一键唤醒 vaspkit 资产组装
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

    print(f"  [*] Invoking vaspkit (103) for automated POTCAR generation inside ./{target_folder}/...")
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    print(f"  [*] Invoking vaspkit (102->2) for KPOINTS generation (K-Spacing: {k_input_val})...")
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{k_input_val}\n", text=True, capture_output=True)
    
    # 3. 解析当前拓扑结构并量身定制 INCAR 覆写配置
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
    
    overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 3, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
    to_disable = []
    
    # 🔥 自适应 1.3 倍 ENCUT 动能截断防线，从根本上杜绝变胞过程中的 Pulay Stress 伪合力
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

    # 4. 根据自旋极化决策，重组或无损剥离输入控制块
    if spin_choice == 'y':
        if p_only_metals:
            overrides['ISPIN'] = 1
            to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        else:
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            if (base_dir / "INCAR").exists():
                try:
                    parent_ldauu = None
                    with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                        ilines = inf.readlines()
                    for iline in ilines:
                        iline_clean = iline.split('#')[0].split('!')[0].strip()
                        if '=' in iline_clean:
                            k, v = map(str.strip, iline_clean.split('=', 1))
                            if k.upper() == 'LDAUU':
                                parent_ldauu = v.split()
                                break
                    if parent_ldauu and len(parent_ldauu) == len(p_elements):
                        for el, u_val_str in zip(p_elements, parent_ldauu):
                            try: shared_u_dict[el] = float(u_val_str)
                            except ValueError: pass
                except Exception:
                    pass
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="CELL-Optimization", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        print(f"  [√] Spin-polarized fully active under ./{target_folder}/INCAR")
    else:
        # 👑 用户绝对控制点：锁定非自旋模式，强力剥离所有磁性及关联 Hubbard 轨道修正
        overrides['ISPIN'] = 1
        to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        print(f"  [√] Non-spin polarized constraints enforced. Stripping all magnetic/Hubbard U tags.")
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=to_disable)
    
    print("=" * 80)
    print(f"[√] 🎉 Variable cell relaxation environment successfully deployed!")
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
            
    # 高精三维 FFT 空间网格完美缝合防线
    grid = get_fft_grid_from_outcar(".")
    
    overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 2, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
    if grid:
        overrides.update(grid)
        print(f"  [√] [FFT Mesh Stitching] Successfully locked parent FFT grid dimensions: {grid}")
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=[])
    print("=" * 80)
    print(f"[√] 🎉 Geometry relaxation environment assembled successfully under ./{target_dir.name}/")
    print("=" * 80 + "\n")