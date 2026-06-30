# -*- coding: utf-8 -*-
import os
import re
import sys
import shutil
import subprocess
from pathlib import Path

# 尝试动态加载 ASE 与 Spglib 核心架构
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
    """🔒 VASPFLOW 核心辅助函数：分发基础计算资产并强行锁定所有子弛豫任务的参数齐次性"""
    # 1. 唤醒 vaspkit 基础管道流原位组装标准化输入骨架 (INCAR骨架 -> POTCAR -> KPOINTS)
    subprocess.run(['vaspkit'], cwd=target_dir, input="01\n101\nMGPUSR\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{user_inputs['kspace']}\n", text=True, capture_output=True)
    
    # 2. 对齐集群作业脚本（追加绝对路径唯一性校验，完美拦截原位生成模式下的 SameFileError）
    if (base_dir / "vasp_slurm.sh").exists() and base_dir.resolve() != target_dir.resolve():
        shutil.copy2(base_dir / "vasp_slurm.sh", target_dir / "vasp_slurm.sh")
        
    # 3. 解析当前突变结构特异性的 POSCAR 拓扑信息
    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(target_dir / "POSCAR")
    
    # 构筑全量高阶收敛控制字典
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
    
    # 4. 自适应 1.3 倍大 ENCUT 动能截断防护网，从根本上杜绝变胞过程中的 Pulay 假应力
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
            
    # 5. 自旋极化与 Hubbard U 轨道自适应洗牌对齐总线
    if spin_choice == 'y':
        if p_only_metals:
            # 纯金属体系默认关闭自旋并剥离 Hubbard U 标签
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        else:
            # 存在非金属元素时，常驻内存初始化默认 U 值映射字典
            shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
            # 完美承袭母版可能存在的 LDAUU 资产
            if parent_ldauu_vals and len(parent_ldauu_vals) == len(p_elements):
                for el, u_val_str in zip(p_elements, parent_ldauu_vals):
                    try: shared_u_dict[el] = float(u_val_str)
                    except ValueError: pass
                    
            # 唤醒核心引擎计算磁矩字符串与 DFT+U 参数矩阵
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="Defect-Cell", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
    else:
        # 非自旋极化环境强制剥离所有磁性与 Hubbard U 标签
        overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])
        
    # 流式引擎原子级覆写修改 INCAR 实体文件
    smart_modify_incar(target_dir / "INCAR", overrides, to_disable=to_disable)


def run_cell_workflow(args=None):
    """🚀 VASPFLOW CELL：全自动变胞晶格弛豫环境构筑工作流（ISIF=3）"""
    base_dir = Path(".")
    print("\n" + "="*80)
    print(" ⚙️  VASPFLOW 变胞晶格体积弛豫控制台 (ISIF=3)")
    print("="*80)
    
    # 保护防线：拦截缺失 POSCAR 的无效执行
    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW 错误: 当前执行目录下缺失核心母版 POSCAR 文件！")
        return
        
    # 智能路由：判定是原位熔炼还是指定文件夹隔离运行
    is_folder_mode = args and len(args) > 0
    if is_folder_mode:
        target_folder = args[0]
        target_dir = base_dir / target_folder
    else:
        target_dir = base_dir
        
    # 预先反演探测母版 INCAR，提前快照备份 Hubbard U (LDAUU) 数据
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
    spin_choice = input("[?] 是否为本次变胞弛豫开启自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'
    
    # 全参数手动/缺省交互矩阵控制台
    print("-" * 80)
    print(" 🕹️  VASPFLOW CELL 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_inputs = {
        'algo': input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal",
        'nelm': input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200",
        'nsw': input("  -> 输入最大离子步弛豫步数 NSW (默认 200): ").strip() or "200",
        'ediff': input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> 输入对称性控制开关 ISYM (0=关闭, 2=GGA加速, 默认 0): ").strip() or "0",
        'lreal': input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
        'kspace': input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    }
    print("-" * 80)

    # 路径资产调配分发
    if is_folder_mode:
        print(f"[*] 📂 [文件夹模式激活] 正在为您部署专属隔离工作区: ./{target_folder}/")
        target_dir.mkdir(exist_ok=True)
        shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
    else:
        print(f"[*] 🚀 [原位熔炼模式激活] 将直接在当前 POSCAR 同级目录下原位生成/覆写计算输入文件。")
        
    # 调用核心函数进行资产深度组装
    deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
    print("=" * 80 + f"\n[√] 🎉 变胞晶格体积弛豫环境部署就绪！\n")


def run_geo_workflow():
    """🚀 VASPFLOW GEO：固定单胞几何结构离子弛豫环境构筑工作流（ISIF=2）"""
    base_dir = Path(".")
    target_dir = base_dir / "geo"
    
    print("\n" + "="*80)
    print(f" ⚙️  VASPFLOW 固定单胞几何优化工作流 -> [ 目标执行区: ./{target_dir.name}/ ]")
    print("="*80)
    
    # 智能资产甄别：优先继承前序高精 CONTCAR，无 CONTCAR 则降级沿用初始 POSCAR
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists():
        print("[-] VASPFLOW 错误: 当前目录下未检测到任何有效的 POSCAR 或 CONTCAR 引导结构！")
        return
        
    # 收集 GEO 阶段的个性化收敛控制指标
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
            
    # 创建 geo 独立计算文件夹并迁移结构资产
    target_dir.mkdir(exist_ok=True)
    shutil.copy2(src_structure, target_dir / "POSCAR")
    print(f"  [√] 结构资产平移交割完毕: ./{target_dir.name}/POSCAR")
    
    # 批量合规搬运通用前序资产
    for f in ["POTCAR", "INCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists(): shutil.copy2(base_dir / f, target_dir / f)
            
    # 精准控制 vaspkit 标准输入流，打上 KPOINTS 网格印记
    subprocess.run(['vaspkit'], cwd=target_dir, input=f"102\n2\n{user_kspace}\n", text=True, capture_output=True)
    
    # 高精互锁防线：从前序 OUTCAR 中无损缝合精确的三维 FFT 空间三维网格参数 (NGXF, NGYF, NGZF)
    grid = get_fft_grid_from_outcar(".")
    
    overrides = {
        'IBRION': 2,
        'ISIF': 2, # 强行限制单胞体积与基矢形状，仅允许原子在坐标内弛豫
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
    """🚀 VASPFLOW DEFECT：空间群点阵拓扑引导的高通量点缺陷与置换掺杂矩阵生成引擎"""
    base_dir = Path(".")
    print("\n" + "="*90)
    print(" 🧭 VASPFLOW DEFECT: 空间群引导型高通量缺陷与置换掺杂筛选控制台")
    print("="*90)
    
    # 环境体检：拦截缺失核心科学依赖的死锁情况
    if not ASE_SPGLIB_AVAILABLE:
        print("[-] 核心缺陷: 对称性缺陷拓扑分拆强依赖 spglib 与 ase 模块！\n    请在您的超算 Python 环境中执行: pip install spglib ase")
        return
        
    # 1. 锁定高精基础结构源资产
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists():
        print("[-] VASPFLOW 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 缺陷母版结构！")
        return
        
    # 2. 定位缺陷大本营默认输出根目录名为 "defect"
    master_folder_name = args[0] if args and len(args) > 0 else "defect"
    master_path = base_dir / master_folder_name
    master_path.mkdir(exist_ok=True)
    
    # 3. 预先流式解析读取母版 INCAR 的 Hubbard U 设置，防止其丢失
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

    # 4. 一次性参数锁死向导：收集全量缺陷子环境通用的控制字典参数
    print(f"[*] 正在从母版文件【{src_structure.name}】中解耦点阵拓扑结构...")
    atoms = ase_read(str(src_structure))
    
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
    
    # 5. 👑 特异性高级分支：【次序继承性累加删除闸门】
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
            
        # 严格提取该元素在 CONTCAR 内存档的全局物理排布索引
        tgt_indices = [idx for idx, atom in enumerate(atoms) if atom.symbol == chosen_el]
        total_el_atoms = len(tgt_indices)
        print(f"[*] 成功锁定元素 '{chosen_el}' 的全部原子资产（共计 {total_el_atoms} 个）。正在推进次序继承性剥离...")
        
        # 1 到 n 个原子依次发生具有继承性的滚雪球式删除，完美贴合充放电脱嵌建模
        for k in range(1, total_el_atoms + 1):
            rem_atoms = total_el_atoms - k
            folder_name_seq = f"{chosen_el}{rem_atoms}"
            
            mutated_atoms = atoms.copy()
            # 科学规范：必须倒序切除位置索引，否则由于前序格点塌陷会导致后续原子的索引产生严重错位
            indices_to_del = sorted(tgt_indices[:k], reverse=True)
            for idx in indices_to_del: del mutated_atoms[idx]
                
            sub_calc_dir = master_path / folder_name_seq
            sub_calc_dir.mkdir(parents=True, exist_ok=True)
            
            # 写出剥离切除后的全新结构资产
            ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            # 同步灌注变胞计算输入环境
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
            print(f"  [√] 次序缺陷子空间组装完毕: ./{master_folder_name}/{folder_name_seq}/ (剩余该种原子数: {rem_atoms})")
            
        print("\n" + "="*90)
        print(f"[√] 🎉 链式次序缺陷衍生矩阵全面铺设大功告成！全量资产已完美封存至: ./{master_folder_name}/")
        print("="*90 + "\n")
        return  # 原位割接，直接跳出后续的常规空间群等效位点占位分支

    # 6. 🔬 空间群点阵拓扑对齐解析（强类型属性点号调用，彻底封杀 spglib 新版本下的过时警告）
    cell_data = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    sym_dataset = spglib.get_symmetry_dataset(cell_data, symprec=1e-5)
    
    if sym_dataset is None:
        print("[-] 对称性缺陷: Spglib 晶体群矩阵反演变换失败，晶格学寻址流被迫熔断。")
        return
        
    spacegroup_str = sym_dataset.international
    spacegroup_num = sym_dataset.number
    equiv_atoms_array = sym_dataset.equivalent_atoms
    
    print(f"[√] 空间群拓扑寻址识别成功:  ⭐ {spacegroup_str} (No. {spacegroup_num}) ⭐")
    
    # 依据对称性等效规则对全胞原子进行汇流分装
    unique_reps = np.unique(equiv_atoms_array)
    site_matrix = {}
    for rep in unique_reps:
        elem = atoms[rep].symbol
        multiplicity = np.sum(equiv_atoms_array == rep)
        if elem not in site_matrix: site_matrix[elem] = []
        site_matrix[elem].append({'rep_idx': rep, 'mult': multiplicity})
        
    # 对每种元素的不等效占位进行稳固排序，确保 Site 编号永远具有确定性
    for elem in site_matrix:
        site_matrix[elem].sort(key=lambda x: x['rep_idx'])

    # 打印晶体学不等效占位拓扑矩阵大表
    print("\n当前晶格可用原子不等效位点拓扑矩阵大表:")
    print("-" * 50)
    elem_idx_map = {}
    for idx, elem in enumerate(sorted(site_matrix.keys()), 1):
        elem_idx_map[idx] = elem
        print(f" [{idx}] 元素化学符号: {elem:2s} -> 当前超胞内共包含 {len(site_matrix[elem]):d} 个不等效晶格占位:")
        for site_num, s_data in enumerate(site_matrix[elem], 1):
            print(f"      📍 位点 Site {site_num}: 轴向代表原子全局编号 #{s_data['rep_idx'] + 1:<3d} | 该对称点位多重度 (Multiplicity): {s_data['mult']}")
    print("-" * 50)

    # 7. 选择准备施加缺陷手术的原子种类
    chosen_input = input("\n[?] 请选择准备施加突变的目标元素序号或名称 (支持多选，用空格分隔，如 1 2 或 Na): ").strip()
    chosen_elements = []
    
    for token in chosen_input.split():
        if token.isdigit() and int(token) in elem_idx_map: chosen_elements.append(elem_idx_map[int(token)])
        elif token in site_matrix: chosen_elements.append(token)
            
    if not chosen_elements:
        print("[-] 交互错误: 未捕获到合规的元素勾选意向。点缺陷流程中止。")
        return
        
    # 8. 锁定缺陷工作机制（抠除空位 vs 异价置换掺杂）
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

    # 9. 🎮 缺陷空间布局核心大分裂矩阵循环
    print(f"\n>>> 正在全自动向目标总收纳域 ./{master_folder_name}/ 派发缺陷子计算大阵列...")
    
    for elem in chosen_elements:
        # 核心条件预检：动态判定当前种类的元素是否具备 2 个或以上的不等效点位
        has_multiple_sites = len(site_matrix[elem]) >= 2
        
        for site_idx, s_data in enumerate(site_matrix[elem], 1):
            rep_global_idx = s_data['rep_idx']
            mutated_atoms = atoms.copy()
            
            # 极简命名规范：如果某种元素等效位点只有一个，site_str 彻底留空；仅在多位点时注入 1, 2... 进行物理区分
            site_str = str(site_idx) if has_multiple_sites else ""
            
            if mode_choice == "1":
                # 路线一：挖去代表格点，冠以 _vac 标识
                defect_label = f"{elem}{site_str}_vac"
                del mutated_atoms[rep_global_idx]
            else:
                # 路线二：原位篡改元素符号，冠以简练的 _客体原子 标识
                defect_label = f"{elem}{site_str}_{substitute_el}"
                mutated_atoms[rep_global_idx].symbol = substitute_el
                
            # 构筑精细亚隔离独立执行空间
            sub_calc_dir = master_path / defect_label
            sub_calc_dir.mkdir(parents=True, exist_ok=True)
            
            # 刷入特异性的 POSCAR，并统一灌注同步计算输入文件
            ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
            print(f"  [√] 缺陷/掺杂子环境装配就绪: ./{master_folder_name}/{defect_label}/")
            
    print("\n" + "="*90)
    print(f"[√] 🎉 空间群点阵高通量缺陷矩阵分发大获成功！全量环境均妥善保留至 ./{master_folder_name}/ 目录下。")
    print("="*90 + "\n")