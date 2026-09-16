# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar, parse_poscar

# =========================================================================
# 常量定义与公共工具函数
# =========================================================================

ORBITAL_NUM_MAP = {
    's': 1,
    'p': 3,
    'px': 1, 'py': 1, 'pz': 1,
    'd': 5,
    'dz2': 1, 'dxz': 1, 'dyz': 1, 'dx2-y2': 1, 'dxy': 1,
    't2g': 3, 'eg': 2,
    'f': 7,
    'sp3': 4, 'sp2': 3, 'sp': 2
}

def get_inherited_algo():
    """继承当前工作目录下 INCAR 中的 ALGO 设置"""
    algo_val = "Normal"
    incar_path = Path("INCAR")
    if incar_path.exists():
        try:
            with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ALGO':
                            algo_val = v
                            break
        except Exception:
            pass
    return algo_val


# =========================================================================
# 1. 经典 DOS 模式 (保持原版逻辑完全不变)
# =========================================================================

def run_dos_workflow(args):
    """🚀 原标准常规 DOS 态密度静态计算流程 (纯 vaspkit + VASP 原生 LORBIT)"""
    target_dir = args[0] if len(args) > 0 else 'dos'
    print(f"=== [VASPFLOW MODE: DOS] 建立态密度计算子目录: {target_dir} ===")
    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    # 1. 复制静态计算基础资产
    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    # 2. 结构文件优先选用 CONTCAR
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")
    else:
        print("[-] 错误: 未检测到有效的 POSCAR 或 CONTCAR 结构文件！")
        sys.exit(1)

    # 3. 调用 vaspkit 生成高密 DOS K 网格 (03 -> 302)
    print("  [*] 正在调用 vaspkit 生成高密 DOS K 网格...")
    subprocess.run(['vaspkit'], cwd=tp, input="03\n302\n", text=True, capture_output=True)
    if (tp / "KPATH.in").exists():
        shutil.move(tp / "KPATH.in", tp / "KPOINTS")

    # 4. 组装并修改 INCAR 静态参数
    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ALGO": inherited_algo,
        "ICHARG": "11",
        "LORBIT": "11",
        "NEDOS": "2001"
    }
    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
    print(f"[√] DOS 静态计算环境配置就绪（已同步继承母版 ALGO = {inherited_algo}，设置 NEDOS = 2001, LORBIT = 11）。")

    # 5. Slurm 自动派发
    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败，请进入目录手动检查: {submit_res.stderr.strip()}")
    else:
        print("  [-] 提示: 未检测到 vasp_slurm.sh 脚本，跳过自动提交。")


# =========================================================================
# 2. DOS_90 专属工具函数 (仅供 dos_90 使用)
# =========================================================================

def _get_ispin_from_incar(incar_path="INCAR"):
    """读取 INCAR 中的 ISPIN 设定，默认返回 1"""
    if not Path(incar_path).exists():
        return 1
    try:
        with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                line_clean = line.split('#')[0].split('!')[0].strip()
                if '=' in line_clean:
                    k, v = map(str.strip, line_clean.split('=', 1))
                    if k.upper() == 'ISPIN':
                        return int(v.split()[0])
    except Exception:
        pass
    return 1

def _get_efermi_and_nbands(outcar_path="OUTCAR"):
    """从 OUTCAR 中流式提取费米能级 E-fermi 与总能带数 NBANDS"""
    efermi = 0.0
    nbands = None
    if not Path(outcar_path).exists():
        return efermi, nbands

    try:
        with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "NBANDS" in line and nbands is None:
                    m = re.search(r'NBANDS\s*=\s*(\d+)', line)
                    if m:
                        nbands = int(m.group(1))
                if "E-fermi" in line:
                    parts = line.split()
                    for idx, token in enumerate(parts):
                        if "E-fermi" in token and idx + 2 < len(parts):
                            try:
                                efermi = float(parts[idx + 2])
                            except ValueError:
                                pass
    except Exception:
        pass
    return efermi, nbands

def _get_lattice_from_poscar(poscar_path="POSCAR"):
    """读取 POSCAR 的真实笛卡尔晶格基矢"""
    if not Path(poscar_path).exists():
        return None
    try:
        with open(poscar_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
        scale = float(lines[1])
        lat = []
        for i in range(2, 5):
            lat.append([float(x) * scale for x in lines[i].split()[:3]])
        return lat
    except Exception:
        return None

def _get_kgrid_from_kpoints(kpoints_path="KPOINTS"):
    """从 KPOINTS 读取规则网格尺寸 (N1, N2, N3)"""
    if not Path(kpoints_path).exists():
        return None
    try:
        with open(kpoints_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]
        for line in lines[2:]:
            parts = line.split()
            if len(parts) >= 3 and all(p.isdigit() for p in parts[:3]):
                return [int(p) for p in parts[:3]]
    except Exception:
        pass
    return None

def _interactive_generate_wannier_win(win_path, element_counts, total_nbands=None, efermi=0.0, lattice=None, kgrid=None):
    """仅供 dos_90 调用：交互式生成完整的 wannier90.win 文件"""
    print("\n" + "=" * 78)
    print(" 🛠️  [Wannier90 核心参数交互面板] 自动分析基准与参数调优")
    print(f"  体系元素与原子数 : {element_counts}")
    print(f"  自洽 OUTCAR 侦测基准: 费米能级 E_Fermi = {efermi:.4f} eV | 总能带数 NBANDS = {total_nbands}")
    if kgrid:
        print(f"  侦测到 K 网格划分: {kgrid[0]} x {kgrid[1]} x {kgrid[2]}")
    print("=" * 78)

    # 1. 轨道投影解析
    print("\n[1/4] 设定拟投影的目标元素与轨道 (用于自适应推导 num_wann):")
    print("      格式示例: Fe:d; O:p  或  Ti:d,s; O:p; C:p")
    user_proj = input("  [?] 请输入投影规则: ").strip()

    projections_block = []
    num_wann = 0

    if user_proj:
        specs = [item.strip() for item in user_proj.split(';') if item.strip()]
        for spec in specs:
            if ':' not in spec:
                continue
            elem, orbitals_str = spec.split(':', 1)
            elem = elem.strip()
            orbitals = [o.strip().lower() for o in orbitals_str.split(',') if o.strip()]

            if elem not in element_counts:
                print(f"  [-] 警告: 元素 {elem} 不在 POSCAR 结构中，跳过此项。")
                continue

            elem_count = element_counts[elem]
            for orb in orbitals:
                projections_block.append(f"{elem}:{orb}")
                orb_deg = ORBITAL_NUM_MAP.get(orb, 1)
                num_wann += elem_count * orb_deg

    print(f"  [√] 自适应推导完成 -> 目标 Wannier 轨道中心总数 (num_wann) = {num_wann}")

    # 2. 能带条数设置
    default_nbands = total_nbands if (total_nbands and total_nbands >= num_wann) else max(num_wann + 16, num_wann)
    print(f"\n[2/4] 设置参与计算的能带数 num_bands:")
    nb_in = input(f"  [?] 能带数 num_bands [默认: {default_nbands}]: ").strip()
    num_bands = int(nb_in) if nb_in.isdigit() else default_nbands

    # 3. 解纠缠能窗设置 (以实际费米面为基准计算推荐值)
    def_win_min = round(efermi - 15.0, 2)
    def_win_max = round(efermi + 8.0, 2)
    def_froz_min = round(efermi - 12.0, 2)
    def_froz_max = round(efermi + 2.5, 2)

    print(f"\n[3/4] 解纠缠与冻结能窗设定 (Disentanglement Windows):")
    print(f"      推荐基准: 外能窗 [{def_win_min}, {def_win_max}] eV | 内冻结窗 [{def_froz_min}, {def_froz_max}] eV")
    use_win = input("  [?] 是否写入解纠缠能窗? (强烈推荐启用) [Y/n]: ").strip().lower()

    win_min, win_max, froz_min, froz_max = None, None, None, None
    if use_win not in ['n', 'no']:
        win_str = input(f"  [?] 外能窗范围 dis_win_min dis_win_max [默认: {def_win_min} {def_win_max}]: ").strip()
        if win_str:
            parts = win_str.split()
            win_min, win_max = float(parts[0]), float(parts[1])
        else:
            win_min, win_max = def_win_min, def_win_max

        froz_str = input(f"  [?] 内冻结窗范围 dis_froz_min dis_froz_max [默认: {def_froz_min} {def_froz_max}]: ").strip()
        if froz_str:
            parts = froz_str.split()
            froz_min, froz_max = float(parts[0]), float(parts[1])
        else:
            froz_min, froz_max = def_froz_min, def_froz_max

    # 4. DOS 计算控制参数
    def_dos_emin = round(efermi - 15.0, 2)
    def_dos_emax = round(efermi + 10.0, 2)
    def_dos_spacing = 0.01

    print(f"\n[4/4] Wannier 插值态密度 (DOS) 参数控制:")
    dos_range_in = input(f"  [?] DOS 采样能量范围 dos_emin dos_emax [默认: {def_dos_emin} {def_dos_emax}]: ").strip()
    if dos_range_in:
        parts = dos_range_in.split()
        dos_emin, dos_emax = float(parts[0]), float(parts[1])
    else:
        dos_emin, dos_emax = def_dos_emin, def_dos_emax

    dos_step_in = input(f"  [?] DOS 能量格点步长 dos_spacing (eV) [默认: {def_dos_spacing}]: ").strip()
    dos_spacing = float(dos_step_in) if dos_step_in else def_dos_spacing

    # 5. 组装输出文本
    content = []
    content.append("! ========================================================")
    content.append("! Generated automatically by VASPFLOW dos_90 mode")
    content.append("! ========================================================\n")
    content.append(f"num_wann        = {num_wann}")
    content.append(f"num_bands       = {num_bands}")
    content.append("dis_num_iter    = 1000")
    content.append("num_iter        = 500")
    content.append("iprint          = 2\n")

    if kgrid:
        content.append(f"mp_grid         = {kgrid[0]} {kgrid[1]} {kgrid[2]}\n")

    content.append("! --- Wannier Interpolated DOS Settings ---")
    content.append("dos             = true")
    content.append("dos_project     = true")
    content.append(f"dos_emin        = {dos_emin:.4f}")
    content.append(f"dos_emax        = {dos_emax:.4f}")
    content.append(f"dos_spacing     = {dos_spacing:.4f}\n")

    if win_min is not None and win_max is not None:
        content.append("! --- Disentanglement Window Settings ---")
        content.append(f"dis_win_min     = {win_min:.4f}")
        content.append(f"dis_win_max     = {win_max:.4f}")
    if froz_min is not None and froz_max is not None:
        content.append(f"dis_froz_min    = {froz_min:.4f}")
        content.append(f"dis_froz_max    = {froz_max:.4f}")
    content.append("")

    if lattice:
        content.append("begin unit_cell_cart")
        content.append("Ang")
        for vec in lattice:
            content.append(f"  {vec[0]:14.8f} {vec[1]:14.8f} {vec[2]:14.8f}")
        content.append("end unit_cell_cart\n")

    if projections_block:
        content.append("begin projections")
        for proj in projections_block:
            content.append(f"  {proj}")
        content.append("end projections\n")

    win_text = "\n".join(content)
    with open(win_path, 'w', encoding='utf-8') as f:
        f.write(win_text)

    print(f"\n  [√] 成功写入主配置文件: {win_path.name}")
    return win_text


# =========================================================================
# 3. DOS_90 专属模式 (全部改良特性生效于此)
# =========================================================================

def run_dos_90_workflow(args):
    """🚀 VASPFLOW DOS_90 模式：Wannier90 辅助高精插值态密度流水线"""
    target_dir = args[0] if len(args) > 0 else 'dos_90'
    print(f"=== [VASPFLOW MODE: DOS_90] 建立 Wannier90 辅助态密度计算目录: {target_dir} ===")
    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    # 1. 拷贝输入输出文件
    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    # 2. 结构文件优先选用 CONTCAR
    source_poscar = None
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
        source_poscar = "CONTCAR"
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")
        source_poscar = "POSCAR"
    else:
        print("[-] 错误: 当前目录缺失结构文件 (POSCAR/CONTCAR)！")
        sys.exit(1)

    # 3. 稳健解析元素信息 (切片保证安全解包)
    poscar_res = parse_poscar(source_poscar)
    elements, counts = poscar_res[0], poscar_res[1]
    elem_counts = dict(zip(elements, counts))

    # 4. 解析计算上下文：费米能级、能带数、晶格基矢、K网格与自旋设置
    efermi, nbands_found = _get_efermi_and_nbands("OUTCAR")
    lattice = _get_lattice_from_poscar(source_poscar)
    kgrid = _get_kgrid_from_kpoints("KPOINTS")
    ispin = _get_ispin_from_incar("INCAR")

    # 5. 交互式生成 wannier90.win 模板
    win_text = _interactive_generate_wannier_win(
        tp / "wannier90.win",
        elem_counts,
        total_nbands=nbands_found,
        efermi=efermi,
        lattice=lattice,
        kgrid=kgrid
    )

    # 若为自旋极化体系，同步克隆 .up.win 与 .dn.win 文件
    if ispin == 2:
        print("  [*] 检测到自旋极化计算 (ISPIN = 2)，同步生成 wannier90.up.win 与 wannier90.dn.win...")
        with open(tp / "wannier90.up.win", 'w', encoding='utf-8') as f:
            f.write(win_text)
        with open(tp / "wannier90.dn.win", 'w', encoding='utf-8') as f:
            f.write(win_text)

    # 6. 配置 INCAR (针对 Wannier 计算优化)
    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "ICHARG": "11",
        "ALGO": inherited_algo,
        "LWANNIER90": ".TRUE.",
        "LWRITE_UNK": ".FALSE.",
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ISYM": "0"              # 关闭对称性规约，保持全布里渊区 K 点
    }
    if ispin == 2:
        targets["LWANNIER90_RUN"] = ".TRUE."  # 驱动 VASP 在收敛后自动拉起内部 Wannier 求解器

    if grid:
        targets.update(grid)

    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
    print(f"[√] INCAR 配置已就绪 (LWANNIER90 = .TRUE., ISYM = 0, 继承 ALGO = {inherited_algo})。")

    # 7. 提交 Slurm 作业
    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败: {submit_res.stderr.strip()}")
    else:
        print("  [-] 提示: 未检测到 vasp_slurm.sh，跳过自动提交。")