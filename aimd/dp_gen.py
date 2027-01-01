# -*- coding: utf-8 -*-
import os
import sys
import re
import random
import shutil
import subprocess
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import smart_modify_incar, parse_poscar, setup_magmom_and_u, TM_DATA
from external import run_vaspkit
from ui import TaskSubmitter


def run_dp_gen_workflow(args=None):
    """🚀 VASPFLOW AIMD: 神经网络力场专用 NVT 多元空间高通量造样矩阵"""
    print("\n" + "=" * 95)
    print(" 🧭 VASPFLOW AIMD: 神经网络力场 (NN/DP) 多元高通量矩阵采样中心")
    print("=" * 95)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构解析强依赖 ase 模块！请执行: pip install ase")
        return

    root_dir = Path(".").resolve()
    base_folder_name = args[0] if (args and len(args) > 0) else "aimd_dp_train"
    dp_root = root_dir / base_folder_name

    src_structure = root_dir / "CONTCAR" if (root_dir / "CONTCAR").exists() and (root_dir / "CONTCAR").stat().st_size > 0 else root_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前执行目录下未找到有效的 CONTCAR 或 POSCAR！")
        return

    print(f"[*] 成功提取构型母版: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))

    print(f"当前超胞可用元素列表: {', '.join(unique_elements)}")
    while True:
        target_el = input("\n[?] 1. 请输入准备进行脱出调控的目标元素符号 (如 Na): ").strip()
        if target_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{target_el}' 并不存在于当前晶胞中，请重新输入。")

    target_global_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == target_el]
    total_count = len(target_global_indices)
    print(f"  [+] 成功锁定元素 【{target_el}】，超胞内共包含 {total_count} 个该原子。")

    # 1. 浓度梯度交互
    while True:
        conc_input = input("\n[?] 2. 请输入扣除离子的浓度列表 (以空格或逗号分隔，如 0.2 0.4 0.7 0.8): ").strip()
        conc_tokens = [float(x) for x in re.findall(r'[\d\.]+', conc_input)]
        conc_list = [c for c in conc_tokens if 0.0 < c < 1.0]
        if conc_list:
            break
        print("[-] 错误: 请至少输入一个 0 到 1 之间的浓度数值 (例如 0.2 0.5)。")

    # 2. 各浓度对应的无序样本数交互
    while True:
        sample_input = input(f"[?] 3. 请输入对应 {len(conc_list)} 个浓度的无序样本数量列表 (如 3 4 5 3): ").strip()
        sample_tokens = [int(x) for x in re.findall(r'\d+', sample_input)]
        if len(sample_tokens) == len(conc_list):
            sample_list = sample_tokens
            break
        elif len(sample_tokens) == 1:
            sample_list = [sample_tokens[0]] * len(conc_list)
            print(f"  [+] 自动对齐：每个浓度生成 {sample_tokens[0]} 个无序构型。")
            break
        print(f"[-] 错误: 输入的样本数量个数 ({len(sample_tokens)}) 与浓度梯度数 ({len(conc_list)}) 不一致，请重新输入。")

    # 3. 模拟温度采样梯度交互
    while True:
        temp_input = input("\n[?] 4. 请输入温度采样梯度列表 (单位 K, 如 300 600 800): ").strip()
        temp_list = [float(x) for x in re.findall(r'[\d\.]+', temp_input)]
        if temp_list:
            break
        print("[-] 错误: 请至少输入一个有效温度 (例如 300 或 300 600)。")

    # 4. AIMD 专属动力学参数配置
    print("\n" + "-" * 70)
    print(" 🕹️  AIMD 统一动力学控制台 (其余电子自洽与泛函参数完全从母版 INCAR 继承)")
    print("-" * 70)

    potim_val = float(input("  [?] 设定统一离子时间步长 POTIM (单位 fs, 回车默认 1.0): ").strip() or 1.0)
    time_ps = float(input("  [?] 设定统一动力学总时间 (单位 ps, 回车默认 5.0): ").strip() or 5.0)
    nsw_val = int(round(time_ps * 1000.0 / potim_val))
    print(f"      -> 自动折算单任务步数: NSW = {nsw_val} 步")

    print("\n  ===================== 🧬 控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 随机碰撞洗牌速度，抗发散能力强。")
    print("   [2] Nosé-Hoover     : 扩展拉格朗日量，物理涨落真实，标准 NVT 首选。")
    print("   [3] Langevin 控温器 : 粘滞阻尼与随机力，适合液相与高扩散非平衡态。")
    mdalgo_raw = input("  [?] 请选择统一动力学控温算法 (1/2/3, 回车默认 2): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 2

    nblock_raw = input("  [?] 轨迹写入频率 NBLOCK (回车默认 1, 长跑推荐 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 1

    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    if (root_dir / "INCAR").exists():
        try:
            with open(root_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ISPIN' and v.split() and v.split()[0].split('(')[0] == '2':
                            parent_has_spin = True
        except Exception:
            pass

    total_structures = sum(sample_list)
    total_jobs = total_structures * len(temp_list)
    print("\n" + "=" * 70)
    print(" 📊 神经网络力场采样矩阵规划清单:")
    print(f"  • 浓度梯度 : {conc_list}")
    print(f"  • 对应构型 : {sample_list} (共构筑 {total_structures} 种独立无序缺陷构型)")
    print(f"  • 采样温度 : {temp_list} K")
    print(f"  • 总任务量 : {total_structures} 构型 × {len(temp_list)} 温度 = {total_jobs} 个 AIMD 独立计算空间")
    print(f"  • 部署路径 : ./{base_folder_name}/")
    print("=" * 70)

    dp_root.mkdir(parents=True, exist_ok=True)
    generated_folders = []

    global_seed_counter = 42
    print("\n[*] 正在批量构筑无序构型空间与分发动力学并行目录...")

    for conc, num_samples in zip(conc_list, sample_list):
        num_del = int(round(total_count * conc))
        if num_del == 0:
            num_del = 1
        elif num_del >= total_count:
            num_del = total_count - 1

        print(f"\n  [>>>] 处理浓度 {conc:.2f}: 需剥离 {num_del}/{total_count} 个 {target_el} 原子 (共 {num_samples} 组无序)")

        n_sites = len(target_global_indices)
        # 互不相同的缺陷组合总数 C(n, num_del)：请求的样本数一旦超过它，
        # 旧实现的 `continue` 就永远抽不到新组合 -> 静默死循环（无输出、无 sleep）。
        combo_space = 1
        for i in range(num_del):
            combo_space = combo_space * (n_sites - i) // (i + 1)
        require_unique = combo_space >= num_samples
        if not require_unique:
            print(f"    [!] 提示: {target_el} 共 {n_sites} 个位点、每次剥离 {num_del} 个，只有 {combo_space} 种"
                  f"互不相同的组合，少于请求的 {num_samples} 组；本浓度将允许重复构型。")

        generated_unique_patterns = set()
        sample_idx = 1

        while sample_idx <= num_samples:
            picked_indices = None
            for _ in range(2000):        # 有上限的重抽，保证必然终止
                rng = random.Random(global_seed_counter)
                global_seed_counter += 1
                cand = tuple(sorted(rng.sample(target_global_indices, num_del)))
                if not require_unique or cand not in generated_unique_patterns:
                    picked_indices = cand
                    break
            if picked_indices is None:
                # 组合空间已被占满（或长期抽不到）：退化为允许重复，而不是死循环
                rng = random.Random(global_seed_counter)
                global_seed_counter += 1
                picked_indices = tuple(sorted(rng.sample(target_global_indices, num_del)))
                require_unique = False
                print(f"    [!] 提示: 已用尽 {combo_space} 种不同组合，后续构型允许重复。")
            generated_unique_patterns.add(picked_indices)

            surviving_atoms = [atoms[i] for i in range(len(atoms)) if i not in set(picked_indices)]
            struct_atoms = atoms.copy()
            del struct_atoms[[i for i in range(len(atoms))]]
            for a in surviving_atoms:
                struct_atoms.append(a)

            for temp_k in temp_list:
                dir_name = f"c{conc:.2f}_s{sample_idx:02d}_{int(temp_k)}K"
                sub_dir = dp_root / dir_name
                sub_dir.mkdir(parents=True, exist_ok=True)
                generated_folders.append(sub_dir)

                ase_write(str(sub_dir / "POSCAR"), struct_atoms, format="vasp", direct=True)

                if (root_dir / "vasp_slurm.sh").exists():
                    shutil.copy2(root_dir / "vasp_slurm.sh", sub_dir / "vasp_slurm.sh")

                ok, msg = run_vaspkit(sub_dir, "103\n")
                if not ok:
                    print(f"  [!] {dir_name}: vaspkit 生成 POTCAR 失败: {msg}")
                ok, msg = run_vaspkit(sub_dir, "102\n1\n1 1 1\n")
                if not ok:
                    print(f"  [!] {dir_name}: vaspkit 生成 KPOINTS 失败: {msg}")

                if (root_dir / "INCAR").exists():
                    shutil.copy2(root_dir / "INCAR", sub_dir / "INCAR")
                else:
                    (sub_dir / "INCAR").touch()

                aimd_overrides = {
                    'IBRION': 0,
                    'NSW': nsw_val,
                    'POTIM': potim_val,
                    'TEBEG': float(temp_k),
                    'TEEND': float(temp_k),
                    'MDALGO': mdalgo_val,
                    'NBLOCK': nblock_val,
                    'NWRITE': 0,
                    'ISIF': 2,
                    'ISYM': 0,
                    'LCHARG': ".FALSE.",
                    'LWAVE': ".FALSE.",
                    'KBLOCK': 1
                }

                if mdalgo_val == 1:
                    aimd_overrides['ANDERSEN_PROB'] = 0.5
                elif mdalgo_val == 2:
                    aimd_overrides['SMASS'] = 0
                elif mdalgo_val == 3:
                    # 修复缺陷 2: 注入 Langevin 控温器阻尼
                    rem_elements = sorted(list(set(struct_atoms.get_chemical_symbols())))
                    aimd_overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(rem_elements))

                to_disable = ['EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT']

                p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(sub_dir / "POSCAR")
                # 修复缺陷 7: 仅当 mag_str 非空时才设置 MAGMOM
                if parent_has_spin and not p_only_metals:
                    mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="AIMD-DP", u_dict=shared_u_dict)
                    if mag_str:
                        aimd_overrides['MAGMOM'] = mag_str
                    if p_has_tm:
                        aimd_overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})

                smart_modify_incar(sub_dir / "INCAR", aimd_overrides, to_disable=to_disable)

            print(f"      [√] 无序构型 #{sample_idx:02d} (扣除 {num_del} 个 {target_el}) -> 已分发至 {len(temp_list)} 个温度执行空间")
            sample_idx += 1

    print("\n" + "=" * 95)
    print(f"[√] 🎉 神经网络力场全套并行执行矩阵构建完毕！共生成 {len(generated_folders)} 个独立采样目录。")
    print("=" * 95)

    # 统一使用 TaskSubmitter 批量提交
    if TaskSubmitter.confirm_submit(
            "\n[?] 是否立即向集群批量提交上述所有生成的采样作业？ (y/n, 回车默认 n): ", default="n"):
        job_queue = [(s_dir.name, s_dir, "AIMD-DP") for s_dir in generated_folders]
        TaskSubmitter.submit_batch(job_queue, "vasp_slurm.sh")
    return 0
