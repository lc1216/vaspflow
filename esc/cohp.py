# -*- coding: utf-8 -*-
import os
import sys
import shutil
import re
import subprocess
import numpy as np
from pathlib import Path

from core import parse_poscar, TM_DATA, smart_modify_incar
from .esc_core import get_inherited_algo

LOBSTER_PATH_FALLBACK = "/home/user/conda3/lobster-5.1.1/lobster-5.1.1"


def ensure_lobster_available():
    """确保 lobster 可执行，优先系统全局，其次 fallback 路径"""
    if shutil.which("lobster"):
        return "lobster"

    fallback_p = Path(LOBSTER_PATH_FALLBACK)
    if fallback_p.exists():
        if not os.access(fallback_p, os.X_OK):
            fallback_p.chmod(0o755)
        return str(fallback_p.resolve())

    return "lobster"


class LobsterinGenerator:
    """自动化生成符合 LOBSTER 规范的控制输入文件"""

    BASIS_PRESETS = {
        '0': 'bunge',
        '1': 'koga',
        '2': 'pbeVaspFit2015'
    }

    ORBITAL_PRESETS = {
        'H': '1s', 'Li': '2s', 'Be': '2s', 'B': '2s 2p', 'C': '2s 2p',
        'N': '2s 2p', 'O': '2s 2p', 'F': '2s 2p', 'Na': '3s', 'Mg': '3s',
        'Al': '3s 3p', 'Si': '3s 3p', 'P': '3s 3p', 'S': '3s 3p', 'Cl': '3s 3p',
        'K': '4s', 'Ca': '4s', 'Sc': '4s 3d', 'Ti': '4s 3d', 'V': '4s 3d',
        'Cr': '4s 3d', 'Mn': '4s 3d', 'Fe': '4s 3d', 'Co': '4s 3d', 'Ni': '4s 3d',
        'Cu': '4s 3d', 'Zn': '4s 3d', 'Ga': '4s 4p', 'Ge': '4s 4p', 'As': '4s 4p',
        'Se': '4s 4p', 'Br': '4s 4p', 'Rb': '5s', 'Sr': '5s', 'Y': '5s 4d',
        'Zr': '5s 4d', 'Nb': '5s 4d', 'Mo': '5s 4d', 'Ru': '5s 4d', 'Rh': '5s 4d',
        'Pd': '5s 4d', 'Ag': '5s 4d', 'Cd': '5s 4d', 'In': '5s 5p', 'Sn': '5s 5p',
        'Sb': '5s 5p', 'Te': '5s 5p', 'I': '5s 5p', 'Cs': '6s', 'Ba': '6s',
        'W': '6s 5d', 'Pt': '6s 5d', 'Au': '6s 5d'
    }

    def __init__(self, elements, threads=16):
        self.elements = elements
        self.threads = threads
        self.basis_type = 'pbeVaspFit2015'
        self.energy_range = (-12.0, 6.0)
        self.cohp_steps = 2001
        self.gaussian_smearing = 0.05
        self.skip_dos = False
        self.skip_coop = False
        self.skip_pop = False
        self.skip_cohp = False
        self.save_proj = True
        self.fatband = True
        self.skip_car = True
        self.write_real_space_hamiltonian = False
        self.bonds = []

    def set_controls_from_mask(self, mask_str="1111110"):
        mask = mask_str.strip()
        if len(mask) >= 7:
            self.skip_dos = (mask[0] == '0')
            self.skip_coop = (mask[1] == '0')
            self.skip_pop = (mask[2] == '0')
            self.skip_cohp = (mask[3] == '0')
            self.save_proj = (mask[4] == '1')
            self.fatband = (mask[5] == '1')
            self.skip_car = (mask[6] == '0')
        if len(mask) >= 8:
            self.write_real_space_hamiltonian = (mask[7] == '1')

    def add_bond(self, atom1_idx, atom2_idx):
        self.bonds.append((atom1_idx, atom2_idx))

    def write(self, filepath="lobsterin"):
        lines = []
        lines.append(f"threads              {self.threads}")
        lines.append(f"COHPstartEnergy      {self.energy_range[0]:.2f}")
        lines.append(f"COHPendEnergy        {self.energy_range[1]:.2f}")
        lines.append(f"COHPSteps            {self.cohp_steps}")
        lines.append(f"gaussianSmearingWidth {self.gaussian_smearing:.4f}")
        lines.append(f"basisSet             {self.basis_type}")
        lines.append("")

        if self.skip_dos: lines.append("skipDOS")
        if self.skip_coop: lines.append("skipCOOP")
        if self.skip_pop: lines.append("skipPopulationAnalysis")
        if self.skip_cohp: lines.append("skipCOHP")
        if self.save_proj: lines.append("saveProjectionToFile")
        if self.fatband: lines.append("createFatband")
        if self.skip_car: lines.append("skipCar")
        if self.write_real_space_hamiltonian: lines.append("writeRealSpaceHamiltonian")
        lines.append("")

        for el in self.elements:
            orb = self.ORBITAL_PRESETS.get(el, 'default')
            if orb != 'default':
                lines.append(f"basisfunctions {el} {orb}")
            else:
                lines.append(f"basisfunctions {el}")
        lines.append("")

        for a1, a2 in self.bonds:
            lines.append(f"cohpbetween atom {a1} and atom {a2}")

        with open(filepath, 'w', encoding='utf-8') as f:
            f.write("\n".join(lines) + "\n")


def parse_structure_geometry(poscar_path="POSCAR"):
    with open(poscar_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f if l.strip()]

    scale = float(lines[1])
    cell = np.array([[float(x) for x in lines[i].split()] for i in range(2, 5)]) * scale

    line5 = lines[5].split()
    if line5[0].isalpha():
        elements = line5
        counts = [int(x) for x in lines[6].split()]
        start_idx = 7
    else:
        counts = [int(x) for x in line5]
        elements = [f"X{i+1}" for i in range(len(counts))]
        start_idx = 6

    if lines[start_idx].lower().startswith('s'):
        start_idx += 1
    coord_type = lines[start_idx].lower()
    start_idx += 1

    total_atoms = sum(counts)
    raw_coords = np.array([[float(x) for x in lines[start_idx + i].split()[:3]] for i in range(total_atoms)])

    if coord_type.startswith('d') or coord_type.startswith('f'):
        coords = np.dot(raw_coords, cell)
    else:
        coords = raw_coords * scale

    atom_labels = []
    atom_symbols = []
    for el, c in zip(elements, counts):
        for idx in range(1, c + 1):
            atom_labels.append(f"{el}{idx}")
            atom_symbols.append(el)

    return cell, elements, counts, coords, atom_labels, atom_symbols


def find_bonds_by_center(center_idx, coords, cell, atom_symbols, r_max, ligand_elements=None):
    bonds = []
    c_pos = coords[center_idx]
    n_atoms = len(coords)

    shifts = np.array([[i, j, k] for i in [-1, 0, 1] for j in [-1, 0, 1] for k in [-1, 0, 1]])
    cart_shifts = np.dot(shifts, cell)

    for i in range(n_atoms):
        if i == center_idx:
            continue
        tgt_sym = atom_symbols[i]
        if ligand_elements and (tgt_sym not in ligand_elements):
            continue

        diff = coords[i] + cart_shifts - c_pos
        dists = np.linalg.norm(diff, axis=1)
        min_dist = np.min(dists)

        if min_dist <= r_max:
            bonds.append((center_idx, i, min_dist))

    bonds.sort(key=lambda x: x[2])
    return bonds


def create_lobster_slurm_script(target_dir, lobster_bin, lobster_cores):
    """单独生成 LOBSTER 专用提交脚本，使用用户手动设定的核数"""
    slurm_file = target_dir / "lobster_slurm.sh"
    content = f"""#!/bin/bash
#SBATCH -p debug                # 分区（队列）
#SBATCH -A slurm1               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH --ntasks-per-node={lobster_cores}    # LOBSTER 最优线程数
#SBATCH --mem=350G              # 内存限制
#SBATCH -t 72:00:00             # 最大运行时间
#SBATCH -J lobster_calc         # 作业名称
#SBATCH -o lobster_%j.out       # 标准输出
#SBATCH -e lobster_%j.err       # 错误输出

# ==========================================
# 1. 安全清理机制
# ==========================================
cleanup() {{
    echo "Caught signal, cleaning up child processes..."
    pkill -P $$
    exit
}}
trap cleanup EXIT SIGINT SIGTERM

# ==========================================
# 2. 环境配置与 OpenMP 多线程
# ==========================================
ulimit -s unlimited

# LOBSTER 为 OpenMP 纯多线程程序
export OMP_NUM_THREADS={lobster_cores}
export MKL_NUM_THREADS={lobster_cores}

# ==========================================
# 3. 路径与程序
# ==========================================
LOBSTER_EXE="{lobster_bin}"

# ==========================================
# 4. 执行计算
# ==========================================
echo "LOBSTER Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Allocated OpenMP threads: {lobster_cores}"
echo "Using executable: $LOBSTER_EXE"

if [ ! -f "CONTCAR" ] && [ -f "POSCAR" ]; then
    cp POSCAR CONTCAR
fi

for file in POSCAR POTCAR WAVECAR lobsterin; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found for LOBSTER calculation!"
        exit 1
    fi
done

$LOBSTER_EXE > lobsterout 2>&1

echo "LOBSTER Job finished at: $(date)"

# ==========================================
# 5. 后处理与收尾自检
# ==========================================
if [ -f "lobsterout" ]; then
    if grep -iq "error" lobsterout; then
        echo "[-] LOBSTER calculation reported errors. Check lobsterout for details."
    else
        echo "[√] LOBSTER successfully finished without errors."
    fi
fi
"""
    with open(slurm_file, 'w', encoding='utf-8') as f:
        f.write(content)
    return slurm_file


def run_cohp_workflow(args=None):
    """🚀 VASPFLOW COHP: 晶体轨道哈密顿布居环境构建、参数继承与自动级联提交"""
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "cohp"
    tp = base_dir / target_folder

    print("\n" + "=" * 90)
    print(f" 🧭 VASPFLOW MODE: COHP 晶体轨道哈密顿布居环境构建 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 90)

    # 1. 结构与几何解析
    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构资产！")
        return

    cell, elements, counts, coords, atom_labels, atom_symbols = parse_structure_geometry(src_structure)
    label_to_idx = {label.lower(): idx for idx, label in enumerate(atom_labels)}

    print("\n[COHP 成键分析模式选择]")
    print("  [1] 指定两个原子 (如 Fe1 O4 或 Fe2-O1，点对点精确计算，无需搜索半径)")
    print("  [2] 指定某个中心原子与该原子所有的对应配体 (如中心 Fe1，按搜索半径锁定)")
    print("  [3] 指定一类或多类中心原子与对应配体 (如 'Fe, Co'，分别定制半径并批量锁定)")
    mode = input("请选择成键模式序号 (1/2/3, 回车默认 1): ").strip() or "1"

    print("\n" + "-" * 70)
    print(" 📌 结构内元素及对应原子编号范围:")
    for el, c in zip(elements, counts):
        print(f"  • 【{el:2s}】: 共 {c:3d} 个原子 (范围: {el}1 ~ {el}{c})")
    print("-" * 70)

    selected_bonds = []

    if mode == '1':
        while True:
            pair_str = input("  [?] 请输入目标成键的两个原子标签 (如 'Fe1 O4' 或 'Fe1-O4'): ").strip()
            tokens = [t.strip() for t in re.split(r'[-\s,]+', pair_str) if t.strip()]
            if len(tokens) == 2 and tokens[0].lower() in label_to_idx and tokens[1].lower() in label_to_idx:
                idx1 = label_to_idx[tokens[0].lower()]
                idx2 = label_to_idx[tokens[1].lower()]
                b_res = find_bonds_by_center(idx1, coords, cell, atom_symbols, 10.0, [atom_symbols[idx2]])
                dist = next((d for c, i, d in b_res if i == idx2), 0.0)
                selected_bonds.append((idx1, idx2, dist))
                break
            print("[-] 标签输入无效，请重新输入。")

    elif mode == '2':
        while True:
            center_str = input("  [?] 请输入中心原子标签 (如 Fe1): ").strip()
            if center_str.lower() in label_to_idx:
                c_idx = label_to_idx[center_str.lower()]
                print(f"      -> 已锁定中心原子: {atom_labels[c_idx]} (全局行号 #{c_idx + 1})")
                break
            print("[-] 标签输入无效，请重新输入。")

        r_input = input("  [?] 请输入配体最大搜索截断半径 R_max (单位 Å, 回车默认 3.0): ").strip()
        r_max = float(r_input) if r_input else 3.0

        ligands_in = input("  [?] 请输入候选配体元素种类 (多个用空格隔开，直接回车或输入 'all' 表示全部种类): ").strip()
        ligand_list = None if (not ligands_in or ligands_in.lower() == 'all') else ligands_in.split()
        selected_bonds = find_bonds_by_center(c_idx, coords, cell, atom_symbols, r_max, ligand_list)

    elif mode == '3':
        while True:
            target_in = input("  [?] 请输入指定的一类或多类中心原子元素 (如 'Fe' 或 'Fe, Co'): ").strip()
            tokens = [t.strip() for t in re.split(r'[,;\s]+', target_in) if t.strip()]
            
            matched_centers = []
            for t in tokens:
                matched_el = next((e for e in elements if e.lower() == t.lower()), None)
                if matched_el and matched_el not in matched_centers:
                    matched_centers.append(matched_el)
                elif not matched_el:
                    print(f"  [-] 警告: 元素 '{t}' 不在当前体系中，已忽略。")
            
            if matched_centers:
                break
            print("[-] 未匹配到任何有效元素，请重新输入。")

        # 依次针对每种中心元素配置搜索半径和候选配体
        seen_pairs = set()  # 防止多中心元素互为配体时产生重复成键
        for target_el in matched_centers:
            print(f"\n  ⚙️  正在配置中心元素 【{target_el}】 的检索规则:")
            r_in = input(f"      [?] 请输入 【{target_el}】 的搜索半径 R_max (单位 Å, 回车默认 2.5): ").strip()
            r_max = float(r_in) if r_in else 2.5

            lig_in = input(f"      [?] 请输入 【{target_el}】 的候选配体元素 (回车默认全部): ").strip()
            lig_list = None if (not lig_in or lig_in.lower() == 'all') else [x.strip() for x in re.split(r'[,;\s]+', lig_in) if x.strip()]

            # 遍历结构中该元素的所有原子
            added_for_el = 0
            for idx, sym in enumerate(atom_symbols):
                if sym == target_el:
                    b_list = find_bonds_by_center(idx, coords, cell, atom_symbols, r_max, lig_list)
                    for c_i, t_i, d in b_list:
                        pair_key = tuple(sorted((c_i, t_i)))
                        if pair_key not in seen_pairs:
                            seen_pairs.add(pair_key)
                            selected_bonds.append((c_i, t_i, d))
                            added_for_el += 1
            print(f"      [√] 中心元素 【{target_el}】 检索完毕，新增捕获 {added_for_el} 条有效成键。")

    if not selected_bonds:
        print("[-] 未在选定规则下检索到任何成键！")
        return

    tp.mkdir(parents=True, exist_ok=True)
    list_file = tp / "COHP_BONDS_LIST.txt"
    with open(list_file, 'w', encoding='utf-8') as f:
        f.write(f"序号 | 成键化学键标识 | POSCAR 原子行号 | 键长 (Å)\n")
        f.write("-" * 65 + "\n")
        for i, (a1, a2, d) in enumerate(selected_bonds, 1):
            f.write(f"{i:4d} | {atom_labels[a1]}-{atom_labels[a2]:<12s} | atom {a1+1:3d} - atom {a2+1:3d} | {d:8.4f}\n")

    print("\n" + "-" * 80)
    print(f" 📋 已成功锁定 {len(selected_bonds)} 条成键分析通道 (详细原子归属清单):")
    print("-" * 80)
    print(f" {'序号':^6} | {'成键化学键标识':^20} | {'POSCAR 原子行号':^22} | {'键长 (Å)':^12} |")
    print("-" * 80)
    for i, (a1, a2, d) in enumerate(selected_bonds, 1):
        bond_str = f"{atom_labels[a1]}-{atom_labels[a2]}"
        pos_str = f"atom {a1+1} - atom {a2+1}"
        print(f" {i:^6d} | {bond_str:^20} | {pos_str:^22} | {d:^12.4f} |")
    print("-" * 80)
    print(f" [+] 成键详细归属映射表已导出至: {list_file.resolve()}")

    # 2. 手动指定 LOBSTER 专用计算核心数
    print("\n" + "-" * 80)
    print(" 🕹️  LOBSTER 核心参数配置")
    print("-" * 80)
    print("  💡 提示: LOBSTER 为 OpenMP 内存密集型，核数并非越多越好 (推荐设置 16 或 32 核)。")
    threads_in = input("  [?] 请输入 LOBSTER 计算使用的 CPU 核心数 (回车默认 16): ").strip()
    lobster_cores = int(threads_in) if (threads_in.isdigit() and int(threads_in) > 0) else 16
    print(f"      -> 已设定 LOBSTER 并行核心数: 【{lobster_cores} 核】")

    gen = LobsterinGenerator(elements, threads=lobster_cores)

    e_range_in = input("  [?] 能量窗口 [起始, 结束] (例如 '-12 6', 回车默认 '-12 6'): ").strip()
    if e_range_in:
        vals = [float(x) for x in re.findall(r'[-\d\.]+', e_range_in)]
        if len(vals) >= 2:
            gen.energy_range = (min(vals[0], vals[1]), max(vals[0], vals[1]))

    cohp_steps_in = input("  [?] 采样点数 COHPSteps (回车默认 2001): ").strip()
    if cohp_steps_in.isdigit():
        gen.cohp_steps = int(cohp_steps_in)

    smear_in = input("  [?] 高斯展宽 (回车默认 0.05): ").strip()
    if smear_in:
        try: gen.gaussian_smearing = float(smear_in)
        except ValueError: pass

    basis_in = input("  [?] 基组选择 (0=bunge, 1=koga, 2=pbeVaspFit2015, 回车默认 2): ").strip() or "2"
    gen.basis_type = LobsterinGenerator.BASIS_PRESETS.get(basis_in, 'pbeVaspFit2015')

    mask_in = input("  [?] 控制掩码 (回车默认 1111110, 支持 8 位掩码控制实空间哈密顿量): ").strip() or "1111110"
    gen.set_controls_from_mask(mask_in)

    # 若掩码未满 8 位，则提供显式确认开关
    if len(mask_in.strip()) < 8:
        h_real_in = input("  [?] 是否输出实空间哈密顿矩阵 writeRealSpaceHamiltonian? (y/n, 回车默认 n): ").strip().lower()
        if h_real_in in ['y', 'yes', '1', 'true']:
            gen.write_real_space_hamiltonian = True

    if gen.write_real_space_hamiltonian:
        print("      -> 已激活实空间哈密顿矩阵输出: 【writeRealSpaceHamiltonian】")

    for a1, a2, _ in selected_bonds:
        gen.add_bond(a1 + 1, a2 + 1)

    gen.write(tp / "lobsterin")

    # 3. 继承所有自洽资产 (包含 WAVECAR 极速自洽)
    shutil.copy2(src_structure, tp / "POSCAR")
    inherited_files = ["POTCAR", "KPOINTS", "vasp_slurm.sh", "CHGCAR", "WAVECAR"]
    for f in inherited_files:
        src_f = base_dir / f
        if src_f.exists() and src_f.stat().st_size > 0:
            shutil.copy2(src_f, tp / f)
            print(f"  [+] 成功继承自洽资产: {f}")

    if (base_dir / "INCAR").exists():
        shutil.copy2(base_dir / "INCAR", tp / "INCAR")
    else:
        (tp / "INCAR").touch()

    # 4. INCAR 注入参数：关闭对称性 (ISYM = -1) 且输出波函数
    inherited_algo = get_inherited_algo()
    overrides = {
        'NSW': 0,
        'IBRION': -1,
        'ISYM': -1,             # 关闭对称性以展开全 k 点波函数
        'LWAVE': ".TRUE.",      # 必须输出 WAVECAR 供 LOBSTER 投影
        'LCHARG': ".TRUE.",
        'ALGO': inherited_algo
    }
    smart_modify_incar(tp / "INCAR", overrides, to_disable=['ISIF', 'EDIFFG', 'POTIM'])

    # 5. 生成对齐核心数的 lobster_slurm.sh (使用手动设定的 lobster_cores)
    lobster_bin = ensure_lobster_available()
    create_lobster_slurm_script(tp, lobster_bin, lobster_cores)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 COHP 计算环境构建就绪！执行路径: {tp.resolve()}/")
    print(f"    • 阶段一 (VASP 静态): 使用原生 vasp_slurm.sh (满配核数极速收敛，算完退出)")
    print(f"    • 阶段二 (LOBSTER): 专属独立任务 ({lobster_cores} 核最优多线程加速)")
    print("=" * 90)

    # 6. 免询问自动级联提交：VASP 算完退出后自动拉起 LOBSTER
    vasp_job_id = None
    res_vasp = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
    vasp_output = res_vasp.stdout.strip()
    print(f"\n  🚀 [阶段一] 已自动提交 VASP 静态自洽: {vasp_output}")

    m = re.search(r'(\d+)', vasp_output)
    if m:
        vasp_job_id = m.group(1)

    if vasp_job_id:
        cmd_dep = ["sbatch", f"--dependency=afterok:{vasp_job_id}", "lobster_slurm.sh"]
        res_lobster = subprocess.run(cmd_dep, cwd=tp, capture_output=True, text=True)
        lobster_output = res_lobster.stdout.strip()
        print(f"  🔗 [阶段二] 已自动挂接 LOBSTER 级联任务 (依赖 Job {vasp_job_id}): {lobster_output}")
        print(f"     💡 调度状态: VASP 计算完成后，Slurm 将自动以 {lobster_cores} 核心拉起 LOBSTER 计算。")
    else:
        print("  [-] 无法提取 VASP 作业 ID，请在阶段一完成后手动执行: cd cohp && sbatch lobster_slurm.sh")