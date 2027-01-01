# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, smart_modify_incar, TM_DATA
from external import run_vaspkit
from errors import VaspflowError


def run_neb1_workflow(args=None, target_base=None):
    neb_base = Path(target_base) if target_base else Path(args[0] if (args and len(args) > 0) else "neb")
    neb_base.mkdir(parents=True, exist_ok=True)
    
    print("\n======================================================================================")
    print(f" 🧭 VASPFLOW NEB 工作流 (一): 原地智能衍生缺陷初末态 ➡️ [ 目标输出域: {neb_base}/IS/ 与 {neb_base}/FS/ ]")
    print("======================================================================================")
    
    if not ASE_AVAILABLE:
        raise VaspflowError("核心错误: 结构衍生功能强依赖 ASE 模块，请先执行: pip install ase")
        
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        src_structure = Path("CONTCAR")
        print(f"  [+] 成功提取当前目录下的高级基态弛豫资产: ./CONTCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        src_structure = Path("POSCAR")
        print(f"  [-] 警告: 未找到 CONTCAR，降级采用当前目录下的初始结构: ./POSCAR")
    else:
        raise VaspflowError("VASPFLOW 错误: 当前执行目录下未检测到任何有效的 CONTCAR 或 POSCAR 引导结构！")
        
    print(f"[*] 正在从母版 【{src_structure}】 中解耦晶格拓扑并建立原子索引库...")
    atoms = ase_read(str(src_structure))
    
    elements_map = {}
    for idx, atom in enumerate(atoms):
        sym = atom.symbol
        if sym not in elements_map:
            elements_map[sym] = []
        elements_map[sym].append(idx)
        
    print("-" * 70)
    for elem, entries in elements_map.items():
        print(f"  -> 元素 【{elem:2s}】: 当前超胞内共包含 {len(entries):3d} 个原子")
    print("-" * 70)
    
    while True:
        target_elem = input("1. 请输入准备进行迁移/脱出行为的缺陷元素种类 (如 Na): ").strip()
        if target_elem in elements_map:
            break
        print(f"[-] 元素 '{target_elem}' 并不存在于当前晶胞拓扑中，请重新输入。")
        
    elem_entries = elements_map[target_elem]
    total_count = len(elem_entries)
    print(f"\n[+] 已锁定缺陷筛选子库 【{target_elem}】 (局部坐标序号范围: 1 - {total_count})")
    
    while True:
        try:
            idx_start = int(input(f"2. 请输入【IS 起点迁移原子（即 FS 空位位点）】的局部序号 (1-{total_count}): "))
            idx_target = int(input(f"3. 请输入【FS 终点空位占据（即 IS 空位位点）】的局部序号 (1-{total_count}): "))
            if idx_start != idx_target and 1 <= idx_start <= total_count and 1 <= idx_target <= total_count:
                break
            print("[-] 错误: 起使迁移原子位置与目标占据位点不能重合，且输入的序号必须在有效范围内！")
        except ValueError:
            print("[-] 输入无效，请输入纯整数序号。")
        
    global_start_idx = elem_entries[idx_start - 1]
    global_target_idx = elem_entries[idx_target - 1]
    
    is_atoms = atoms.copy()
    target_pos = is_atoms[global_target_idx].position.copy()
    del is_atoms[global_target_idx]
    
    fs_atoms = is_atoms.copy()
    moving_idx_in_is = global_start_idx - 1 if global_start_idx > global_target_idx else global_start_idx
    fs_atoms[moving_idx_in_is].position = target_pos
    
    (neb_base / "IS").mkdir(parents=True, exist_ok=True)
    (neb_base / "FS").mkdir(parents=True, exist_ok=True)
    
    ase_write(str(neb_base / "IS" / "POSCAR"), is_atoms, format="vasp", direct=True)
    ase_write(str(neb_base / "FS" / "POSCAR"), fs_atoms, format="vasp", direct=True)
    print(f"\n[√] 两端缺陷结构解耦映射成功！\n  -> 初始态结构: {neb_base}/IS/POSCAR\n  -> 末尾态结构: {neb_base}/FS/POSCAR")
    
    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    
    if Path("INCAR").exists():
        try:
            poscar_to_read = "CONTCAR" if (Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0) else "POSCAR"
            with open(poscar_to_read, 'r') as pf:
                plines = pf.readlines()
            parent_elements = plines[5].strip().split()
            if not parent_elements[0].isalpha():
                parent_elements = []
                for atom in atoms:
                    if atom.symbol not in parent_elements:
                        parent_elements.append(atom.symbol)
            
            parent_ldauu = None
            with open("INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'ISPIN' and v.split() and v.split()[0].split('(')[0] == '2':
                        parent_has_spin = True
                    if k.upper() == 'LDAUU':
                        parent_ldauu = v.split()
                        
            if parent_ldauu and len(parent_ldauu) == len(parent_elements):
                for el, u_val_str in zip(parent_elements, parent_ldauu):
                    try:
                        shared_u_dict[el] = float(u_val_str)
                    except ValueError:
                        pass
                print(f"  [√] [参数对齐] 成功自动反演并继承同级母版 Hubbard U 参数: {shared_u_dict}")
        except Exception as e: 
            print(f"  [-] 提示: 自动解析同级母版 INCAR 特征时跳过 ({e})")

    if parent_has_spin:
        print("  [√] [自旋检测] 监测到同级母版开启了自旋极化 (ISPIN=2)。子环境将联动继承该设定。")
    else:
        print("  [-] [自旋检测] 同级母版未开启自旋极化。子环境将强制锁定为无自旋模式。")

    k_input_val = "0.04"
    if Path("KPOINTS").exists():
        try:
            with open("KPOINTS", 'r', encoding='utf-8', errors='ignore') as kf:
                first_line = kf.readline()
            match = re.search(r"K-Spacing(?:.*?):\s*([\d\.]+)", first_line, re.IGNORECASE)
            if match: 
                k_input_val = match.group(1).strip()
                print(f"  [√] [网格检测] 成功自动对齐母版 K-Spacing 步长数值: {k_input_val}")
        except Exception as e: 
            print(f"  [-] 提示: 解析母版 KPOINTS grid 特征时跳过 ({e})")

    grid = get_fft_grid_from_outcar(".")

    for folder in ["IS", "FS"]:
        target_dir = neb_base / folder
        if Path("INCAR").exists():
            shutil.copy2("INCAR", target_dir / "INCAR")
        if Path("vasp_slurm.sh").exists():
            shutil.copy2("vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
        print(f"  [*] 正在 [{target_dir}] 子目录下唤醒 vaspkit (103) 自动组装缺陷态 POTCAR...")
        ok, msg = run_vaspkit(target_dir, "103\n")
        if not ok:
            print(f"  [!] vaspkit 生成 POTCAR 失败: {msg}")
        print(f"  [*] 正在 [{target_dir}] 子目录下唤醒 vaspkit 自动重构 KPOINTS (注入参数: {k_input_val})...")
        if str(k_input_val).strip() in ["0", "0.0"]:
            ok, msg = run_vaspkit(target_dir, "102\n1\n1 1 1\n")
        else:
            ok, msg = run_vaspkit(target_dir, f"102\n2\n{k_input_val}\n")
        if not ok:
            print(f"  [!] vaspkit 生成 KPOINTS 失败: {msg}")
        
        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
        
        overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 2, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
        to_disable = ["IMAGES", "SPRING", "LCLIMB", "IOPT", "ICHAIN", "POTIM"]
        
        if parent_has_spin:
            if p_only_metals:
                overrides['ISPIN'] = 1
                to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
            else:
                mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name=f"NEB-{folder}", u_dict=shared_u_dict)
                overrides['ISPIN'] = 2
                # 无过渡金属时 helper 返回空串，绝不能写出无值的 MAGMOM 行
                if mag_str:
                    overrides['MAGMOM'] = mag_str
                if p_has_tm:
                    overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        else:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
            
        if grid:
            overrides.update(grid)
        smart_modify_incar(target_dir / "INCAR", overrides, to_disable)
        
    print("\n" + "=" * 90)
    print(f"[√] 🎉 缺陷两端端点子环境 [{neb_base}/IS] 与 [{neb_base}/FS] 全量构建完毕！")
    print("======================================================================================")
