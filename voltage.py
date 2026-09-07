# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, TM_DATA, smart_modify_incar, get_kspacing_from_kpoints


def deploy_voltage_subcalc(target_dir, base_dir, spin_choice, isif_mode, user_inputs, parent_ldauu_vals=None):
    """分发计算环境并严谨锁定所有脱嵌态任务的参数齐次性"""
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    
    k_val = user_inputs['kspace']
    if str(k_val).strip() in ["0", "0.0", ""]:
        subprocess.run(['vaspkit'], cwd=target_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)
    else:
        subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{k_val}\n", text=True, capture_output=True)
    
    if (base_dir / "vasp_slurm.sh").exists() and base_dir.resolve() != target_dir.resolve():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
    
    overrides = {
        'IBRION': 2,
        'ISIF': isif_mode,  # 2 为固定单胞内部弛豫，3 为变胞完全优化
        'ALGO': user_inputs['algo'],
        'NELM': int(user_inputs['nelm']),
        'NSW': int(user_inputs['nsw']),
        'EDIFF': user_inputs['ediff'],
        'EDIFFG': user_inputs['ediffg'],
        'ISYM': int(user_inputs['isym']),
        'LREAL': user_inputs['lreal']
    }
    to_disable = []
    
    # 锁定高截断能防范 Pulay 应力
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
                    
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="Voltage", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
    else:
        overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        
    grid = get_fft_grid_from_outcar(".")
    if grid: overrides.update(grid)
    
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=to_disable)


def run_voltage_prep(args):
    """🚀 VASPFLOW VOLTAGE PREP: 自动化组装多阶梯脱嵌离子结构矩阵"""
    base_dir = Path(".")
    target_folder = args[0] if len(args) > 0 else "voltage_curve"
    master_path = base_dir / target_folder
    
    print("\n" + "="*90)
    print(f" 🔋 VASPFLOW VOLTAGE: 脱嵌离子平台计算前置矩阵部署 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("="*90)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构拆解功能强依赖 ase 模块！请执行: pip install ase")
        return

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下缺失有效的 CONTCAR 或 POSCAR 文件！")
        return

    print(f"[*] 正在从母版资产 【{src_structure.name}】 中解耦晶格拓扑...")
    atoms = ase_read(str(src_structure))
    
    unique_elements = sorted(list(set(atoms.get_chemical_symbols())))
    print(f"  -> 当前晶格包含的可用元素列表: {', '.join(unique_elements)}")

    while True:
        target_ion = input("\n1. 请输入脱嵌的工作离子种类 (例如 Na 或 Li, 默认 Na): ").strip() or "Na"
        if target_ion in unique_elements: break
        print(f"[-] 错误: 元素 '{target_ion}' 并不存在于当前超胞中，请重新输入。")

    ion_indices = [idx for idx, atom in enumerate(atoms) if atom.symbol == target_ion]
    total_ions = len(ion_indices)
    print(f"  [√] 成功锁定工作离子 【{target_ion}】，当前结构中共计包含 {total_ions} 个该原子。")

    print("\n2. 单胞体积形变控制模式 (ISIF 模式选择):")
    print("  [1] 固定单胞几何内部弛豫 (ISIF = 2, 推荐用于低应变/聚阴离子材料, 体积变化<5%)")
    print("  [2] 完全变胞全晶格弛豫   (ISIF = 3, 晶胞体积/形状与原子位置全放开)")
    mode_choice = input("  请输入选项序号 (默认 1): ").strip() or "1"
    isif_mode = 2 if mode_choice == "1" else 3

    print("\n3. 结构脱嵌梯度模式:")
    print("  [1] 逐个离子链式递减剥离 (例如 Na4 -> Na3 -> Na2 -> Na1 -> Na0)")
    print("  [2] 仅计算完全脱嵌初末态两端 (例如 Na4 -> Na0，直接算理论极限容量均值)")
    grad_choice = input("  请输入选项序号 (默认 1): ").strip() or "1"

    spin_choice = input("\n[?] 是否开启自旋极化与 DFT+U 计算? (y/n, 默认 y): ").strip().lower() or 'y'

    # 反演并继承母版参数
    k_space_val = get_kspacing_from_kpoints("KPOINTS") or "0.04"
    user_inputs = {
        'algo': "Normal", 'nelm': "200", 'nsw': "500", 'ediff': "1E-05",
        'ediffg': "-3E-02", 'isym': "0", 'lreal': "Auto", 'kspace': k_space_val
    }
    
    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.replace('\xa0', ' ').split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU':
                        parent_ldauu_vals = v.split()
                        break
        except Exception: pass

    master_path.mkdir(parents=True, exist_ok=True)

    # 确定要生成的中间态原子数列表
    if grad_choice == "1":
        remaining_counts = list(range(total_ions, -1, -1)) # [N, N-1, ..., 0]
    else:
        remaining_counts = [total_ions, 0] # 仅完全嵌态与完全脱态

    print(f"\n>>> 正在向总工作域 ./{target_folder}/ 派发各脱嵌中间相计算子目录...")

    # 首先部署完全嵌态母体 (N 个离子)
    for rem in remaining_counts:
        sub_folder_name = f"{target_ion}{rem}"
        sub_dir = master_path / sub_folder_name
        sub_dir.mkdir(parents=True, exist_ok=True)

        mutated_atoms = atoms.copy()
        if rem < total_ions:
            del_count = total_ions - rem
            indices_to_del = sorted(ion_indices[-del_count:], reverse=True)
            for idx in indices_to_del:
                del mutated_atoms[idx]

        ase_write(str(sub_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
        
        # 复制基础配置文件
        for f in ["INCAR", "vasp_slurm.sh"]:
            if (base_dir / f).exists(): shutil.copy2(base_dir / f, sub_dir / f)

        deploy_voltage_subcalc(sub_dir, base_dir, spin_choice, isif_mode, user_inputs, parent_ldauu_vals)
        print(f"  [√] 脱嵌态子环境部署就绪: ./{target_folder}/{sub_folder_name}/ ({target_ion} 数量: {rem}/{total_ions})")

    print("\n" + "="*90)
    print(f"[√] 🎉 平台计算中间态阵列部署大功告成！全量相目录均保存在: ./{target_folder}/")
    print(f"    👉 请进入各子目录或使用集群批处理脚本提交作业:")
    print(f"       cd {master_path.resolve()} && for d in {target_ion}*; do (cd $d && sbatch vasp_slurm.sh); done")
    print("="*90 + "\n")


def run_voltage_calc(args):
    """📊 VASPFLOW VOLTAGE CALC: 流式提取各脱嵌态 TOTEN，求解开路电压台阶大表"""
    target_folder = args[0] if len(args) > 0 else "voltage_curve"
    master_path = Path(target_folder)

    print("\n" + "="*90)
    print(f" 📊 VASPFLOW VOLTAGE: 脱嵌开路电压与理论台阶计算中心 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("="*90)

    if not master_path.exists() or not master_path.is_dir():
        print(f"[-] 错误: 未定位到计算目录 '{target_folder}'！请先执行前置部署。")
        return

    # 检索符合匹配规则的子文件夹 (例如 Na4, Na3...)
    sub_dirs = []
    pattern = re.compile(r'^([A-Za-z]+)(\d+)$')
    for d in master_path.iterdir():
        if d.is_dir() and pattern.match(d.name):
            m = pattern.match(d.name)
            elem, count = m.group(1), int(m.group(2))
            sub_dirs.append((count, elem, d))

    if not sub_dirs:
        print(f"[-] 错误: 在 ./{target_folder}/ 下未检索到合规的脱嵌相文件夹序列 (如 Na4, Na3...)！")
        return

    # 依照离子数量降序排列: 例如 Na4 -> Na3 -> Na2 -> Na1 -> Na0
    sub_dirs.sort(key=lambda x: x[0], reverse=True)
    working_ion = sub_dirs[0][1]

    print(f"[*] 成功检出 {len(sub_dirs)} 个计算相目录，工作离子: 【{working_ion}】")
    
    # 交互输入金属单质参考能量
    default_chem_pot = {
        'Na': -1.31,  # VASP PBE 标准 Na 体相每原子能量参考值
        'Li': -1.90,  # VASP PBE 标准 Li 体相每原子能量参考值
        'K':  -1.02,
        'Mg': -1.52,
        'Zn': -1.25
    }
    def_mu = default_chem_pot.get(working_ion, -1.30)
    
    mu_input = input(f"[?] 请输入金属单质 {working_ion} 的单个原子化学势能量 E({working_ion}_bulk) (单位 eV, 回车默认 {def_mu} eV): ").strip()
    mu_metal = float(mu_input) if mu_input else def_mu
    print(f"  [√] 采用单质化学势: E({working_ion}_bulk) = {mu_metal:.4f} eV/atom")

    # 提取各相 TOTEN 能量
    phase_data = []
    print("\n[*] 正在流式扫描并校验各相 OUTCAR/OSZICAR 能量资产...")
    for count, elem, d_path in sub_dirs:
        outcar = d_path / "OUTCAR"
        toten = None
        if outcar.exists():
            with open(outcar, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    if "free  energy   TOTEN" in line:
                        m = re.search(r"TOTEN\s*=\s*([-\d\.]+)", line)
                        if m: toten = float(m.group(1))
        
        # 降级尝试 OSZICAR
        if toten is None:
            oszicar = d_path / "OSZICAR"
            if oszicar.exists():
                with open(oszicar, 'r', encoding='utf-8', errors='ignore') as f:
                    for line in f:
                        if "F=" in line:
                            m = re.search(r"F=\s*([-\d\.E\+]+)", line)
                            if m: toten = float(m.group(1))

        if toten is None:
            print(f"  [-] 警告: 目录 {d_path.name} 尚未完全收敛或缺失 OUTCAR/OSZICAR！跳过该相。")
        else:
            print(f"  [+] 成功提取态 【{d_path.name}】: TOTEN = {toten:.6f} eV")
            phase_data.append({'name': d_path.name, 'count': count, 'energy': toten})

    if len(phase_data) < 2:
        print("\n[-] 错误: 已收敛的有效相数量不足 2 个，无法构筑开路电压台阶！")
        return

    # 输出格式化理论开路电压大表
    header = f" {'脱嵌反应步 (Initial -> Final)':^30} | {'Δx (Ion)':^10} | {'ΔE (Reaction, eV)':^20} | {'平均开路电压 V (vs Metal)':^25} |"
    sep_len = len(header)
    print("\n" + "=" * sep_len)
    print(f" 🔋 VASPFLOW Theoretical Intercalation Open-Circuit Voltage Summary (vs {working_ion}/{working_ion}+)")
    print("=" * sep_len)
    print(header)
    print("-" * sep_len)

    total_delta_e = 0.0
    total_delta_x = 0

    for i in range(len(phase_data) - 1):
        init_phase = phase_data[i]
        final_phase = phase_data[i + 1]

        delta_x = init_phase['count'] - final_phase['count'] # 脱出离子的数量 (正值)
        # 反应: Host_init -> Host_final + delta_x * Metal
        # Delta_E = E(final) + delta_x * E(metal) - E(init)
        delta_e = final_phase['energy'] + delta_x * mu_metal - init_phase['energy']
        voltage = -delta_e / delta_x # 开路电压 V = -Delta_G / (z * e * Delta_x)

        reaction_str = f"{init_phase['name']} -> {final_phase['name']}"
        print(f" {reaction_str:<30} | {delta_x:^10d} | {delta_e:^20.4f} | {f'{voltage:.4f} V':^25} |")

    # 总体反应 (最高嵌态至最低嵌态)
    full_init = phase_data[0]
    full_final = phase_data[-1]
    full_delta_x = full_init['count'] - full_final['count']
    full_delta_e = full_final['energy'] + full_delta_x * mu_metal - full_init['energy']
    full_voltage = -full_delta_e / full_delta_x

    print("-" * sep_len)
    full_str = f"全脱嵌理论极限均值 ({full_init['name']} -> {full_final['name']})"
    print(f" {full_str:<30} | {full_delta_x:^10d} | {full_delta_e:^20.4f} | {f'{full_voltage:.4f} V':^25} |")
    print("=" * sep_len + "\n")