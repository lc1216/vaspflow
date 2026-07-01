# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
from pathlib import Path

# 尝试安全注入 ASE 核心结构读取架构
try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

# 从底层核心工具库中引入流式 INCAR 修改引擎
from core import smart_modify_incar  #[cite: 1]


def run_aimd_workflow(args):
    """🚀 VASPFLOW AIMD: 隔离区构筑、特定原子精准剥离、及动力学（含 NBLOCK 离子步轨迹稀释控制）INCAR 深度熔炼"""
    print("\n" + "="*90)
    print(" 🧭 VASPFLOW AIMD: 动力学前置特定原子精准剥离与高级运行矩阵控制台")
    print("="*90)
    
    if not ASE_AVAILABLE:
        print("[-] 核心错误: AIMD 模块强依赖 ase 模块分析结构！\n    👉 请先在超算 Python 环境中执行: pip install ase")
        return
        
    base_dir = Path(".")
    # 确定目标隔离区命名路由
    target_folder = args[0] if len(args) > 0 else "aimd"
    tp = base_dir / target_folder
    
    # 1. 甄别并截获高精结构源（优先前序 CONTCAR，无 CONTCAR 则降级沿用 POSCAR）
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists():
        print("[-] VASPFLOW 错误: 当前执行目录下未检测到任何有效的 CONTCAR 或 POSCAR 资产！")
        return
        
    print(f"[*] 正在从物理资产 【{src_structure.name}】 中精密流式反演超胞晶格...")
    atoms = ase_read(str(src_structure))
    
    # 2. 跨元素群析出可用原子符号
    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))
    print(f"当前超胞包含的可用元素列表: {', '.join(unique_elements)}")
    
    # 3. 互动式交互锁定目标化学元素
    while True:
        chosen_el = input("\n[?] 请输入准备实施原子切除的手术目标元素符号 (如 Na): ").strip()
        if chosen_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{chosen_el}' 并不存在于当前晶格结构中，请重新输入。")
        
    # 4. 抽取该元素的全局格点映射大表
    el_global_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == chosen_el]
    total_el_count = len(el_global_indices)
    print(f"  [+] 成功锁定元素 【{chosen_el}】，超胞内共包含 {total_el_count} 个该原子 (局部序号: 1 到 {total_el_count})。")
    
    # 5. 交互收集打算剔除的特异性局部原子序号
    user_input = input(f"\n[?] 请输入打算切除的 {chosen_el} 原子序号 (支持多选，用逗号或空格分隔，如 2,5 或 2 5): ").strip()
    
    # 正则流式鲁棒清洗输入文本噪音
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
        
    # 去重并映射回 ASE 内存大表的 0-based 全局物理排布索引
    unique_local_indices = list(set(target_local_indices))
    global_indices_to_del = [el_global_indices[local_idx - 1] for local_idx in unique_local_indices]
    
    # 核心避错死锁防线：必须依照全局索引由大到小进行【降级倒序排列】依次切除！
    global_indices_to_del = sorted(global_indices_to_del, reverse=True)
    
    print(f"[*] 正在执行晶格手术，正在无损剔除指定的 {len(global_indices_to_del)} 个 {chosen_el} 局域格点...")
    mutated_atoms = atoms.copy()
    for g_idx in global_indices_to_del:
        del mutated_atoms[g_idx]
        
    # 6. 派发并刷写全新的结构资产至专属子目录
    tp.mkdir(parents=True, exist_ok=True)
    ase_write(str(tp / "POSCAR"), mutated_atoms, format="vasp", direct=True)
    print(f"  [√] 结构剥离完成！全新动力学初态已导至: ./{target_folder}/POSCAR")
    
    # 7. 🕹️ 高阶动力学矩阵调控总线
    print("\n" + "-"*90)
    print(" 🕹️  AIMD 运行环境矩阵配置中心")
    print("-" * 90)
    
    # 7.1 温度区间控制
    temp_raw = input("  [?] 输入模拟温度区间 [起始, 结束] (例如 [300, 600] 或 300 600, 默认 [300, 300]): ").strip()
    tebeg_val, teend_val = 300.0, 300.0
    if temp_raw:
        temp_nums = [float(x) for x in re.findall(r'[\d\.]+', temp_raw)]
        if len(temp_nums) >= 2:
            tebeg_val, teend_val = temp_nums[0], temp_nums[1]
        elif len(temp_nums) == 1:
            tebeg_val, teend_val = temp_nums[0], temp_nums[0]

    # 7.2 时间步长与总离子步数控制
    potim_raw = input("  [?] 输入时间步长 POTIM (单位 fs, 默认 1): ").strip()
    potim_val = float(potim_raw) if potim_raw else 1.0

    nsw_raw = input("  [?] 输入模拟总离子步数 NSW (默认 100): ").strip()
    nsw_val = int(nsw_raw) if nsw_raw else 100

    # 👑 7.3 离子步轨迹写入间隔控制 (NBLOCK)
    print("\n  =================== 📊 离子步几何轨迹写入频率 (NBLOCK) ===================")
    print("   建议：1万步以上的长跑，可以输入 10 或 50。这会让 XDATCAR 体积暴瘦，减轻 I/O 阻塞。")
    nblock_raw = input("  [?] 请输入每隔多少个离子步写入一次轨迹 (回车默认 1, 10步写一次请输入 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 1

    # 7.4 控温算法选择 (MDALGO)
    print("\n  ===================== 🧬 可选控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 借由与虚拟热库粒子随机碰撞洗牌速度。前期升温/拉平极其强悍稳定。")
    print("   [2] Nosé-Hoover     : 引入热库自由度扩展拉格朗日量。最符合真实物理波动，跑常规 NVT 首选。")
    print("   [3] Langevin 控温器 : 基于随机力与粘滞阻尼耗散。适合非平衡态、高扩散、高阻尼复杂相变体系。")
    mdalgo_raw = input("  [?] 请选择动力学控温算法序号 (1/2/3, 回车默认 1): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 1

    # 7.5 写入频率与冗余度控制 (NWRITE)
    print("\n  =================== 💾 OUTCAR 文本写入频率控制 (NWRITE) ===================")
    print("   [0] 极简输出 : 仅在 OUTCAR 记录首尾结构，电子自洽完全不打印。防范大系统磁盘 I/O 阻塞死锁！")
    print("   [1] 简明输出 : 每一步的原子位置、速度、总力均刷入 OUTCAR。最适合用于中后期动力学轨迹提取。")
    print("   [2] 详细输出 : 每一离子步的每一个电子自洽步细节全部灌入 OUTCAR。文件瞬间暴涨，不推荐长跑。")
    nwrite_raw = input("  [?] 请选择写入频率序号 (0/1/2, 回车默认 0): ").strip()
    nwrite_val = int(nwrite_raw) if nwrite_raw in ['0', '1', '2'] else 0
    print("-" * 90)

    # 8. 齐次性大平移：全量复制核心计算资产
    for f in ["INCAR", "KPOINTS", "POTCAR", "vasp_slurm.sh"]:
        if (base_dir / f).exists():
            shutil.copy2(base_dir / f, tp / f)
            print(f"  [+] 成功平移基础资产快照: ./{target_folder}/{f}")
            
    # 9. 👑 核心重组：将高级调控参数（含新增的 NBLOCK）精准洗牌进新 INCAR
    incar_path = tp / "INCAR"
    if incar_path.exists():
        overrides = {
            'IBRION': 0,          # 激活分子动力学总线
            'NSW': nsw_val,       # 动态注入总步数
            'POTIM': potim_val,   # 动态注入步长
            'TEBEG': tebeg_val,   # 动态注入起始温度
            'TEEND': teend_val,   # 动态注入终止温度
            'MDALGO': mdalgo_val, # 动态注入控温算法
            'NWRITE': nwrite_val, # 动态注入 OUTCAR 写入冗余度控制
            'NBLOCK': nblock_val, # 👑 动态注入原子几何轨迹写入步长间隔！
            'SMASS': 0,           # 自动匹配质量系数
            'ISYM': 0             # 关闭对称性破缺
        }
        
        # 针对特异性的 Langevin (MDALGO=3) 算法，自动补齐对应的摩擦增益系数参数项以防报错
        if mdalgo_val == 3:
            overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(unique_elements))
            
        # 必须强制注释/剔出的历史结构优化多余参数（强行死锁固定单胞体积）
        to_disable = ['ISIF', 'EDIFFG']
        
        # 覆写引擎开始作业，无损继承母版未冲突的高算力资产（LREAL=Auto, ALGO=Fast）
        smart_modify_incar(incar_path, overrides, to_disable=to_disable)
        print(f"  [√] 动力学高级运行参数交叉熔炼成功！")
        print(f"      👉 已配置参数: [NBLOCK={nblock_val}], [MDALGO={mdalgo_val}], [NWRITE={nwrite_val}], [TEBEG={tebeg_val}], [TEEND={teend_val}]")
            
    print("\n" + "="*90)
    print(f"[√] 🎉 AIMD 变温高级动力学造样空间构筑成功！全量资产已分发至: ./{target_folder}/")
    print("="*90 + "\n")