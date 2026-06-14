# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path

try:
    import spglib
    import numpy as np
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

# 从核心工具库中引入基础配置数据库
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, smart_modify_incar, TM_DATA

def run_neb1_workflow(args):
    """🚀 VASPFLOW NEB-1 : 原地智能衍生缺陷初末态并联动 vaspkit 自动洗牌"""
    target_neb_name = args[0] if len(args) > 0 else "neb"
    neb_base = Path(target_neb_name)
    
    print("\n======================================================================================")
    print(f" 🧭 VASPFLOW NEB 工作流 (一): 原地智能衍生缺陷初末态 ➡️ [ 目标输出域: ./{target_neb_name}/ ]")
    print("======================================================================================")
    
    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构衍生功能强依赖 ASE 模块，请先在环境中执行: pip install ase")
        sys.exit(1)
        
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        src_structure = Path("CONTCAR")
        print(f"  [+] 成功提取当前目录下的高级基态弛豫资产: ./CONTCAR")
    elif Path("POSCAR").exists():
        src_structure = Path("POSCAR")
        print(f"  [-] 警告: 未找到 CONTCAR，降级采用当前目录下的初始结构: ./POSCAR")
    else:
        print("[-] VASPFLOW 错误: 当前执行目录下未检测到任何有效的 CONTCAR 或 POSCAR 引导结构！")
        sys.exit(1)
        
    print(f"[*] 正在从母版 【{src_structure}】 中解耦晶格拓扑并建立原子索引库...")
    atoms = ase_read(str(src_structure))
    
    elements_map = {}
    for idx, atom in enumerate(atoms):
        sym = atom.symbol
        if sym not in elements_map: elements_map[sym] = []
        elements_map[sym].append(idx)
        
    print("-" * 70)
    for elem, entries in elements_map.items():
        print(f"  -> 元素 【{elem:2s}】: 当前超胞内共包含 {len(entries):3d} 个原子")
    print("-" * 70)
    
    while True:
        target_elem = input("1. 请输入准备进行迁移/脱出行为的缺陷元素种类 (如 Na): ").strip()
        if target_elem in elements_map: break
        print(f"[-] 元素 '{target_elem}' 并不存在于当前晶胞拓扑中，请重新输入。")
        
    elem_entries = elements_map[target_elem]
    total_count = len(elem_entries)
    print(f"\n[+] 已锁定缺陷筛选子库 【{target_elem}】 (局部坐标序号范围: 1 - {total_count})")
    
    while True:
        try:
            idx_start = int(input(f"2. 请输入【IS 起点迁移原子（即 FS 空位位点）】的局部序号 (1-{total_count}): "))
            idx_target = int(input(f"3. 请输入【FS 终点空位占据（即 IS 空位位点）】的局部序号 (1-{total_count}): "))
            if idx_start != idx_target and 1 <= idx_start <= total_count and 1 <= idx_target <= total_count: break
            print("[-] 错误: 起使迁移原子位置与目标占据位点不能重合，且输入的序号必须在有效范围内！")
        except ValueError: print("[-] 输入无效，请输入纯整数序号。")
        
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
    print(f"\n[√] 两端缺陷结构解耦映射成功！\n  -> 初始态结构: ./{target_neb_name}/IS/POSCAR\n  -> 末尾态结构: ./{target_neb_name}/FS/POSCAR")
    
    # 👑 核心重构点：全量流式反演解析同级母版 INCAR 资产，精准识别自旋极化与 Hubbard U 状态
    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    
    if Path("INCAR").exists():
        try:
            poscar_to_read = "CONTCAR" if (Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0) else "POSCAR"
            with open(poscar_to_read, 'r') as pf: plines = pf.readlines()
            parent_elements = plines[5].strip().split()
            if not parent_elements[0].isalpha():
                parent_elements = []
                for atom in atoms:
                    if atom.symbol not in parent_elements: parent_elements.append(atom.symbol)
            
            parent_ldauu = None
            with open("INCAR", 'r', encoding='utf-8', errors='ignore') as inf: ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.split('#')[0].split('!')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'ISPIN' and v == '2':
                        parent_has_spin = True
                    if k.upper() == 'LDAUU':
                        parent_ldauu = v.split()
                        
            if parent_ldauu and len(parent_ldauu) == len(parent_elements):
                for el, u_val_str in zip(parent_elements, parent_ldauu):
                    try: shared_u_dict[el] = float(u_val_str)
                    except ValueError: pass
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
            with open("KPOINTS", 'r', encoding='utf-8', errors='ignore') as kf: first_line = kf.readline()
            match = re.search(r"K-Spacing\s+Value\s+to\s+Generate\s+K-Mesh:\s*([\d\.]+)", first_line, re.IGNORECASE)
            if match: k_input_val = match.group(1).strip(); print(f"  [√] [网格检测] 成功自动对齐母版 K-Spacing 步长数值: {k_input_val}")
        except Exception as e: print(f"  [-] 提示: 解析母版 KPOINTS grid 特征时跳过 ({e})")

    grid = get_fft_grid_from_outcar(".")

    for folder in ["IS", "FS"]:
        target_dir = neb_base / folder
        if Path("INCAR").exists(): shutil.copy2("INCAR", target_dir / "INCAR")
        if Path("vasp_slurm.sh").exists(): shutil.copy2("vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
        print(f"  [*] 正在 [./{target_dir}] 子目录下唤醒 vaspkit (103) 自动组装缺陷态 POTCAR...")
        subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
        print(f"  [*] 正在 [./{target_dir}] 子目录下唤醒 vaspkit (102->2) 自动重构 KPOINTS (重构注入参数: {k_input_val})...")
        subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{k_input_val}\n", text=True, capture_output=True)
        
        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
        
        overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 2, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
        to_disable = ["IMAGES", "SPRING", "LCLIMB", "IOPT", "ICHAIN", "POTIM"]
        
        # 👑 核心控制总线：根据同级母版的自旋极化决断，实施分支覆盖或强力剥离
        if parent_has_spin:
            if p_only_metals:
                overrides['ISPIN'] = 1
                to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
            else:
                mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name=f"NEB-{folder}", u_dict=shared_u_dict)
                overrides.update({'ISPIN': 2, 'MAGMOM': mag_str})
                if p_has_tm:
                    overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        else:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
            
        if grid: overrides.update(grid)
        smart_modify_incar(target_dir / "INCAR", overrides, to_disable)
        
    print("\n" + "=" * 90)
    print(f"[√] 🎉 缺陷两端端点子环境 [./{target_neb_name}/IS] 与 [./{target_neb_name}/FS] 全量构建完毕！")
    print("======================================================================================")


def run_neb2_workflow(args):
    """🚀 VASPFLOW NEB-2 : 跨周期路径智能插值与 VASP 原生标准 NEB 控制块注入"""
    if len(args) > 0:
        neb_dir = Path(args[0])
    elif Path("IS").exists() and Path("FS").exists():
        neb_dir = Path(".")
    else:
        neb_dir = Path("neb")

    if not neb_dir.exists() or not neb_dir.is_dir():
        print(f"[-] 错误: 未检测到有效的 NEB 计算工作空间！当前或指定目录下缺失 IS/FS 端点。")
        sys.exit(1)
        
    current_origin = Path.cwd()
    os.chdir(neb_dir)
    print("\n======================================================================================")
    print(" 🧭 VASPFLOW NEB 工作流 (二): 跨周期智能路径插值与算力核数对齐控制")
    print("======================================================================================")
    
    if not Path("IS").exists() or not Path("FS").exists():
        print("[-] 错误: 工作空间内未检测到标准的端点文件夹 IS 或 FS！请确认两端计算已完毕。")
        os.chdir(current_origin); sys.exit(1)
        
    n_replicas = int(input("[?] 请输入期望的 NEB 路径总图像数 NUMBER_OF_REPLICA (含端点IS/FS, 默认 7): ").strip() or 7)
    end_folder = f"{n_replicas - 1:02d}"
    images_count = n_replicas - 2
    
    is_structure = "IS/CONTCAR" if (Path("IS/CONTCAR").exists() and Path("IS/CONTCAR").stat().st_size > 0) else "IS/POSCAR"
    fs_structure = "FS/CONTCAR" if (Path("FS/CONTCAR").exists() and Path("FS/CONTCAR").stat().st_size > 0) else "FS/POSCAR"
    
    print(f"  [+] 成功捕获初始端点（00）插值源变体: {is_structure}")
    print(f"  [+] 成功捕获末尾端点（{end_folder}）插值源变体: {fs_structure}")
    
    is_atoms = ase_read(is_structure)
    fs_atoms = ase_read(fs_structure)
    
    diff_mic, _ = find_mic(fs_atoms.get_positions() - is_atoms.get_positions(), is_atoms.get_cell(), is_atoms.get_pbc())
    pbc_displacements = np.linalg.norm(diff_mic, axis=1)
    
    moving_indices = np.where(pbc_displacements > 0.8)[0]
    if len(moving_indices) == 0:
        moving_indices = np.array([np.argmax(pbc_displacements)])
        
    skeleton_indices = np.array([i for i in range(len(is_atoms)) if i not in moving_indices])
    
    current_positions = fs_atoms.get_positions()
    for idx in skeleton_indices:
        current_positions[idx] = is_atoms.get_positions()[idx] + diff_mic[idx]
    fs_atoms.set_positions(current_positions)
    
    choice = input("\n[算法选择] 请选择全自动路径切割插值算法方案:\n  [1] IDPP (增强势能插值 - 强烈推荐)\n  [2] Linear (标准笛卡尔直线插值)\n  请输入选项序号 (默认 1): ").strip() or "1"
    interp_method = 'idpp' if choice == '1' else 'linear'
    
    print(f"\n[*] 正在唤醒内置 ASE 【{interp_method.upper()}】 路径矩阵迭代计算...")
    images = [is_atoms] + [is_atoms.copy() for _ in range(images_count)] + [fs_atoms]
    
    neb_obj = NEB(images, method='improvedtangent')
    try:
        neb_obj.interpolate(method=interp_method, mic=False)
    except Exception as e:
        print(f"[-] 提示: {interp_method.upper()} 迭代抛出异常 ({e})。系统已自动降级为 Linear 直线段模式...")
        images = [is_atoms] + [is_atoms.copy() for _ in range(images_count)] + [fs_atoms]
        neb_obj = NEB(images, method='improvedtangent')
        neb_obj.interpolate(method='linear', mic=False)
        
    try:
        all_positions = np.array([img.get_positions() for img in images])
        mean_skeleton_positions = np.mean(all_positions[:, skeleton_indices, :], axis=0)
        skeleton_symbols = [images[0][i].symbol for i in skeleton_indices]
        
        migrating_symbols = []
        migrating_positions = []
        for idx in moving_indices:
            sym = images[0][idx].symbol
            for r in range(n_replicas):
                migrating_symbols.append(sym)
                migrating_positions.append(all_positions[r, idx, :])
                
        stacked_symbols = skeleton_symbols + migrating_symbols
        stacked_positions = np.vstack([mean_skeleton_positions, migrating_positions])
        
        stacked_structure = Atoms(symbols=stacked_symbols, positions=stacked_positions, cell=images[0].get_cell(), pbc=images[0].get_pbc())
        ase_write("POSCAR_stacked", stacked_structure, format="vasp", direct=True)
        print(f"  [√] [路径检查] 成功派生内收型【骨架单层均值+缺陷直道叠盘】文件: ./POSCAR_stacked")
    except Exception as e:
        print(f"  [-] 警告: 尝试构筑内收型叠盘 POSCAR 时发生未知畸变 ({e})")

    path_base = Path("path")
    path_base.mkdir(exist_ok=True)
    
    print(f"\n>>> 正在向 path/00 - path/{end_folder} 阶梯序列派发镜像并平移资产...")
    for idx in range(n_replicas):
        img_dir = path_base / f"{idx:02d}"
        img_dir.mkdir(parents=True, exist_ok=True)
        
        if idx == 0: shutil.copy2(is_structure, img_dir / "POSCAR")
        elif idx == n_replicas - 1: shutil.copy2(fs_structure, img_dir / "POSCAR")
        else: ase_write(str(img_dir / "POSCAR"), images[idx], format="vasp", direct=True)
            
        for f in ["POTCAR", "KPOINTS"]:
            if Path(f"IS/{f}").exists(): shutil.copy2(f"IS/{f}", img_dir / f)
            
    for f in ["INCAR", "KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if Path(f"IS/{f}").exists(): shutil.copy2(f"IS/{f}", path_base / f)
        
    shutil.copy2(is_structure, path_base / "POSCAR")
    print(f"  [√] [区域互锁] 成功向主干路径域分发主参考结构资产: ./{path_base}/POSCAR")
        
    if Path("IS/vasp_slurm.sh").exists():
        with open("IS/vasp_slurm.sh", 'r') as sf: slurm_lines = sf.readlines()
        modified_slurm = []
        task_pattern = re.compile(r'^(\s*#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\s*=?\s*)(\d+)(.*)')
        for line in slurm_lines:
            match = task_pattern.match(line)
            if match:
                current_tasks = int(match.group(2))
                new_tasks = (current_tasks // images_count) * images_count
                if new_tasks > 0:
                    modified_slurm.append(f"{match.group(1)}{new_tasks}{match.group(3)}\n")
                    print(f"  [+] [算力对齐] 总分配核心数自适应重排: {current_tasks} 核 ➡️ {new_tasks} 核 (确保负载均衡)")
                    continue
            modified_slurm.append(line)
        with open(path_base / "vasp_slurm.sh", 'w') as sf: sf.writelines(modified_slurm)
            
    spring_val = float(input("\n[?] 请输入 NEB 弹簧力常量 SPRING (格式为负实数, 回车默认 -5.0): ").strip() or -5.0)
    
    tags_to_strip = ["IMAGES", "SPRING", "IBRION", "POTIM", "LCLIMB", "ICHAIN", "IOPT", "LWAVE", "LCHARG", "ISIF"]
    smart_modify_incar(path_base / "INCAR", {}, to_disable=tags_to_strip)
    
    neb_template = f"""
# =====================================================================
# 🧭 NEB & CI-NEB Transition State Search Control Block
# =====================================================================
IMAGES = {images_count}         # Number of intermediate images between IS and FS
SPRING = {spring_val:.1f}       # Spring force constant (eV/A^2) connecting replicas
IBRION = 3            # Quick-Min optimizer for standard VASP NEB (or VTST main switch)
POTIM  = 0.05         # Step size for optimization vector scaling (Must be > 0 for native VASP NEB)
ISIF   = 2            # Fix cell shape/volume, relax atomic positions only
LCHARG = .FALSE.      # Disable CHGCAR output to drastically save disk space
LWAVE  = .FALSE.      # Disable WAVECAR output to drastically save disk space

# --- Climbing Image Control (Toggle CI-NEB / Standard NEB Mode) ---
LCLIMB = .FALSE.      # .FALSE. -> Standard NEB (Regular Elastic Band Mode) [DEFAULT]
# LCLIMB = .TRUE.       # .TRUE.  -> Activate CI-NEB (Climbing Image enabled)
"""
    with open(path_base / "INCAR", "a", encoding="utf-8") as f:
        f.write(neb_template)
        
    print("\n" + "=" * 80)
    print(f"[√] 🎉 NEB 跨周期路径插值环境组装成功！目标路径执行区: {path_base.resolve()}/")
    print("=" * 80)
    os.chdir(current_origin)


def run_neb3_workflow(args=None):
    """🚀 VASPFLOW NEB-3 : 过渡态链式无损续算空间构建引擎"""
    cwd = Path.cwd()
    print("\n======================================================================================")
    print(" 🧭 VASPFLOW NEB 工作流 (三): 过渡态收敛资产链式续算空间组装面板")
    print("======================================================================================")
    
    img_dirs = [d for d in cwd.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)]
    img_dirs.sort(key=lambda x: x.name)
    
    if len(img_dirs) < 2:
        print("[-] 错误: 在当前执行目录下未检测到合规的 NEB 镜像文件夹序列 (00, 01...)")
        return
        
    end_folder = img_dirs[-1].name
    
    if cwd.name == "path":
        restart_base = cwd.parent / "path_restart"
    else:
        restart_base = cwd / "path_restart"
        
    print(f"[*] 智能判定成功！全新的过渡态续算环境将部署至: ./{restart_base.name}/")
    restart_base.mkdir(exist_ok=True)
    
    print(f"[*] 正在跨目录拉平原子资产拓扑结构...")
    for d_path in img_dirs:
        d = d_path.name
        target_img_dir = restart_base / d
        target_img_dir.mkdir(parents=True, exist_ok=True)
        
        if d == "00" or d == end_folder:
            shutil.copy2(d_path / "POSCAR", target_img_dir / "POSCAR")
            print(f"  [+] 边界端点 {d} : 继承固定格点 POSCAR 成功")
        else:
            src_contcar = d_path / "CONTCAR"
            if src_contcar.exists() and src_contcar.stat().st_size > 0:
                shutil.copy2(src_contcar, target_img_dir / "POSCAR")
                print(f"  [√] 演化镜像 {d} : 成功将最新 CONTCAR 转变为新 POSCAR")
            else:
                shutil.copy2(d_path / "POSCAR", target_img_dir / "POSCAR")
                print(f"  [-] 演化镜像 {d} : 未检测到有效 CONTCAR，降级沿用旧 POSCAR")
                
        for f in ["POTCAR", "KPOINTS"]:
            if (cwd / f).exists(): shutil.copy2(cwd / f, target_img_dir / f)

    for f in ["KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if (cwd / f).exists(): shutil.copy2(cwd / f, restart_base / f)
        
    shutil.copy2(restart_base / "00" / "POSCAR", restart_base / "POSCAR")
    print(f"  [√] 主干环境 : 主启动参考文件 ./{restart_base.name}/POSCAR 部署成功")

    print("-" * 86)
    spin_choice = input("[?] 是否开启自旋极化计算以进行更精准的续算？ (y/n, 默认 y): ").strip().lower() or 'y'
    
    shutil.copy2(cwd / "INCAR", restart_base / "INCAR")
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(restart_base / "00" / "POSCAR")
    
    if spin_choice == 'y':
        print(f"  [*] 正在为续算 INCAR 重组自旋及 Hubbard U 资产矩阵...")
        if p_only_metals:
            overrides = {'ISPIN': 1}
            to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        else:
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            try:
                parent_ldauu = None
                with open(cwd / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf: ilines = inf.readlines()
                for iline in ilines:
                    iline_clean = iline.split('#')[0].split('!')[0].strip()
                    if '=' in iline_clean:
                        k, v = map(str.strip, iline_clean.split('=', 1))
                        if k.upper() == 'LDAUU': parent_ldauu = v.split(); break
                if parent_ldauu and len(parent_ldauu) == len(p_elements):
                    for el, u_val_str in zip(p_elements, parent_ldauu):
                        try: shared_u_dict[el] = float(u_val_str)
                        except ValueError: pass
            except Exception: pass
            
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="NEB-Restart", u_dict=shared_u_dict)
            overrides = {'ISPIN': 2, 'MAGMOM': mag_str}
            to_disable = []
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
                
        smart_modify_incar(restart_base / "INCAR", overrides, to_disable=to_disable)
        print(f"  [√] 自旋完全体 INCAR 调整完毕 (ISPIN=2, MAGMOM 磁矩已刷新)")
    else:
        print(f"  [*] 正在彻底从续算 INCAR 中剥离自旋与所有 Hubbard U 资产...")
        overrides = {'ISPIN': 1}
        to_disable = ['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ']
        smart_modify_incar(restart_base / "INCAR", overrides, to_disable=to_disable)
        print(f"  [√] 闭合自旋 INCAR 调整完毕 (ISPIN=1, 磁矩与 LDAU 标签已彻底移除)")
        
    print("=" * 86)
    print(f"[√] 🎉 过渡态续算环境完美搭建完毕！请切换至新目录执行提交：")
    print(f"    👉 cd {restart_base.resolve()}")
    print(f"    👉 sbatch vasp_slurm.sh")
    print("======================================================================================")