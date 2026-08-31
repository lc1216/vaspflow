# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import smart_modify_incar

def run_aimd_workflow(args):
    print("\n" + "="*90)
    print(" 🧭 VASPFLOW AIMD: 动力学前置特定原子精准剥离与高级运行矩阵控制台")
    print("="*90)
    
    if not ASE_AVAILABLE:
        print("[-] 核心错误: AIMD 模块强依赖 ase 模块分析结构！\n    👉 请先在超算 Python 环境中执行: pip install ase")
        return
        
    base_dir = Path(".")
    target_folder = args[0] if len(args) > 0 else "aimd"
    tp = base_dir / target_folder
    
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前执行目录下未检测到任何有效的 CONTCAR 或 POSCAR 资产！")
        return
        
    print(f"[*] 正在从物理资产 【{src_structure.name}】 中精密流式反演超胞晶格...")
    atoms = ase_read(str(src_structure))
    
    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))
    print(f"当前超胞包含的可用元素列表: {', '.join(unique_elements)}")
    
    while True:
        chosen_el = input("\n[?] 请输入准备实施原子切除的手术目标元素符号 (如 Na): ").strip()
        if chosen_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{chosen_el}' 并不存在于当前晶格结构中，请重新输入。")
        
    el_global_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == chosen_el]
    total_el_count = len(el_global_indices)
    print(f"  [+] 成功锁定元素 【{chosen_el}】，超胞内共包含 {total_el_count} 个该原子 (局部序号: 1 到 {total_el_count})。")
    
    user_input = input(f"\n[?] 请输入打算切除的 {chosen_el} 原子序号 (支持多选，用逗号或空格分隔，如 2,5 或 2 5): ").strip()
    
    tokens = [t for t in re.split(r'[\s,，]+', user_input) if t.strip()]
    target_local_indices = []
    
    for token in tokens:
        if token.isdigit():
            val = int(token)
            if 1 <= val <= total_el_count:
                target_local_indices.append(val)
            else:
                print(f"  [-] 警告: 局部序号 {val} 已经超出该元素的最大边界 (1-{total_el_count})，已自动过滤。")
                
    if not target_local_indices:
        print("[-] 交互错误: 未能捕获到任何有效的原子剔除序号。造样流熔断中止。")
        return
        
    unique_local_indices = list(set(target_local_indices))
    global_indices_to_del = sorted([el_global_indices[local_idx - 1] for local_idx in unique_local_indices], reverse=True)
    
    print(f"[*] 正在执行晶格手术，正在无损剔除指定的 {len(global_indices_to_del)} 个 {chosen_el} 局域格点...")
    mutated_atoms = atoms.copy()
    for g_idx in global_indices_to_del:
        del mutated_atoms[g_idx]
        
    tp.mkdir(parents=True, exist_ok=True)
    ase_write(str(tp / "POSCAR"), mutated_atoms, format="vasp", direct=True)
    print(f"  [√] 结构剥离完成！全新动力学初态已导至: ./{target_folder}/POSCAR")
    
    print("\n" + "-"*90)
    print(" 🕹️  AIMD 运行环境矩阵配置中心")
    print("-" * 90)
    
    temp_raw = input("  [?] 输入模拟温度区间 [起始, 结束] (例如 [300, 600] 或 300 600, 默认 [300, 300]): ").strip()
    tebeg_val, teend_val = 300.0, 300.0
    if temp_raw:
        temp_nums = [float(x) for x in re.findall(r'[\d\.]+', temp_raw)]
        if len(temp_nums) >= 2:
            tebeg_val, teend_val = temp_nums[0], temp_nums[1]
        elif len(temp_nums) == 1:
            tebeg_val, teend_val = temp_nums[0], temp_nums[0]

    potim_raw = input("  [?] 输入时间步长 POTIM (单位 fs, 默认 1): ").strip()
    potim_val = float(potim_raw) if potim_raw else 1.0

    nsw_raw = input("  [?] 输入模拟总离子步数 NSW (默认 100): ").strip()
    nsw_val = int(nsw_raw) if nsw_raw else 100

    print("\n  =================== 📊 离子步几何轨迹写入频率 (NBLOCK) ===================")
    print("   建议：1万步以上的长跑，可以输入 10 或 50。这会让 XDATCAR 体积暴瘦，减轻 I/O 阻塞。")
    nblock_raw = input("  [?] 请输入每隔多少个离子步写入一次轨迹 (回车默认 1, 10步写一次请输入 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 1

    print("\n  ===================== 🧬 可选控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 借由与虚拟热库粒子随机碰撞洗牌速度。前期升温/拉平极其强悍稳定。")
    print("   [2] Nosé-Hoover     : 引入热库自由度扩展拉格朗日量。最符合真实物理波动，跑常规 NVT 首选。")
    print("   [3] Langevin 控温器 : 基于随机力与粘滞阻尼耗散。适合非平衡态、高扩散、高阻尼复杂相变体系。")
    mdalgo_raw = input("  [?] 请选择动力学控温算法序号 (1/2/3, 回车默认 1): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 1

    print("\n  =================== 💾 OUTCAR 文本写入频率控制 (NWRITE) ===================")
    print("   [0] 极简输出 : 仅在 OUTCAR 记录首尾结构，电子自洽完全不打印。防范大系统磁盘 I/O 阻塞死锁！")
    print("   [1] 简明输出 : 每一步的原子位置、速度、总力均刷入 OUTCAR。最适合用于中后期动力学轨迹提取。")
    print("   [2] 详细输出 : 每一离子步的每一个电子自洽步细节全部灌入 OUTCAR。文件瞬间暴涨，不推荐长跑。")
    nwrite_raw = input("  [?] 请选择写入频率序号 (0/1/2, 回车默认 0): ").strip()
    nwrite_val = int(nwrite_raw) if nwrite_raw in ['0', '1', '2'] else 0
    print("-" * 90)

    for f in ["INCAR", "KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists():
            shutil.copy2(base_dir / f, tp / f)
            print(f"  [+] 成功平移基础资产快照: ./{target_folder}/{f}")
            
    incar_path = tp / "INCAR"
    if incar_path.exists():
        overrides = {
            'IBRION': 0,
            'NSW': nsw_val,
            'POTIM': potim_val,
            'TEBEG': tebeg_val,
            'TEEND': teend_val,
            'MDALGO': mdalgo_val,
            'NWRITE': nwrite_val,
            'NBLOCK': nblock_val,
            'SMASS': 0,
            'ISYM': 0
        }
        
        mutated_unique = sorted(list(set(mutated_atoms.get_chemical_symbols())))
        if mdalgo_val == 3:
            overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(mutated_unique))
            
        to_disable = ['ISIF', 'EDIFFG']
        smart_modify_incar(incar_path, overrides, to_disable=to_disable)
        print(f"  [√] 动力学高级运行参数交叉熔炼成功！")
        print(f"      👉 已配置参数: [NBLOCK={nblock_val}], [MDALGO={mdalgo_val}], [NWRITE={nwrite_val}], [TEBEG={tebeg_val}], [TEEND={teend_val}]")
            
    print("\n" + "="*90)
    print(f"[√] 🎉 AIMD 变温高级动力学造样空间构筑成功！全量资产已分发至: ./{target_folder}/")
    print("="*90 + "\n")