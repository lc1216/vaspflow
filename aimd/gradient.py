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


def run_aimd_gradient_workflow(args=None):
    """VASPFLOW AIMD: 指定元素随机接续梯度脱出与批量动力学部署 (严格继承母版 INCAR 静态参数)"""
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW AIMD: 可复现随机接续梯度脱出高通量构建中心")
    print("=" * 90)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构解析强依赖 ase 模块！请执行: pip install ase")
        return

    root_dir = Path(".").resolve()
    base_folder_name = args[0] if (args and len(args) > 0) else "aimd_gradient"
    gradient_root = root_dir / base_folder_name

    src_structure = root_dir / "CONTCAR" if (root_dir / "CONTCAR").exists() and (root_dir / "CONTCAR").stat().st_size > 0 else root_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前执行目录下未找到有效的 CONTCAR 或 POSCAR！")
        return

    print(f"[*] 成功提取构型母版: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))

    print(f"当前体系可用元素列表: {', '.join(unique_elements)}")
    while True:
        target_el = input("\n[?] 1. 请输入需要进行梯度脱出的目标元素符号 (如 Na): ").strip()
        if target_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{target_el}' 并不存在于当前晶胞中，请重新输入。")

    target_global_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == target_el]
    total_count = len(target_global_indices)
    print(f"  [+] 锁定元素 【{target_el}】，超胞内共有 {total_count} 个该原子。")

    while True:
        try:
            grad_step = int(input(f"[?] 2. 请输入脱出梯度步长 (1 到 {total_count}, 默认 1): ").strip() or 1)
            if 1 <= grad_step <= total_count:
                break
            print(f"[-] 错误: 步长必须在 1 到 {total_count} 之间。")
        except ValueError:
            print("[-] 请输入有效整数。")

    seed_input = input("[?] 3. 请输入用于锁定随机顺序的随机种子 Seed (纯整数, 默认 1): ").strip() or "1"
    random_seed = int(seed_input) if seed_input.isdigit() else 1

    rng = random.Random(random_seed)
    shuffled_target_indices = list(target_global_indices)
    rng.shuffle(shuffled_target_indices)

    deletion_counts = list(range(grad_step, total_count, grad_step))
    if not deletion_counts or deletion_counts[-1] != total_count - 1:
        if total_count > 1 and (not deletion_counts or deletion_counts[-1] < total_count - 1):
            deletion_counts.append(total_count - 1)

    print(f"\n[+] 随机序列锁定完毕 (Seed={random_seed})！")
    print(f"    预规划递进脱出梯度阶段: {deletion_counts} (单位: 个原子)")

    print("\n" + "-" * 70)
    print(" 🕹️  AIMD 专属运行与控温参数设定 (其余电子结构与泛函标签完全从母版 INCAR 继承)")
    print("-" * 70)

    temp_raw = input("  [?] 设定统一模拟温度区间 [起始, 结束] (例如 300 300 或 300 600, 默认 [300, 300]): ").strip()
    tebeg_val, teend_val = 300.0, 300.0
    if temp_raw:
        temp_nums = [float(x) for x in re.findall(r'[\d\.]+', temp_raw)]
        if len(temp_nums) >= 2:
            tebeg_val, teend_val = temp_nums[0], temp_nums[1]
        elif len(temp_nums) == 1:
            tebeg_val, teend_val = temp_nums[0], temp_nums[0]

    potim_val = float(input("  [?] 设定统一离子时间步长 POTIM (单位 fs, 默认 1.0): ").strip() or 1.0)
    time_ps = float(input("  [?] 设定统一动力学总时间 (单位 ps, 默认 10.0): ").strip() or 10.0)
    nsw_val = int(round(time_ps * 1000.0 / potim_val))
    print(f"      -> 自动折算总步数: NSW = {nsw_val} 步")

    print("\n  ===================== 🧬 控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 随机碰撞洗牌速度，抗发散能力强。")
    print("   [2] Nosé-Hoover     : 扩展拉格朗日量，物理涨落真实，标准 NVT 首选。")
    print("   [3] Langevin 控温器 : 粘滞阻尼与随机力，适合液相与非平衡输运。")
    mdalgo_raw = input("  [?] 请选择统一动力学控温算法 (1/2/3, 默认 2): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 2

    nblock_raw = input("  [?] 轨迹写入频率 NBLOCK (回车默认 1, 长跑建议 10): ").strip()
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

    gradient_root.mkdir(parents=True, exist_ok=True)
    generated_folders = []

    print("\n" + "-" * 70)
    print(f"[*] 正在生成梯度脱出构型并分发 AIMD 运行空间 ➡️ [ {gradient_root.resolve()}/ ]")
    print("-" * 70)

    for num_del in deletion_counts:
        folder_name = f"del_{num_del:02d}_{target_el}"
        sub_dir = gradient_root / folder_name
        sub_dir.mkdir(parents=True, exist_ok=True)
        generated_folders.append(sub_dir)

        indices_to_remove = set(shuffled_target_indices[:num_del])
        surviving_atoms = [atoms[i] for i in range(len(atoms)) if i not in indices_to_remove]

        new_atoms = atoms.copy()
        del new_atoms[[i for i in range(len(atoms))]]
        for a in surviving_atoms:
            new_atoms.append(a)

        ase_write(str(sub_dir / "POSCAR"), new_atoms, format="vasp", direct=True)

        if (root_dir / "vasp_slurm.sh").exists():
            shutil.copy2(root_dir / "vasp_slurm.sh", sub_dir / "vasp_slurm.sh")

        ok, msg = run_vaspkit(sub_dir, "103\n")
        if not ok:
            print(f"  [!] {folder_name}: vaspkit 生成 POTCAR 失败: {msg}")
        ok, msg = run_vaspkit(sub_dir, "102\n1\n1 1 1\n")
        if not ok:
            print(f"  [!] {folder_name}: vaspkit 生成 KPOINTS 失败: {msg}")

        if (root_dir / "INCAR").exists():
            shutil.copy2(root_dir / "INCAR", sub_dir / "INCAR")
        else:
            (sub_dir / "INCAR").touch()

        aimd_overrides = {
            'IBRION': 0,
            'NSW': nsw_val,
            'POTIM': potim_val,
            'TEBEG': tebeg_val,
            'TEEND': teend_val,
            'MDALGO': mdalgo_val,
            'NBLOCK': nblock_val,
            'NWRITE': 0,
            'ISIF': 2,
            'ISYM': 0,
            'LCHARG': ".FALSE.",
            'LWAVE': ".FALSE.",
            'KBLOCK': 1
        }

        rem_elements = sorted(list(set(new_atoms.get_chemical_symbols())))

        if mdalgo_val == 1:
            aimd_overrides['ANDERSEN_PROB'] = 0.5
        elif mdalgo_val == 2:
            aimd_overrides['SMASS'] = 0
        elif mdalgo_val == 3:
            # 修复缺陷 2: 注入 Langevin 控温器阻尼
            aimd_overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(rem_elements))

        to_disable = ['EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT']

        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(sub_dir / "POSCAR")
        # 修复缺陷 7: 仅当 mag_str 非空时才设置 MAGMOM
        if parent_has_spin and not p_only_metals:
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="AIMD-Grad", u_dict=shared_u_dict)
            if mag_str:
                aimd_overrides['MAGMOM'] = mag_str
            if p_has_tm:
                aimd_overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})

        smart_modify_incar(sub_dir / "INCAR", aimd_overrides, to_disable=to_disable)
        print(f"  [√] 阶段脱出 {num_del:2d} 个原子 -> 部署完成: ./{base_folder_name}/{folder_name}/ (剩余 {len(new_atoms)} 原子)")

    print("\n" + "=" * 90)
    print(f"[√] 🎉 随机接续梯度 AIMD 矩阵部署成功！共创建 {len(generated_folders)} 个阶梯空间。")
    print("=" * 90)

    # 统一使用 TaskSubmitter 批量提交
    if TaskSubmitter.confirm_submit(
            "[?] 是否立即向集群批量提交上述所有梯度计算作业？ (y/n, 默认 n): ", default="n"):
        job_queue = [(s_dir.name, s_dir, "AIMD-Grad") for s_dir in generated_folders]
        TaskSubmitter.submit_batch(job_queue, "vasp_slurm.sh")
    return 0
