# -*- coding: utf-8 -*-
import os
import re
import random
import subprocess
from pathlib import Path
import numpy as np

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    import spglib
    ASE_SPGLIB_AVAILABLE = True
except ImportError:
    ASE_SPGLIB_AVAILABLE = False

from core import get_kspacing_from_kpoints
from .common import deploy_single_cell_calc


def _parse_complete_incar(incar_path: Path):
    """全量深度扫描 INCAR 中的所有有效键值对（彻底剔除 #、! 及括号行内注释）"""
    params = {}
    if not incar_path.exists():
        return params
    try:
        with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                clean = line.replace('\xa0', ' ').strip()
                clean = clean.split('#')[0].split('!')[0].strip()
                if not clean or '=' not in clean:
                    continue
                k, v = map(str.strip, clean.split('=', 1))
                v_val = v.split('(')[0].strip()
                if v_val:
                    params[k.upper()] = v_val
    except Exception:
        pass
    return params


def _extract_toten(outcar_path: Path):
    """从 OUTCAR 中读取最后一个收敛的 TOTEN 能量"""
    if not outcar_path.exists() or outcar_path.stat().st_size == 0:
        return None
    toten = None
    try:
        with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "free  energy   TOTEN" in line:
                    m = re.search(r"TOTEN\s*=\s*([-\d\.]+)", line)
                    if m:
                        toten = float(m.group(1))
    except Exception:
        pass
    return toten


def _get_ineq_sites_for_element(atoms, target_el, symprec_val=0.01):
    """通过 spglib 提取指定元素的所有不等价晶格位点及其包含的全部等价原子全局索引"""
    cell_data = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    dataset = spglib.get_symmetry_dataset(cell_data, symprec=symprec_val)
    if not dataset:
        return None, None

    eq_atoms = dataset.equivalent_atoms
    ineq_sites = {}
    
    for idx, atom in enumerate(atoms):
        if atom.symbol == target_el:
            eq_id = eq_atoms[idx]
            if eq_id not in ineq_sites:
                ineq_sites[eq_id] = {
                    'rep_idx': idx,
                    'wyckoff': dataset.wyckoffs[idx],
                    'site_sym': dataset.site_symmetry_symbols[idx],
                    'all_indices': []
                }
            ineq_sites[eq_id]['all_indices'].append(idx)
            
    return ineq_sites, dataset


def _save_deletion_order_file(file_path: Path, chosen_el: str, ordered_indices: list, atoms, extra_tags=None):
    """保存扣取原子次序文件"""
    with open(file_path, 'w', encoding='utf-8') as f:
        f.write(f"# VASPFLOW Atomic Deletion Order Sequence for [{chosen_el}]\n")
        f.write(f"# Total atoms in sequence: {len(ordered_indices)}\n")
        f.write(f"# {'Order':<8s} {'Atom_ID':<10s} {'Element':<8s} {'Frac_Coord_X':<14s} {'Frac_Coord_Y':<14s} {'Frac_Coord_Z':<14s} {'Site_Tag'}\n")
        for order_idx, a_idx in enumerate(ordered_indices, 1):
            coord = atoms.get_scaled_positions()[a_idx]
            tag = extra_tags.get(a_idx, "-") if extra_tags else "-"
            f.write(f"  {order_idx:<8d} {a_idx+1:<10d} {chosen_el:<8s} {coord[0]:<14.6f} {coord[1]:<14.6f} {coord[2]:<14.6f} {tag}\n")
    print(f"\n[√] 📝 原子剥离次序清单已持久化保存至: {file_path.resolve()}")


def _load_deletion_order_file(file_path: Path, chosen_el: str):
    """从次序文件中读取全局原子索引"""
    ordered_indices = []
    if not file_path.exists():
        return None
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                clean = line.strip()
                if not clean or clean.startswith("#"):
                    continue
                parts = clean.split()
                if len(parts) >= 2 and parts[1].isdigit():
                    # Atom_ID 为 1-based，转回 0-based
                    ordered_indices.append(int(parts[1]) - 1)
        return ordered_indices
    except Exception as e:
        print(f"[-] 读取次序文件异常: {e}")
        return None


def _run_site_energy_guided_workflow(base_dir, atoms, chosen_el, user_inputs, parent_ldauu_vals, spin_choice):
    """按不等价点位能量分级引导的梯度分层剥离全流程"""
    sym_dir = base_dir / f"sym_{chosen_el}"
    defect_dir = base_dir / f"defect_{chosen_el}"

    print("\n" + "=" * 95)
    print(f" 🧪 【不等价点位能量分级引导脱嵌流水线】 ➡️ 目标元素: 【{chosen_el}】")
    print("=" * 95)
    print(f"  • 第一阶段收纳域: ./{sym_dir.name}/ (单空位弛豫与位点能量探查)")
    print(f"  • 第二阶段收纳域: ./{defect_dir.name}/ (基于位点能量分层的有序梯度累计剥离)")
    print("-" * 95)

    symprec_in = input("[?] 请输入空间群分析容忍度 symprec (回车默认 0.01): ").strip()
    symprec_val = float(symprec_in) if symprec_in else 0.01

    ineq_sites, dataset = _get_ineq_sites_for_element(atoms, chosen_el, symprec_val)
    if not ineq_sites:
        print("[-] 错误: spglib 对称性群反演失败，流程终止。")
        return

    total_sites_count = len(ineq_sites)
    total_target_atoms = sum(len(info['all_indices']) for info in ineq_sites.values())
    print(f"[√] 识别到元素 【{chosen_el}】 在超胞中共有 {total_target_atoms} 个原子，分布在 {total_sites_count} 组不等价点位上:")

    ordered_site_keys = sorted(list(ineq_sites.keys()), key=lambda k: ineq_sites[k]['rep_idx'])
    for site_idx, eq_id in enumerate(ordered_site_keys, 1):
        info = ineq_sites[eq_id]
        print(f"     📍 位点 [Site {site_idx}]: 代表原子全局 ID #{info['rep_idx']+1:<3d} | 等价原子数={len(info['all_indices']):<2d} | Wyckoff={info['wyckoff']:<2s} | 点群={info['site_sym']}")

    # 检查是否已存在次序文件
    order_file = defect_dir / f"DELETION_ORDER_{chosen_el}.txt"
    use_existing_order = False
    hierarchical_del_queue = []

    if order_file.exists():
        print(f"\n💡 [持久化次序检测] 发现已存在的位点能量分层次序文件: ./{defect_dir.name}/{order_file.name}")
        reuse_in = input("  [?] 是否直接加载该历史次序文件执行剥离? (y/n, 默认 y): ").strip().lower() or 'y'
        if reuse_in == 'y':
            loaded = _load_deletion_order_file(order_file, chosen_el)
            if loaded and len(loaded) > 0:
                hierarchical_del_queue = loaded
                use_existing_order = True
                print(f"      [√] 成功加载 {len(hierarchical_del_queue)} 个预设原子顺序。")

    if not use_existing_order:
        # -------------------------------------------------------------
        # 步骤 1: 检查或创建 sym_ 单空位计算
        # -------------------------------------------------------------
        sym_dir.mkdir(parents=True, exist_ok=True)
        all_sites_calculated = True
        site_energies = {}

        for site_idx, eq_id in enumerate(ordered_site_keys, 1):
            info = ineq_sites[eq_id]
            sub_name = f"{chosen_el}{site_idx}_vac"
            sub_path = sym_dir / sub_name
            
            outcar_file = sub_path / "OUTCAR"
            toten = _extract_toten(outcar_file)
            if toten is not None:
                site_energies[eq_id] = {
                    'site_num': site_idx,
                    'sub_name': sub_name,
                    'toten': toten,
                    'info': info
                }
            else:
                all_sites_calculated = False

        if not all_sites_calculated or len(site_energies) < total_sites_count:
            print(f"\n[*] 检测到 ./{sym_dir.name}/ 中尚有不等价位点的单空位任务未完成计算。正在部署各点位单空位任务...")
            for site_idx, eq_id in enumerate(ordered_site_keys, 1):
                info = ineq_sites[eq_id]
                sub_name = f"{chosen_el}{site_idx}_vac"
                sub_path = sym_dir / sub_name
                sub_path.mkdir(parents=True, exist_ok=True)

                mutated = atoms.copy()
                del mutated[info['rep_idx']]

                ase_write(str(sub_path / "POSCAR"), mutated, format="vasp", direct=True)
                deploy_single_cell_calc(sub_path, base_dir, spin_choice, user_inputs, parent_ldauu_vals, inherit_parent_incar=True)
                print(f"  [√] 单空位环境部署完成: ./{sym_dir.name}/{sub_name}/ (移除全局第 #{info['rep_idx']+1} 号原子)")

            sub_choice = input(f"\n[?] 是否自动向 Slurm 提交这 {total_sites_count} 个单空位任务以计算位点能量? (y/n, 默认 y): ").strip().lower() or 'y'
            if sub_choice == 'y':
                for site_idx, eq_id in enumerate(ordered_site_keys, 1):
                    sub_name = f"{chosen_el}{site_idx}_vac"
                    sub_path = sym_dir / sub_name
                    if (sub_path / "vasp_slurm.sh").exists():
                        res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=sub_path, capture_output=True, text=True)
                        if res.returncode == 0:
                            m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', res.stdout.strip(), re.IGNORECASE)
                            jid = m.group(1) if m else res.stdout.strip()
                            print(f"      🚀 任务 {sub_name} 提交成功 -> Job ID: {jid}")
                print(f"\n[!] 提示: 各位点单空位作业已提交至集群。请等待其收敛完毕后，再次运行本命令即可自动读取能量并进入第二阶段（分层累计扣取）！")
                return
            else:
                print(f"\n[*] 任务已生成至 ./{sym_dir.name}/，请手动计算收敛后重新运行。")
                return

        # -------------------------------------------------------------
        # 步骤 2: 读取各位点能量并排序
        # -------------------------------------------------------------
        print(f"\n[√] 🎉 检测到 ./{sym_dir.name}/ 中所有不等价位点单空位已全部收敛！")
        print("-" * 95)
        print(f" {'位点名称':^14} | {'Wyckoff':^8} | {'等价原子数':^10} | {'空位形成总能 TOTEN (eV)':^26} | {'热力学脱出优先级':^16} |")
        print("-" * 95)

        sorted_sites = sorted(site_energies.values(), key=lambda x: x['toten'])
        for rank, s in enumerate(sorted_sites, 1):
            print(f" {s['sub_name']:^14s} | {s['info']['wyckoff']:^8s} | {len(s['info']['all_indices']):^10d} | {s['toten']:^26.6f} | 第 {rank:2d} 批次脱出 |")
        print("-" * 95)

        seed_in = input("  -> 请输入随机种子 Seed (留空代表点位内部按默认次序; 输入整数如 42 可复现点位内乱序): ").strip()
        use_seed = False
        if seed_in:
            try:
                seed_val = int(seed_in)
                random.seed(seed_val)
                use_seed = True
                print(f"      [√] 随机种子 【{seed_val}】 已激活（仅对各能级内部等价原子执行可复现乱序打散）。")
            except ValueError:
                pass

        extra_tags = {}
        for rank, s in enumerate(sorted_sites, 1):
            site_atom_indices = list(s['info']['all_indices'])
            if use_seed:
                random.shuffle(site_atom_indices)
            for a_idx in site_atom_indices:
                extra_tags[a_idx] = f"Rank{rank}_{s['sub_name']}(Wyckoff_{s['info']['wyckoff']})"
            hierarchical_del_queue.extend(site_atom_indices)

        defect_dir.mkdir(parents=True, exist_ok=True)
        _save_deletion_order_file(order_file, chosen_el, hierarchical_del_queue, atoms, extra_tags)

    # -------------------------------------------------------------
    # 步骤 3: 在 defect_ 中按分层顺序扣取并部署
    # -------------------------------------------------------------
    defect_dir.mkdir(parents=True, exist_ok=True)
    print(f"\n>>> 正在配置第二阶段分层脱嵌: ./{defect_dir.name}/")

    step_in = input("  -> 请输入每次扣取原子的梯度步长 (如 1 为每次扣 1 个, 2 为每次扣 2 个, 默认 1): ").strip()
    step = int(step_in) if (step_in.isdigit() and int(step_in) > 0) else 1

    max_in = input(f"  -> 请输入累计扣取原子的上限数 (1 ~ {total_target_atoms}, 回车默认全量 {total_target_atoms}): ").strip()
    max_del = int(max_in) if (max_in.isdigit() and 1 <= int(max_in) <= total_target_atoms) else total_target_atoms

    del_counts = list(range(step, max_del + 1, step))
    if not del_counts or (del_counts[-1] != max_del and max_del not in del_counts):
        append_max = input(f"  [?] 步长累加未正好到达上限 {max_del}，是否将上限 {max_del} 作为最终梯度节点? (y/n, 默认 y): ").strip().lower() or 'y'
        if append_max == 'y':
            del_counts.append(max_del)

    submit_in = input("  -> 是否在组装完成后，自动向 Slurm 派发计算作业? (y/n, 默认 y): ").strip().lower() or 'y'
    auto_submit = (submit_in == 'y')

    print(f"\n[*] 规划生成的梯度序列: {del_counts} (共计 {len(del_counts)} 个结构梯度)")
    generated_dirs = []

    for k in del_counts:
        rem_atoms = total_target_atoms - k
        folder_name_seq = f"{chosen_el}{rem_atoms}_del{k}"

        mutated_atoms = atoms.copy()
        indices_to_del = sorted(hierarchical_del_queue[:k], reverse=True)
        for idx in indices_to_del:
            del mutated_atoms[idx]

        sub_calc_dir = defect_dir / folder_name_seq
        sub_calc_dir.mkdir(parents=True, exist_ok=True)

        ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
        deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals, inherit_parent_incar=True)
        generated_dirs.append((folder_name_seq, sub_calc_dir, k))
        print(f"  [√] 子环境装配就绪: ./{defect_dir.name}/{folder_name_seq}/ (扣除 {k:2d} 个, 剩余 {rem_atoms:2d} 个)")

    if auto_submit:
        print("\n" + "-" * 95)
        print("  🚀 正在按扣取原子数由少到多的次序，向 Slurm 调度器流水线派发任务...")
        print("-" * 95)
        for f_name, c_dir, k_val in generated_dirs:
            slurm_script = c_dir / "vasp_slurm.sh"
            if slurm_script.exists():
                res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=c_dir, capture_output=True, text=True)
                if res.returncode == 0:
                    job_id_match = re.search(r'Submitted\s+batch\s+job\s+(\d+)', res.stdout.strip(), re.IGNORECASE)
                    jid = job_id_match.group(1) if job_id_match else res.stdout.strip()
                    print(f"      [+] 梯度 [扣除 {k_val:2d} 个] ({f_name:<16s}) -> 提交成功！Job ID: {jid}")
                else:
                    print(f"      [-] 梯度 [扣除 {k_val:2d} 个] ({f_name:<16s}) -> 提交失败: {res.stderr.strip()}")

    print("\n" + "=" * 95)
    print(f"[√] 🎉 能量分级引导的梯度缺陷工程全面铺设完成！结果存留至: ./{defect_dir.name}/")
    print("=" * 95 + "\n")


def run_defect_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW DEFECT: 空间群引导与能量排序分层缺陷控制台")
    print("=" * 95)

    if not ASE_SPGLIB_AVAILABLE:
        print("[-] 核心依赖缺失: 对称性缺陷拓扑分拆依赖 spglib 与 ase 模块！\n    请在当前 Python 环境中执行: pip install spglib ase")
        return

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构母版！")
        return

    incar_file = base_dir / "INCAR"
    parsed_incar = _parse_complete_incar(incar_file)

    parent_ldauu_vals = None
    if 'LDAUU' in parsed_incar:
        parent_ldauu_vals = parsed_incar['LDAUU'].split()

    print(f"[*] 正在从母版文件【{src_structure.name}】中解耦点阵拓扑结构...")
    atoms = ase_read(str(src_structure))

    print("-" * 95)
    user_inputs = {
        'algo': parsed_incar.get('ALGO', "Normal"),
        'nelm': parsed_incar.get('NELM', "200"),
        'nelmin': parsed_incar.get('NELMIN', "4"),
        'nsw': parsed_incar.get('NSW', "200"),
        'ibrion': parsed_incar.get('IBRION', "2"),
        'isif': parsed_incar.get('ISIF', "2"),
        'ediff': parsed_incar.get('EDIFF', "1E-05"),
        'ediffg': parsed_incar.get('EDIFFG', "-3E-02"),
        'isym': parsed_incar.get('ISYM', "0"),
        'lreal': parsed_incar.get('LREAL', "Auto"),
        'kspace': "0",
        'encut': parsed_incar.get('ENCUT', "520"),
        'ismear': parsed_incar.get('ISMEAR', "0"),
        'sigma': parsed_incar.get('SIGMA', "0.05"),
        'prec': parsed_incar.get('PREC', "Accurate"),
        'amix': parsed_incar.get('AMIX', "0.2"),
        'bmix': parsed_incar.get('BMIX', "0.0001"),
        'amix_mag': parsed_incar.get('AMIX_MAG', "0.8"),
        'bmix_mag': parsed_incar.get('BMIX_MAG', "0.0001"),
        'voskown': parsed_incar.get('VOSKOWN', "1"),
        'lasph': parsed_incar.get('LASPH', ".TRUE."),
        'addgrid': parsed_incar.get('ADDGRID', ".TRUE.")
    }

    ispin_raw = parsed_incar.get('ISPIN', '2')
    spin_choice = 'y' if ispin_raw == '2' else 'n'

    k_space_val = get_kspacing_from_kpoints("KPOINTS")
    if k_space_val:
        user_inputs['kspace'] = k_space_val

    inherit_choice = input("[?] 是否直接读取并继承母版 INCAR/KPOINTS 的全量收敛、混杂与自旋参数矩阵? (y/n, 默认 y): ").strip().lower() or 'y'

    if inherit_choice == 'y':
        print(f"\n  [√] 成功全量反演并继承当前路径参数大表:")
        print(f"      • 自旋极化激活 (ISPIN)   : {spin_choice} (ISPIN={ispin_raw})")
        print(f"      • 截断能与网格精细度     : ENCUT={user_inputs['encut']} eV | PREC={user_inputs['prec']} | KSpacing={user_inputs['kspace']}")
        print(f"      • 电子步优化器与步数     : ALGO={user_inputs['algo']} | NELM={user_inputs['nelm']} | NELMIN={user_inputs['nelmin']}")
        print(f"      • 电子态展宽设置         : ISMEAR={user_inputs['ismear']} | SIGMA={user_inputs['sigma']} eV")
        print(f"      • 电荷/自旋混合参数      : AMIX={user_inputs['amix']} | BMIX={user_inputs['bmix']} | AMIX_MAG={user_inputs['amix_mag']} | BMIX_MAG={user_inputs['bmix_mag']}")
        print(f"      • 非球形电荷与精细格点   : LASPH={user_inputs['lasph']} | ADDGRID={user_inputs['addgrid']} | VOSKOWN={user_inputs['voskown']}")
        print(f"      • 能量/受力收敛标准      : EDIFF={user_inputs['ediff']} eV | EDIFFG={user_inputs['ediffg']} eV/Å")
        print(f"      • 空间投影与对称性       : LREAL={user_inputs['lreal']} | ISYM={user_inputs['isym']}")
    else:
        print("-" * 95)
        spin_choice = input("[?] 是否为后续所有派生的缺陷/掺杂子环境激活自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'
        print("-" * 95)
        print(" 🕹️  高通量缺陷子环境基础控制矩阵配置")
        print("-" * 95)
        user_inputs['algo'] = input(f"  -> 输入电子步优化器 ALGO (默认 {user_inputs['algo']}): ").strip() or user_inputs['algo']
        user_inputs['nelm'] = input(f"  -> 输入最大电子步 SCF 迭代步数 NELM (默认 {user_inputs['nelm']}): ").strip() or user_inputs['nelm']
        user_inputs['ediff'] = input(f"  -> 输入电子步能量收敛阈值 EDIFF (默认 {user_inputs['ediff']}): ").strip() or user_inputs['ediff']
        user_inputs['ediffg'] = input(f"  -> 输入离子步力学收敛阈值 EDIFFG (默认 {user_inputs['ediffg']}): ").strip() or user_inputs['ediffg']
        user_inputs['isym'] = input(f"  -> 输入对称性控制开关 ISYM (默认 {user_inputs['isym']}): ").strip() or user_inputs['isym']
        user_inputs['lreal'] = input(f"  -> 输入真实空间投影算符 LREAL (默认 {user_inputs['lreal']}): ").strip() or user_inputs['lreal']
        user_inputs['kspace'] = input(f"  -> 输入 Gamma 方案下的 K-Spacing 步长 (默认 {user_inputs['kspace']}): ").strip() or user_inputs['kspace']

    # 离子步与晶胞弛豫自由度配置
    print("-" * 95)
    print(" 🛠️  离子步与晶胞弛豫自由度配置:")
    cur_nsw = user_inputs['nsw']
    custom_nsw = input(f"  [?] 最大离子步数 NSW (回车默认读取值: {cur_nsw}): ").strip()
    if custom_nsw:
        user_inputs['nsw'] = custom_nsw

    cur_isif = user_inputs['isif']
    custom_isif = input(f"  [?] 晶胞受力优化模式 ISIF (2=固定晶胞仅弛豫原子, 3=全放开变胞优化, 回车默认: {cur_isif}): ").strip()
    if custom_isif:
        user_inputs['isif'] = custom_isif

    cur_ibrion = user_inputs['ibrion']
    custom_ibrion = input(f"  [?] 离子弛豫算法 IBRION (1=准牛顿, 2=共轭梯度CG, 回车默认: {cur_ibrion}): ").strip()
    if custom_ibrion:
        user_inputs['ibrion'] = custom_ibrion

    print(f"  [√] 最终弛豫动力学锁定: NSW={user_inputs['nsw']} | ISIF={user_inputs['isif']} | IBRION={user_inputs['ibrion']}")

    # -------------------------------------------------------------
    # 模式选择分流
    # -------------------------------------------------------------
    print("\n" + "=" * 95)
    print(" 🎯 请选择缺陷工程构建模式:")
    print("  [1] 全局随机/原始次序链式梯度剥离 (默认目录: ./defect/)")
    print("  [2] 空间群等效位点单点缺陷/掺杂阵列 (默认目录: ./defect/)")
    print("  [3] 🚀 【不等价点位能量分级引导】有序梯度流水线 (生成 ./sym_/ 探查能量，并在 ./defect_/ 中分层扣取)")
    print("=" * 95)
    mode_sel = input(" 请输入模式序号 (1/2/3, 回车默认 1): ").strip() or "1"

    unique_elements = sorted(list(set(atoms.get_chemical_symbols())))

    # -------------------------------------------------------------
    # 模式 3: 不等价位点能量分级引导流水线
    # -------------------------------------------------------------
    if mode_sel == "3":
        print(f"\n当前超胞包含的可用元素列表: {', '.join(unique_elements)}")
        while True:
            chosen_el = input("  -> 请输入准备实施能量分级剥离的目标元素: ").strip()
            if chosen_el in unique_elements:
                break
            print(f"[-] 错误: 元素 '{chosen_el}' 不存在于当前结构中，请重新输入。")
        _run_site_energy_guided_workflow(base_dir, atoms, chosen_el, user_inputs, parent_ldauu_vals, spin_choice)
        return

    # -------------------------------------------------------------
    # 模式 1: 原有的随机/原始次序链式梯度剥离 (含次序保存与复用)
    # -------------------------------------------------------------
    master_folder_name = args[0] if args and len(args) > 0 else "defect"
    master_path = base_dir / master_folder_name
    master_path.mkdir(exist_ok=True)

    if mode_sel == "1":
        print(f"\n当前超胞拓扑内包含的可用元素列表: {', '.join(unique_elements)}")

        while True:
            chosen_el = input("  -> 请输入准备实施剥离的目标元素化学符号: ").strip()
            if chosen_el in unique_elements:
                break
            print(f"[-] 交互错误: 元素 '{chosen_el}' 不在当前结构中，请重新输入。")

        tgt_indices = [idx for idx, atom in enumerate(atoms) if atom.symbol == chosen_el]
        total_el_atoms = len(tgt_indices)
        print(f"[*] 锁定元素 '{chosen_el}' 的全部原子资产（共计 {total_el_atoms} 个）。")

        # 检查是否存在已保存的次序文件
        order_candidates = [
            master_path / f"DELETION_ORDER_{chosen_el}.txt",
            base_dir / f"DELETION_ORDER_{chosen_el}.txt"
        ]
        existing_order_file = next((f for f in order_candidates if f.exists()), None)
        ordered_indices = None

        if existing_order_file:
            print(f"\n💡 [持久化次序检测] 发现已存在的历史原子剥离次序文件: {existing_order_file.resolve()}")
            reuse_in = input("  [?] 是否直接读取该次序文件并严格按其先后顺序扣取原子? (y/n, 默认 y): ").strip().lower() or 'y'
            if reuse_in == 'y':
                loaded = _load_deletion_order_file(existing_order_file, chosen_el)
                if loaded and len(loaded) > 0:
                    ordered_indices = loaded
                    print(f"      [√] 成功加载 {len(ordered_indices)} 个原子的预设扣除顺序！")

        if ordered_indices is None:
            seed_in = input("\n  -> 请输入随机种子 Seed (留空代表按晶格原始次序; 输入整数如 42 可复现相同乱序): ").strip()
            ordered_indices = list(tgt_indices)
            if seed_in:
                try:
                    seed_val = int(seed_in)
                    random.seed(seed_val)
                    random.shuffle(ordered_indices)
                    print(f"      [√] 随机种子 【{seed_val}】 已激活，原子剥离次序已重置锁定。")
                except ValueError:
                    print("      [-] 警告: 随机种子非整数，维持晶格原始次序。")
            else:
                print("      [*] 未启用随机乱序，按晶格中原子全局索引先后依次剥离。")

            # 保存生成的剥离次序文件
            out_order_file = master_path / f"DELETION_ORDER_{chosen_el}.txt"
            _save_deletion_order_file(out_order_file, chosen_el, ordered_indices, atoms)

        step_in = input("\n  -> 请输入每次扣取原子的梯度步长 (如 1 为每次扣 1 个, 2 为每次扣 2 个, 默认 1): ").strip()
        step = int(step_in) if (step_in.isdigit() and int(step_in) > 0) else 1

        max_in = input(f"  -> 请输入扣取原子的上限数 (1 ~ {total_el_atoms}, 回车默认全量 {total_el_atoms}): ").strip()
        max_del = int(max_in) if (max_in.isdigit() and 1 <= int(max_in) <= total_el_atoms) else total_el_atoms

        submit_in = input("  -> 是否在组装完成后，按扣取先后顺序自动向 Slurm 派发计算作业? (y/n, 默认 y): ").strip().lower() or 'y'
        auto_submit = (submit_in == 'y')

        del_counts = list(range(step, max_del + 1, step))
        if not del_counts or (del_counts[-1] != max_del and max_del not in del_counts):
            append_max = input(f"  [?] 步长累加未正好到达上限 {max_del}，是否将上限 {max_del} 作为最终梯度节点? (y/n, 默认 y): ").strip().lower() or 'y'
            if append_max == 'y':
                del_counts.append(max_del)

        print(f"\n[*] 规划生成的扣取原子数序列: {del_counts} (共计 {len(del_counts)} 个结构梯度)")
        generated_dirs = []

        for k in del_counts:
            rem_atoms = total_el_atoms - k
            folder_name_seq = f"{chosen_el}{rem_atoms}_del{k}"

            mutated_atoms = atoms.copy()
            indices_to_del = sorted(ordered_indices[:k], reverse=True)
            for idx in indices_to_del:
                del mutated_atoms[idx]

            sub_calc_dir = master_path / folder_name_seq
            sub_calc_dir.mkdir(parents=True, exist_ok=True)

            ase_write(str(sub_calc_dir / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals, inherit_parent_incar=True)
            generated_dirs.append((folder_name_seq, sub_calc_dir, k))
            print(f"  [√] 子环境装配就绪: ./{master_folder_name}/{folder_name_seq}/ (扣除 {k:2d} 个, 剩余 {rem_atoms:2d} 个)")

        if auto_submit:
            print("\n" + "-" * 95)
            print("  🚀 正在按扣取原子数由少到多的次序，向 Slurm 调度器流水线派发任务...")
            print("-" * 95)
            for f_name, c_dir, k_val in generated_dirs:
                slurm_script = c_dir / "vasp_slurm.sh"
                if slurm_script.exists():
                    res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=c_dir, capture_output=True, text=True)
                    if res.returncode == 0:
                        job_id_match = re.search(r'Submitted\s+batch\s+job\s+(\d+)', res.stdout.strip(), re.IGNORECASE)
                        jid = job_id_match.group(1) if job_id_match else res.stdout.strip()
                        print(f"      [+] 梯度 [扣除 {k_val:2d} 个] ({f_name:<16s}) -> 提交成功！Job ID: {jid}")
                    else:
                        print(f"      [-] 梯度 [扣除 {k_val:2d} 个] ({f_name:<16s}) -> 提交失败: {res.stderr.strip()}")

        print("\n" + "=" * 95)
        print(f"[√] 🎉 链式梯度缺陷工程全面铺设完成！全量数据存留至: ./{master_folder_name}/")
        print("=" * 95 + "\n")
        return

    # -------------------------------------------------------------
    # 模式 2: 空间群等效位点单点缺陷/掺杂阵列
    # -------------------------------------------------------------
    symprec_input = input("[?] 请输入空间群几何寻址容忍度偏差 symprec (回车默认 0.01): ").strip()
    symprec_val = float(symprec_input) if symprec_input else 0.01
    print(f"[*] 正在以精度 【{symprec_val}】 激活 spglib 对称性群反演...")
    print("-" * 95)

    cell_data = (atoms.get_cell(), atoms.get_scaled_positions(), atoms.get_atomic_numbers())
    sym_dataset = spglib.get_symmetry_dataset(cell_data, symprec=symprec_val)

    if sym_dataset is None:
        print("[-] 对称性缺陷: Spglib 晶体群矩阵反演变换失败，流程中止。")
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
        if elem not in site_matrix:
            site_matrix[elem] = []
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
            print(f"      📍 位点 Site {site_num}: 代表原子全局编号 #{s_data['rep_idx'] + 1:<3d} | 该对称点位多重度: {s_data['mult']}")
    print("-" * 50)

    chosen_input = input("\n[?] 请选择准备施加缺陷的目标元素序号或名称 (支持多选，用空格分隔，如 1 2 或 Na): ").strip()
    chosen_elements = []

    for token in chosen_input.split():
        if token.isdigit() and int(token) in elem_idx_map:
            chosen_elements.append(elem_idx_map[int(token)])
        elif token in site_matrix:
            chosen_elements.append(token)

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

    submit_single_in = input("\n[?] 组装就绪后是否自动提交 Slurm 任务? (y/n, 默认 y): ").strip().lower() or 'y'
    auto_submit_single = (submit_single_in == 'y')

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
            deploy_single_cell_calc(sub_calc_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals, inherit_parent_incar=True)
            print(f"  [√] 缺陷/掺杂子环境装配就绪: ./{master_folder_name}/{defect_label}/")

            if auto_submit_single:
                slurm_script = sub_calc_dir / "vasp_slurm.sh"
                if slurm_script.exists():
                    res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=sub_calc_dir, capture_output=True, text=True)
                    if res.returncode == 0:
                        m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', res.stdout.strip(), re.IGNORECASE)
                        jid = m.group(1) if m else res.stdout.strip()
                        print(f"      🚀 已自动提交作业 -> Job ID: {jid}")

    print("\n" + "=" * 95)
    print(f"[√] 🎉 空间群点阵高通量缺陷矩阵分发大获成功！全量环境均妥善保留至 ./{master_folder_name}/ 目录下。")
    print("=" * 95 + "\n")