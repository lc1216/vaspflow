# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    import spglib
    import numpy as np
    ASE_SPGLIB_AVAILABLE = True
except ImportError:
    ASE_SPGLIB_AVAILABLE = False

# 从核心工具库中引入基础配置数据库与底层流式编辑引擎
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, TM_DATA, smart_modify_incar


def deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals=None):
    """🔒 VASPFLOW Core Helper: Seeds templates and deadlocks parameter uniformity across all relaxation blocks"""
    # 1. 唤醒 vaspkit 基础管道原位组装标准化输入骨架
    subprocess.run(['vaspkit'], cwd=target_dir, input="01\n101\nMGPUSR\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{user_inputs['kspace']}\n", text=True, capture_output=True)
    
    # 2. 对齐集群作业脚本
    if (base_dir / "vasp_slurm.sh").exists():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
    # 3. 解析该突变结构特异性的 POSCAR 拓扑信息
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
    
    overrides = {
        'IBRION': 2,
        'ISIF': 3,
        'ALGO': user_inputs['algo'],
        'NELM': int(user_inputs['nelm']),
        'NSW': int(user_inputs['nsw']),
        'EDIFF': user_inputs['ediff'],
        'EDIFFG': user_inputs['ediffg'],
        'ISYM': int(user_inputs['isym']),
        'LREAL': user_inputs['lreal']
    }
    to_disable = []
    
    # 4. 自适应 1.3 倍大 ENCUT 动能截断防护网
    potcar_path = target_dir / "POTCAR"
    if potcar_path.exists():
        enmax_vals = []
        with open(potcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "ENMAX" in line:
                    match = re.search(r"ENMAX\s*=\s*([\d\.]+)", line)
                    if match: enmax_vals.append(float(match.group(1)))
        if enmax_vals:
            overrides['ENCUT'] = int(max(enmax_vals) * 1.3)
            
    # 5. 自旋极化与 Hubbard U 轨道自适应洗牌对齐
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
                    
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="Defect-Cell", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
    else:
        overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=to_disable)


def run_cell_workflow(args=None):
    """🚀 VASPFLOW CELL: Automated variable cell relaxation environment setup (ISIF=3)"""
    base_dir = Path(".")
    print("\n" + "="*80)
    print(" ⚙️  VASPFLOW Variable Cell Volume Relaxation Workflow Panel (ISIF=3)")
    print("="*80)
    
    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW Error: Master POSCAR file missing from current execution directory!")
        return
        
    is_folder_mode = args and len(args) > 0
    if is_folder_mode:
        target_folder = args[0]
        target_dir = base_dir / target_folder
    else:
        target_dir = base_dir
        
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU': parent_ldauu_vals = v.split(); break
        except Exception: pass

    print("-" * 80)
    spin_choice = input("[?] Enable spin polarization for cell relaxation? (y/n, default y): ").strip().lower() or 'y'
    
    print("-" * 80)
    print(" 🕹️  VASPFLOW CELL CONVERGENCE PARAMETER INTERACTIVE MESH (Press Enter for Default)")
    print("-" * 80)
    user_inputs = {
        'algo': input("  -> Enter ALGO electronic optimizer (Normal/Fast/VeryFast, default Normal): ").strip() or "Normal",
        'nelm': input("  -> Enter max electronic SCF steps NELM (default 200): ").strip() or "200",
        'nsw': input("  -> Enter max ionic steps NSW (default 200): ").strip() or "200",
        'ediff': input("  -> Enter electronic convergence threshold EDIFF (default 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> Enter ionic force convergence threshold EDIFFG (default -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> Enter symmetry control ISYM (0=none, 2=GGA, 3=hybrids, default 0): ").strip() or "0",
        'lreal': input("  -> Enter LREAL projection operators (Auto/.FALSE./.TRUE., default Auto): ").strip() or "Auto",
        'kspace': input("  -> Enter K-Spacing value for Gamma-Centered mesh (0 for Gamma-Only 1x1x1, default 0): ").strip() or "0"
    }
    print("-" * 80)

    if is_folder_mode:
        print(f"[*] 📂 [文件夹模式] 正在部署专属工作区: ./{target_folder}/")
        target_dir.mkdir(exist_ok=True)
        shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
    else:
        print(f"[*] 🚀 [原位熔炼模式] 将直接在当前 POSCAR 同级目录下原位生成文件。")
        
    deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
    print("=" * 80 + f"\n[√] 🎉 Variable cell relaxation deployed successfully.\n")


def run_geo_workflow():
    """🚀 VASPFLOW GEO: Fixed-cell geometry ionic relaxation environment setup (ISIF=2)"""
    base_dir = Path(".")
    target_dir = base_dir / "geo"
    
    print("\n" + "="*80)
    print(f" ⚙️  VASPFLOW Geometry Optimization Workflow -> [ Target Workspace: ./{target_dir.name}/ ]")
    print("="*80)
    
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists():
        print("[-] VASPFLOW Error: No valid POSCAR or CONTCAR found in the current directory!")
        return
        
    print("-" * 80)
    print(" 🕹️  VASPFLOW GEO CONVERGENCE PARAMETER INTERACTIVE MESH (Press Enter for Default)")
    print("-" * 80)
    user_algo  = input("  -> Enter ALGO electronic optimizer (Normal/Fast/VeryFast, default Normal): ").strip() or "Normal"
    user_nelm  = input("  -> Enter max electronic SCF steps NELM (default 200): ").strip() or "200"
    user_nsw   = input("  -> Enter max ionic steps NSW (default 500): ").strip() or "500"
    user_ediff = input("  -> Enter electronic convergence threshold EDIFF (default 1E-05): ").strip() or "1E-05"
    user_ediffg = input("  -> Enter ionic force convergence threshold EDIFFG (default -3E-02): ").strip() or "-3E-02"
    user_isym  = input("  -> Enter symmetry control ISYM (0=none, 2=GGA, 3=hybrids, default 2): ").strip() or "2"
    user_lreal = input("  -> Enter LREAL projection operators (Auto/.FALSE./.TRUE., default Auto): ").strip() or "Auto"
    user_kspace = input("  -> Enter K-Spacing value for Gamma-Centered mesh (0 for Gamma-Only 1x1x1, default 0): ").strip() or "0"
    print("-" * 80)
            
    target_dir.mkdir(exist_ok=True)
    shutil.copy2(src_structure, target_dir / "POSCAR")
    
    for f in ["POTCAR", "INCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists(): shutil.copy2(base_dir / f, target_dir / f)
            
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{user_kspace}\n", text=True, capture_output=True)
    grid = get_fft_grid_from_outcar(".")
    
    overrides = {
        'IBRION': 2, 'ISIF': 2, 'ALGO': user_algo, 'NELM': int(user_nelm), 'NSW': int(user_nsw),
        'EDIFF': user_ediff, 'EDIFFG': user_ediffg, 'ISYM': int(user_isym), 'LREAL': user_lreal
    }
    if grid: overrides.update(grid)
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=[])
    print("=" * 80 + "\n[√] 🎉 Geometry relaxation environment assembled successfully.\n")


def run_defect_workflow(args=None):
    """🚀 VASPFLOW DEFECT: Space Group Guided Automated Defect & Substitution Generation Matrix Engine"""
    base_dir = Path(".")
    print("\n" + "="*90)
    print(" 🧭 VASPFLOW DEFECT: Space-Group Guided Defect & Substitution Screening Panel")
    print("="*90)
    
    if not ASE_SPGLIB_AVAILABLE:
        print("[-] Core Error: Symmetry defect parsing relies heavily on spglib and ase.\n    Please run: pip install spglib ase")
        return
        
    # 1. 锁死基础高精结构资产源
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists():
        print("[-] VASPFLOW Error: No valid CONTCAR or POSCAR asset located in active folder.")
        return
        
    # 2. 默认总文件夹转向 "defect"
    master_folder_name = args[0] if args and len(args) > 0 else "defect"
    master_path = base_dir / master_folder_name
    master_path.mkdir(exist_ok=True)
    
    # 3. 预先解析读取母版 U 轨道设置资产
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU': parent_ldauu_vals = v.split(); break
        except Exception: pass

    # 4. 一次性收敛控制参数收集向导
    print(f"[*] Analyzing base symmetry lattice from master file: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    
    print("-" * 90)
    spin_choice = input("[?] Enable spin polarization for all derived defect steps? (y/n, default y): ").strip().lower() or 'y'
    print("-" * 90)
    print(" 🕹️  UNIFIED CELL CONVERGENCE DICTIONARY MESH FOR ALL DERIVED DEFECTS (Collected ONCE)")
    print("-" * 90)
    user_inputs = {
        'algo': input("  -> Enter ALGO electronic optimizer (Normal/Fast/VeryFast, default Normal): ").strip() or "Normal",
        'nelm': input("  -> Enter max electronic SCF steps NELM (default 200): ").strip() or "200",
        'nsw': input("  -> Enter max ionic steps NSW (default 200): ").strip() or "200",
        'ediff': input("  -> Enter electronic convergence threshold EDIFF (default 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> Enter ionic force convergence threshold EDIFFG (default -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> Enter symmetry control ISYM (0=none, 2=GGA, 3=hybrids, default 0): ").strip() or "0",
        'lreal': input("  -> Enter LREAL projection operators (Auto/.FALSE./.TRUE., default Auto): ").strip() or "Auto",
        'kspace': input("  -> Enter K-Spacing value for Gamma-Centered mesh (0 for Gamma-Only 1x1x1, default 0): ").strip() or "0"
    }
    
    # 5. “次序继承性删除” 闸门分支
    print("-" * 90)
    seq_del_choice = input("[?] Perform sequential cumulative deletion of a specified element? (y/n, default n): ").strip().lower() or 'n'
    print("-" * 90)
    
    if seq_del_choice == 'y':
        unique_elements = sorted(list(set(atoms.get_chemical_symbols())))
        print(f"Available elements in current structure: {', '.join(unique_elements)}")
        
        while True:
            chosen_el = input("  -> Enter the EXACT element symbol to sequentially delete (only ONE allowed): ").strip()
            if chosen_el in unique_elements: break
            print(f"[-] Error: Element '{chosen_el}' not found in the structure. Please try again.")
            
        tgt_indices = [idx for idx, atom in enumerate(atoms) if atom.symbol == chosen_el]
        total_el_atoms = len(tgt_indices)
        print(f"[*] Found {total_el_atoms} atoms of element '{chosen_el}'. Executing sequential cumulative deletion...")
        
        for k in range(1, total_el_atoms + 1):
            rem_atoms = total_el_atoms - k
            folder_name_seq = f"{chosen_el}{rem_atoms}"
            
            mutated_atoms = atoms.copy()
            indices_to_del = sorted(tgt_indices[:k], reverse=True)
            for idx in indices_to_del: del mutated_atoms[idx]
                
            sub_calc_dir = master_path / folder_name_seq
            sub_calc_dir.mkdir(parents=True, exist_ok=True)
            
            ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
            print(f"  [√] Sequential defect ready: ./{master_folder_name}/{folder_name_seq}/ (Remaining {chosen_el}: {rem_atoms})")
            
        print("\n" + "="*90)
        print(f"[√] 🎉 Sequential cumulative deletion matrix built completely under ./{master_folder_name}/")
        print("="*90 + "\n")
        return

    # 6. 🔬 空间群点阵拓扑对齐解析 (Spglib 强类型属性获取)
    cell_data = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    sym_dataset = spglib.get_symmetry_dataset(cell_data, symprec=1e-5)
    
    if sym_dataset is None:
        print("[-] Symmetry Error: Spglib symmetry evaluation failed. Crystallographic alignment aborted.")
        return
        
    spacegroup_str = sym_dataset.international
    spacegroup_num = sym_dataset.number
    equiv_atoms_array = sym_dataset.equivalent_atoms
    
    print(f"[√] Space Group Detected Successfully:  ⭐ {spacegroup_str} (No. {spacegroup_num}) ⭐")
    
    unique_reps = np.unique(equiv_atoms_array)
    site_matrix = {}
    for rep in unique_reps:
        elem = atoms[rep].symbol
        multiplicity = np.sum(equiv_atoms_array == rep)
        if elem not in site_matrix: site_matrix[elem] = []
        site_matrix[elem].append({'rep_idx': rep, 'mult': multiplicity})
        
    for elem in site_matrix:
        site_matrix[elem].sort(key=lambda x: x['rep_idx'])

    print("\nAvailable Atomic Sites Topology Matrix:")
    print("-" * 50)
    elem_idx_map = {}
    for idx, elem in enumerate(sorted(site_matrix.keys()), 1):
        elem_idx_map[idx] = elem
        print(f" [{idx}] Element: {elem:2s} -> 共包含 {len(site_matrix[elem]):d} 个不等效点位:")
        for site_num, s_data in enumerate(site_matrix[elem], 1):
            print(f"      📍 Site {site_num}: 轴向代表原子标号 #{s_data['rep_idx'] + 1:<3d} | 点位多重度 (Multiplicity): {s_data['mult']}")
    print("-" * 50)

    # 7. 选择需要操纵的原子种类
    chosen_input = input("\n[?] 请选择准备施加突变的目标元素序号或名称 (支持多选，用空格分隔，如 1 2 或 Na): ").strip()
    chosen_elements = []
    
    for token in chosen_input.split():
        if token.isdigit() and int(token) in elem_idx_map: chosen_elements.append(elem_idx_map[int(token)])
        elif token in site_matrix: chosen_elements.append(token)
            
    if not chosen_elements:
        print("[-] 交互错误: 未捕获到有效的元素选择。流程中止。")
        return
        
    # 8. 选择突变类型 (空位 / 掺杂)
    print("\nDefect Creation Scheme Choice:")
    print("  [1] Vacancy (直接在等效格点制造空位缺陷)")
    print("  [2] Atomic Doping / Substitution (格点原子取代置换掺杂)")
    mode_choice = input(" 请输入倾向的缺陷机制代码 (默认 1): ").strip() or "1"
    
    substitute_el = ""
    if mode_choice == "2":
        substitute_el = input("  -> 请输入打算引入的置换客体元素种类符号 (如 Cs): ").strip()
        if not substitute_el:
            print("[-] 错误: 客体元素符号不能为空。")
            return

    # 9. 🎮 缺陷空间布局核心分裂
    print(f"\n>>> 正在全自动向目标区 ./{master_folder_name}/ 派发分裂缺陷亚环境大阵列...")
    
    for elem in chosen_elements:
        # 👑 核心条件预检：动态判定当前种类的元素是否具备 2 个或以上不等效点位
        has_multiple_sites = len(site_matrix[elem]) >= 2
        
        for site_idx, s_data in enumerate(site_matrix[elem], 1):
            rep_global_idx = s_data['rep_idx']
            mutated_atoms = atoms.copy()
            
            # 👑 如果等效位点只有一个，site_str 彻底留空；只有多个不等效位点时才激活 1, 2, ... 编码标识
            site_str = str(site_idx) if has_multiple_sites else ""
            
            if mode_choice == "1":
                defect_label = f"{elem}{site_str}_vac"
                del mutated_atoms[rep_global_idx]
            else:
                defect_label = f"{elem}{site_str}_{substitute_el}"
                mutated_atoms[rep_global_idx].symbol = substitute_el
                
            sub_calc_dir = master_path / defect_label
            sub_calc_dir.mkdir(parents=True, exist_ok=True)
            
            ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
            print(f"  [√] 缺陷子空间部署就绪: ./{master_folder_name}/{defect_label}/")
            
    print("\n" + "="*90)
    print(f"[√] 🎉 拓扑缺陷高通量矩阵组装大功告成！全量资产已完美分发至: ./{master_folder_name}/ 目录下。")
    print("="*90 + "\n")