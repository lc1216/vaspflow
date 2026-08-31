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

from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, TM_DATA, smart_modify_incar, get_kspacing_from_kpoints

def apply_vaspkit_kpoints(target_dir, kspace_val):
    """安全生成 KPOINTS，若为 0 则写入单 Gamma 1x1x1"""
    if str(kspace_val).strip() in ["0", "0.0", ""]:
        subprocess.run(['vaspkit'], cwd=target_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)
    else:
        subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{kspace_val}\n", text=True, capture_output=True)

def deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals=None):
    subprocess.run(['vaspkit'], cwd=target_dir, input="01\n101\nMGPUSR\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    apply_vaspkit_kpoints(target_dir, user_inputs['kspace'])
    
    if (base_dir / "vasp_slurm.sh").exists() and base_dir.resolve() != target_dir.resolve():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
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
    base_dir = Path(".")
    print("\n" + "="*80)
    print(" ⚙️  VASPFLOW 变胞晶格体积弛豫控制台 (ISIF=3)")
    print("="*80)
    
    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW Error: 当前执行目录下缺失核心母版 POSCAR 文件！")
        return
        
    is_folder_mode = bool(args and len(args) > 0)
    target_dir = base_dir / args[0] if is_folder_mode else base_dir
        
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU': 
                        parent_ldauu_vals = v.split()
                        break
        except Exception: pass

    print("-" * 80)
    spin_choice = input("[?] 是否为本次变胞弛豫开启自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'
    
    print("-" * 80)
    print(" 🕹️  VASPFLOW CELL 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_inputs = {
        'algo': input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal",
        'nelm': input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200",
        'nsw': input("  -> 输入最大离子步弛豫步数 NSW (默认 200): ").strip() or "200",
        'ediff': input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> 输入对称性控制开关 ISYM (0=关闭, 2=GGA, 默认 0): ").strip() or "0",
        'lreal': input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
        'kspace': input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    }
    print("-" * 80)

    if is_folder_mode:
        print(f"[*] 📂 [文件夹模式激活] 正在为您部署专属隔离工作区: ./{args[0]}/")
        target_dir.mkdir(exist_ok=True)
        shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
    else:
        print(f"[*] 🚀 [原位熔炼模式激活] 将直接在当前 POSCAR 同级目录下原位生成/覆写计算输入文件。")
        
    deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
    print("=" * 80 + f"\n[√] 🎉 变胞晶格体积弛豫环境部署就绪！\n")

def run_geo_workflow():
    base_dir = Path(".")
    target_dir = base_dir / "geo"
    
    print("\n" + "="*80)
    print(f" ⚙️  VASPFLOW 固定单胞几何优化工作流 -> [ 目标执行区: ./{target_dir.name}/ ]")
    print("="*80)
    
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW Error: 当前目录下未检测到任何有效的 POSCAR 或 CONTCAR 引导结构！")
        return
        
    print("-" * 80)
    print(" 🕹️  VASPFLOW GEO 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_algo  = input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal"
    user_nelm  = input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200"
    user_nsw   = input("  -> 输入最大离子步弛豫步数 NSW (GEO阶段默认稍微偏高: 500): ").strip() or "500"
    user_ediff = input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05"
    user_ediffg = input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02"
    user_isym  = input("  -> 输入对称性控制开关 ISYM (GEO阶段默认保留高对称加速: 2): ").strip() or "2"
    user_lreal = input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto"
    user_kspace = input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    print("-" * 80)
            
    target_dir.mkdir(exist_ok=True)
    shutil.copy2(src_structure, target_dir / "POSCAR")
    print(f"  [√] 结构资产平移交割完毕: ./{target_dir.name}/POSCAR")
    
    for f in ["POTCAR", "INCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists(): shutil.copy2(base_dir / f, target_dir / f)
            
    apply_vaspkit_kpoints(target_dir, user_kspace)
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
        print(f"  [√] [FFT格点互锁成功] 成功锁定并缝合了母版的三维精细空间网格尺寸: {grid}")
        
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=[])
    print("=" * 80 + "\n[√] 🎉 固定单胞几何结构弛豫环境组装大功告成！\n")

def run_defect_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "="*90)
    print(" 🧭 VASPFLOW DEFECT: 空间群引导型高通量缺陷与置换掺杂筛选控制台")
    print("="*90)
    
    if not ASE_SPGLIB_AVAILABLE:
        print("[-] 核心缺陷: 对称性缺陷拓扑分拆强依赖 spglib 与 ase 模块！\n    请在超算 Python 环境中执行: pip install spglib ase")
        return
        
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW Error: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 缺陷母版结构！")
        return
        
    master_folder_name = args[0] if args and len(args) > 0 else "defect"
    master_path = base_dir / master_folder_name
    master_path.mkdir(exist_ok=True)
    
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU': 
                        parent_ldauu_vals = v.split()
                        break
        except Exception: pass

    print(f"[*] 正在从母版文件【{src_structure.name}】中解耦点阵拓扑结构...")
    atoms = ase_read(str(src_structure))
    
    print("-" * 90)
    user_inputs = {
        'algo': "Normal", 'nelm': "200", 'nsw': "200", 'ediff': "1E-05",
        'ediffg': "-3E-02", 'isym': "0", 'lreal': "Auto", 'kspace': "0"
    }
    spin_choice = 'y'
    
    inherit_choice = input("[?] 是否直接读取并自动继承当前路径下的 INCAR/KPOINTS 齐次性与自旋参数? (y/n, 默认 y): ").strip().lower() or 'y'
    
    if inherit_choice == 'y':
        print("[*] 正在自动流式反演当前目录下的输入资产参数...")
        k_space_val = get_kspacing_from_kpoints("KPOINTS")
        if k_space_val:
            user_inputs['kspace'] = k_space_val
            
        if (base_dir / "INCAR").exists():
            try:
                with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                    lines = inf.readlines()
                for line in lines:
                    line_clean = line.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        v_clean = v.split()[0] if v else ""
                        if not v_clean: continue
                        
                        k_upper = k.upper()
                        if k_upper == 'ALGO': user_inputs['algo'] = v_clean
                        elif k_upper == 'NELM': user_inputs['nelm'] = v_clean
                        elif k_upper == 'NSW': user_inputs['nsw'] = v_clean
                        elif k_upper == 'EDIFF': user_inputs['ediff'] = v_clean
                        elif k_upper == 'EDIFFG': user_inputs['ediffg'] = v_clean
                        elif k_upper == 'ISYM': user_inputs['isym'] = v_clean
                        elif k_upper == 'LREAL': user_inputs['lreal'] = v_clean
                        elif k_upper == 'ISPIN': spin_choice = 'y' if v_clean == '2' else 'n'
                        
                print(f"  [√] 成功自动反演并继承当前路径参数矩阵:")
                print(f"      -> 自旋极化激活 (ISPIN)   : {spin_choice}")
                print(f"      -> 电子步优化器 (ALGO)    : {user_inputs['algo']}")
                print(f"      -> 最大电子步数 (NELM)    : {user_inputs['nelm']}")
                print(f"      -> 最大离子步数 (NSW)     : {user_inputs['nsw']}")
                print(f"      -> 电子收敛阈值 (EDIFF)   : {user_inputs['ediff']}")
                print(f"      -> 力学收敛阈值 (EDIFFG)  : {user_inputs['ediffg']}")
                print(f"      -> 对称性控制   (ISYM)    : {user_inputs['isym']}")
                print(f"      -> 真实空间投影 (LREAL)   : {user_inputs['lreal']}")
                print(f"      -> 网格精细度   (KSpacing): {user_inputs['kspace']}")
            except Exception as e:
                print(f"  [-] 提示: 解析现有 INCAR 失败 ({e})，启用系统标准默认值。")
        else:
            print("  [-] 提示: 未在当前目录下检测到 INCAR 文件，自动加载标准默认值。")
    else:
        print("-" * 90)
        spin_choice = input("[?] 是否为后续所有派生的缺陷/掺杂子环境激活自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'
        print("-" * 90)
        print(" 🕹️  高通量缺陷子环境参数齐次性控制矩阵 (所有派生任务将共享一套完全一致的计算参数)")
        print("-" * 90)
        user_inputs = {
            'algo': input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal",
            'nelm': input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200",
            'nsw': input("  -> 输入最大离子步弛豫步数 NSW (默认 200): ").strip() or "200",
            'ediff': input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05",
            'ediffg': input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02",
            'isym': input("  -> 输入对称性控制开关 ISYM (0=none, 2=GGA, 3=hybrids, 默认 0): ").strip() or "0",
            'lreal': input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
            'kspace': input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
        }
    
    print("-" * 90)
    seq_del_choice = input("[?] 是否执行指定元素的链式次序继承性滚雪球式切除? (y/n, 默认 n): ").strip().lower() or 'n'
    print("-" * 90)
    
    if seq_del_choice == 'y':
        unique_elements = sorted(list(set(atoms.get_chemical_symbols())))
        print(f"当前超胞拓扑内包含的可用元素列表: {', '.join(unique_elements)}")
        
        while True:
            chosen_el = input("  -> 请输入准备实施链式切除的目标元素化学符号 (严格限制仅允许输入一种元素): ").strip()
            if chosen_el in unique_elements: break
            print(f"[-] 交互错误: 元素 '{chosen_el}' 并不存在于当前晶格中，请重新输入。")
            
        tgt_indices = [idx for idx, atom in enumerate(atoms) if atom.symbol == chosen_el]
        total_el_atoms = len(tgt_indices)
        print(f"[*] 成功锁定元素 '{chosen_el}' 的全部原子资产（共计 {total_el_atoms} 个）。正在推进次序继承性剥离...")
        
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
            print(f"  [√] 次序缺陷子空间组装完毕: ./{master_folder_name}/{folder_name_seq}/ (剩余该种原子数: {rem_atoms})")
            
        print("\n" + "="*90)
        print(f"[√] 🎉 链式次序缺陷衍生矩阵全面铺设大功告成！全量资产已完美分发至: ./{master_folder_name}/")
        print("="*90 + "\n")
        return

    symprec_input = input("[?] 请输入空间群几何寻址容忍度偏差 symprec (支持 0.02, 0.001 等, 回车默认 0.01): ").strip()
    symprec_val = float(symprec_input) if symprec_input else 0.01
    print(f"[*] 正在以精度 【{symprec_val}】 激活 spglib 对称性群反演...")
    print("-" * 90)

    cell_data = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    sym_dataset = spglib.get_symmetry_dataset(cell_data, symprec=symprec_val)
    
    if sym_dataset is None:
        print("[-] 对称性缺陷: Spglib 晶体群矩阵反演变换失败，晶格学寻址流被迫熔断。")
        return
        
    spacegroup_str = sym_dataset.international
    spacegroup_num = sym_dataset.number
    equiv_atoms_array = sym_dataset.equivalent_atoms
    
    print(f"[√] 空间群拓扑寻址识别成功:  ⭐ {spacegroup_str} (No. {spacegroup_num}) ⭐")
    
    unique_reps = np.unique(equiv_atoms_array)
    site_matrix = {}
    for rep in unique_reps:
        elem = atoms[rep].symbol
        multiplicity = np.sum(equiv_atoms_array == rep)
        if elem not in site_matrix: site_matrix[elem] = []
        site_matrix[elem].append({'rep_idx': rep, 'mult': multiplicity})
        
    for elem in site_matrix:
        site_matrix[elem].sort(key=lambda x: x['rep_idx'])

    print("\n当前晶格可用原子不等效位点拓扑矩阵大表:")
    print("-" * 50)
    elem_idx_map = {}
    for idx, elem in enumerate(sorted(site_matrix.keys()), 1):
        elem_idx_map[idx] = elem
        print(f" [{idx}] 元素化学符号: {elem:2s} -> 当前超胞内共包含 {len(site_matrix[elem]):d} 个不等效晶格占位:")
        for site_num, s_data in enumerate(site_matrix[elem], 1):
            print(f"      📍 位点 Site {site_num}: 轴向代表原子全局编号 #{s_data['rep_idx'] + 1:<3d} | 该对称点位多重度 (Multiplicity): {s_data['mult']}")
    print("-" * 50)

    chosen_input = input("\n[?] 请选择准备施加缺陷手术的目标元素序号或名称 (支持多选，用空格分隔，如 1 2 或 Na): ").strip()
    chosen_elements = []
    
    for token in chosen_input.split():
        if token.isdigit() and int(token) in elem_idx_map: chosen_elements.append(elem_idx_map[int(token)])
        elif token in site_matrix: chosen_elements.append(token)
            
    if not chosen_elements:
        print("[-] 交互错误: 未捕获到合规的元素勾选意向。点缺陷流程中止。")
        return
        
    print("\n缺陷衍生机制路线抉择:")
    print("  [1] Vacancy (直接在对应不等效格点制造本征空位缺陷)")
    print("  [2] Atomic Doping / Substitution (将对应格点换血置换为外来取代客体原子)")
    mode_choice = input(" 请输入倾向的缺陷机制代码 (默认 1): ").strip() or "1"
    
    substitute_el = ""
    if mode_choice == "2":
        substitute_el = input("  -> 请输入打算引入的异价取代客体元素符号 (如 Cs): ").strip()
        if not substitute_el:
            print("[-] 交互错误: 客体取代元素化学符号不能为空！")
            return

    print(f"\n>>> 正在全自动向目标总收纳域 ./{master_folder_name}/ 派发缺陷子计算大阵列...")
    
    for elem in chosen_elements:
        has_multiple_sites = len(site_matrix[elem]) >= 2
        
        for site_idx, s_data in enumerate(site_matrix[elem], 1):
            rep_global_idx = s_data['rep_idx']
            mutated_atoms = atoms.copy()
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
            print(f"  [√] 缺陷/掺杂子环境装配就绪: ./{master_folder_name}/{defect_label}/")
            
    print("\n" + "="*90)
    print(f"[√] 🎉 空间群点阵高通量缺陷矩阵分发大获成功！全量环境均妥善保留至 ./{master_folder_name}/ 目录下。")
    print("="*90 + "\n")