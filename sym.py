# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path

# 导入 core.py 的核心函数与过渡金属参数字典
try:
    from core import parse_poscar, setup_magmom_and_u, smart_modify_incar, TM_DATA
except ImportError:
    print("[-] 严重错误: 未能导入 core.py 核心解析模块！")
    sys.exit(1)

try:
    import spglib
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    SPGLIB_AVAILABLE = True
except ImportError:
    SPGLIB_AVAILABLE = False


def get_crystal_system(num):
    """根据空间群编号反演所属晶系"""
    if 1 <= num <= 2: return "三斜晶系 (Triclinic)"
    if 3 <= num <= 15: return "单斜晶系 (Monoclinic)"
    if 16 <= num <= 74: return "正交晶系 (Orthorhombic)"
    if 75 <= num <= 142: return "四方晶系 (Tetragonal)"
    if 143 <= num <= 167: return "三方晶系 (Trigonal)"
    if 168 <= num <= 194: return "六方晶系 (Hexagonal)"
    if 195 <= num <= 230: return "立方晶系 (Cubic)"
    return "未知晶系"


def run_sym_workflow(args):
    """🚀 VASPFLOW SYM 核心：空间群反演报告中心（动态偏差总控版）"""
    print("\n======================================================================================")
    print(" 🔮 VASPFLOW SYM 模块: 晶体空间群拓扑与原子占位对称性深度解析")
    print("======================================================================================")
    
    if not SPGLIB_AVAILABLE:
        print("[-] 核心错误: 对称性分析功能强依赖 spglib 和 ase 模块！")
        print("    👉 请先在超算 python 环境中执行: pip install spglib ase")
        sys.exit(1)
        
    poscar_name = args[0] if len(args) > 0 else "POSCAR"
    poscar_path = Path(poscar_name)
    
    if not poscar_path.exists():
        print(f"[-] VASPFLOW 错误: 未能在当前目录下定位到目标结构文件 '{poscar_name}'！")
        sys.exit(1)
        
    try:
        print(f"[*] 正在精密流式加载结构质心并构建晶胞矩阵: {poscar_name}...")
        atoms = ase_read(str(poscar_path))
        cell = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
        
        # 动态注入偏差拦截器
        print("-" * 102)
        symprec_input = input("[?] 请输入晶格对称性检索容忍度偏差 symprec (支持 0.02, 0.001 等, 回车默认 0.01): ").strip()
        symprec_val = float(symprec_input) if symprec_input else 0.01
        print(f"[*] 正在以精度 【{symprec_val}】 唤醒 spglib 核心群分析引擎...")
        print("-" * 102)
        
        # 唤醒 spglib 核心引擎进行高精度对称性矩阵反演
        dataset = spglib.get_symmetry_dataset(cell, symprec=symprec_val)
        if not dataset:
            print("[-] 错误: spglib 对称性矩阵变换反演失败，请检查 POSCAR 晶格几何是否规整。")
            sys.exit(1)
            
        sg_num = dataset.number
        sg_symbol = dataset.international
        crystal_system = get_crystal_system(sg_num)
        
        print(f"\n🏛  【整体晶体群拓扑指标】")
        print(f"  -> 目标结构源 : {poscar_name}")
        print(f"  -> 空间群符号 : {sg_symbol}")
        print(f"  -> 空间群编号 : No. {sg_num}")
        print(f"  -> 所属晶体系统: {crystal_system}")
        print("-" * 102)
        
        unique_elements = []
        for sym in atoms.get_chemical_symbols():
            if sym not in unique_elements: unique_elements.append(sym)
        
        for el in unique_elements:
            print(f"\n✨ 元素 【{el:2s}】 的原子点群占位与对称性分析:")
            print("-" * 102)
            print(f" {'Atom_ID':^9} | {'Wyckoff':^9} | {'Site Symmetry':^15} | {'Fractional Coordinates (x, y, z)':^45}")
            print("-" * 102)
            for idx, atom in enumerate(atoms):
                if atom.symbol == el:
                    wyckoff_letter = dataset.wyckoffs[idx]
                    site_sym = dataset.site_symmetry_symbols[idx]
                    coord = atoms.get_scaled_positions()[idx]
                    coord_str = f"{coord[0]:12.6f} {coord[1]:12.6f} {coord[2]:12.6f}"
                    print(f" {idx+1:^9d} | {wyckoff_letter:^9} | {site_sym:^15} | {coord_str:^45}")
            print("-" * 102)
            
        # =====================================================================
        # 🧪 多元素群组自动化高阶造样流
        # =====================================================================
        print("\n" + "="*102)
        modify_choice = input("[?] 是否开启不等价原子智能化缺陷/替换造样流? (y/n, 回车默认 n): ").strip().lower()
        if modify_choice != 'y':
            print("[*] SYM 分析流程正常结束。")
            return

        while True:
            target_el_input = input("\n1. 请输入准备进行造样操作的靶向元素群 (如 Fe,Na): ").strip()
            target_elements = [el.strip() for el in re.split(r'[,\s]+', target_el_input) if el.strip()]
            
            invalid_elements = [el for el in target_elements if not any(atom.symbol == el for atom in atoms)]
            if not invalid_elements and target_elements: 
                break
            print(f"[-] 错误: 元素 {invalid_elements} 并不存在于当前晶格结构中，请重新输入。")

        eq_atoms = dataset.equivalent_atoms
        wyckoffs = dataset.wyckoffs
        site_symmetries = dataset.site_symmetry_symbols
        
        all_ineq_sites = {}
        total_folder_count = 0
        
        print(f"\n[+] 💡 正在对目标元素群进行多维对称性扫描...")
        for target_el in target_elements:
            ineq_sites = {}
            for idx, atom in enumerate(atoms):
                if atom.symbol == target_el:
                    eq_id = eq_atoms[idx]
                    if eq_id not in ineq_sites:
                        ineq_sites[eq_id] = {
                            'rep_idx': idx,
                            'wyckoff': wyckoffs[idx],
                            'site_sym': site_symmetries[idx],
                            'all_indices': []  
                        }
                    ineq_sites[eq_id]['all_indices'].append(idx)
            all_ineq_sites[target_el] = ineq_sites
            total_folder_count += len(ineq_sites)
            
            print(f"  -> 元素 【{target_el:2s}】: 包含 {len(ineq_sites)} 组不等价对称性点位")
            site_counter = 1
            for eq_id, info in ineq_sites.items():
                print(f"     └─ 点位 [{target_el}{site_counter}]: 组内等价原子数={len(info['all_indices'])} | 代表原子 ID={info['rep_idx']+1:<3d} | Wyckoff位置={info['wyckoff']} | 点群对称性={info['site_sym']:<6s}")
                site_counter += 1

        print("\n2. 请选择造样操作类型:")
        print("  [1] 删除 (Vacancy 缺陷造样 - 移除对应点位的目标原子，构造单空位)")
        print("  [2] 替换 (Doping  掺杂造样 - 将对应点位的目标原子替换为新元素)")
        action_choice = input("  请输入选项序号 (1/2): ").strip()
        
        action_type = None
        new_el = None
        if action_choice == '1':
            action_type = 'vacancy'
        elif action_choice == '2':
            action_type = 'replace'
            new_el = input("   -> 请输入要替换引入的新元素种类 (如 Sc): ").strip()
        else:
            print("[-] 输入无效，智能化造样流终止。")
            return

        # 等价位点次序选择控件
        max_eq_len = max(len(info['all_indices']) for target_el in target_elements for info in all_ineq_sites[target_el].values())
        target_eq_idx = 0
        if max_eq_len > 1:
            print(f"\n   -> [等价位点控件] 检测到所选元素组内存在多个等价原子 (最大组内原子数: {max_eq_len})。")
            eq_idx_input = input(f"   -> 请指定操作每个不等价组内的第几个原子 (1-{max_eq_len}, 回车默认 1): ").strip()
            if eq_idx_input.isdigit() and 1 <= int(eq_idx_input) <= max_eq_len:
                target_eq_idx = int(eq_idx_input) - 1
                print(f"      [√] 已锁定: 将操作各个等价组内的第 {target_eq_idx + 1} 个原子。")
            else:
                print(f"      [!] 输入非预期或越界，自动回退操作组内的第 1 个代表原子。")

        # 👇 新增核心控件：电荷与磁矩混合参数设置
        print("\n3. 请设置电荷与磁矩线性混合参数 (用于抑制SCF电荷震荡):")
        print("   -> 💡 提示: 一般 AMIX_MAG 是 AMIX 的 2 到 4 倍。")
        mix_input = input("   -> 请输入 AMIX 和 AMIX_MAG (以空格或逗号分隔, 例如 '0.1 0.4', 回车默认 '0.2 0.8'): ").strip()
        amix_val = "0.2"
        amix_mag_val = "0.8"
        if mix_input:
            mix_parts = [p.strip() for p in re.split(r'[,\s]+', mix_input) if p.strip()]
            if len(mix_parts) >= 2:
                amix_val = mix_parts[0]
                amix_mag_val = mix_parts[1]
            elif len(mix_parts) == 1:
                amix_val = mix_parts[0]
                try:
                    amix_mag_val = str(float(amix_val) * 4)  # 如果只输入一个值，自动推算4倍
                except:
                    pass
        print(f"      [√] 注入混合矩阵: AMIX={amix_val}, AMIX_MAG={amix_mag_val}, (BMIX/BMIX_MAG 将锁定为 0.0001以强行抑制长波震荡)")

        parent_dir = Path("sym")
        parent_dir.mkdir(exist_ok=True)

        # 提取并继承母版 INCAR 的自旋极化与 U 值参数
        parent_ispin = "1"
        parent_ldauu_vals = None
        if Path("INCAR").exists():
            try:
                with open("INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                    for line in inf:
                        line_clean = line.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                        if '=' in line_clean:
                            k, v = map(str.strip, line_clean.split('=', 1))
                            if k.upper() == 'ISPIN': parent_ispin = v.split()[0]
                            if k.upper() == 'LDAUU': parent_ldauu_vals = v.split()
            except Exception: 
                pass

        print(f"\n>>> 正在向 ./{parent_dir}/ 统一收纳域中并行派发 {total_folder_count} 个独立计算子目录...")
        
        for target_el in target_elements:
            ineq_sites = all_ineq_sites[target_el]
            site_counter = 1
            
            for eq_id, info in ineq_sites.items():
                eq_list = info['all_indices']
                
                safe_idx = target_eq_idx if target_eq_idx < len(eq_list) else len(eq_list) - 1
                op_idx = eq_list[safe_idx]
                
                if action_type == 'vacancy':
                    sub_folder_name = f"{target_el}{site_counter}_vacancy"
                else:
                    sub_folder_name = f"{target_el}{site_counter}"
                    
                tp = parent_dir / sub_folder_name
                tp.mkdir(exist_ok=True)
                
                # 构建突变后的 POSCAR 资产
                atoms_mod = atoms.copy()
                if action_type == 'vacancy':
                    del atoms_mod[op_idx]
                else:
                    atoms_mod[op_idx].symbol = new_el
                
                # 基于母版历史轨迹的无损拓扑重排矩阵
                orig_unique_elements = []
                for a in atoms:
                    if a.symbol not in orig_unique_elements:
                        orig_unique_elements.append(a.symbol)
                        
                desired_order = []
                for el in orig_unique_elements:
                    if el not in desired_order:
                        desired_order.append(el)
                    if action_type == 'replace' and el == target_el and new_el not in orig_unique_elements:
                        if new_el not in desired_order:
                            desired_order.append(new_el)
                            
                new_indices = []
                for el in desired_order:
                    new_indices.extend([i for i, a in enumerate(atoms_mod) if a.symbol == el])
                    
                atoms_mod = atoms_mod[new_indices]
                    
                ase_write(str(tp / "POSCAR"), atoms_mod, format="vasp", direct=True)
                
                # 复制 KPOINTS 和 slurm 脚本
                for f in ["KPOINTS", "vasp_slurm.sh"]:
                    if Path(f).exists(): shutil.copy2(f, tp / f)
                        
                # 动态自适应调整 INCAR 中的 MAGMOM、Hubbard U 与混合参数
                if Path("INCAR").exists():
                    shutil.copy2("INCAR", tp / "INCAR")
                    p_elements, p_counts, p_has_tm, _, _ = parse_poscar(tp / "POSCAR")
                    
                    overrides = {}
                    to_disable = []
                    
                    if parent_ispin == "2":
                        # 映射母版 U 值到基础元素
                        shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
                        orig_el, _, _, _, _ = parse_poscar(poscar_name)
                        if parent_ldauu_vals and len(parent_ldauu_vals) == len(orig_el):
                            for el, u_val_str in zip(orig_el, parent_ldauu_vals):
                                try: shared_u_dict[el] = float(u_val_str)
                                except ValueError: pass
                                
                        mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(
                            p_elements, p_counts, p_has_tm, 
                            context_name=f"缺陷/掺杂体系-{sub_folder_name}", 
                            u_dict=shared_u_dict
                        )
                        overrides['ISPIN'] = 2
                        overrides['MAGMOM'] = mag_str
                        
                        # 👇 强力覆写混合参数并自动取消注释
                        overrides['AMIX'] = amix_val
                        overrides['BMIX'] = "0.0001"
                        overrides['AMIX_MAG'] = amix_mag_val
                        overrides['BMIX_MAG'] = "0.0001"
                        
                        if p_has_tm:
                            overrides.update({
                                'LDAU': ".TRUE.", 'LDAUTYPE': 2, 
                                'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj
                            })
                    else:
                        overrides['ISPIN'] = 1
                        overrides['AMIX'] = amix_val
                        overrides['BMIX'] = "0.0001"
                        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ', 'AMIX_MAG', 'BMIX_MAG'])
                        
                    smart_modify_incar(tp / "INCAR", overrides, to_disable=to_disable)
                        
                if (tp / "POSCAR").exists():
                    subprocess.run(['vaspkit'], cwd=tp, input="103\n", text=True, capture_output=True)
                    
                print(f"  [√] 子计算域构建完成: ./{parent_dir}/{sub_folder_name}/ (操作全局第 {op_idx+1} 号原子)")
                site_counter += 1
            
        print(f"\n[√] 🎉 所有不等价占位文件夹已成功收纳至 `./{parent_dir}/` 目录下！")
        
    except Exception as e:
        print(f"[-] 解析过程中发生未知异常: {e}")
        sys.exit(1)