# -*- coding: utf-8 -*-
import shutil
from pathlib import Path
from core import get_fft_grid_from_outcar, smart_modify_incar, parse_poscar
from .common import apply_vaspkit_kpoints, resolve_metal_smearing, ask_ibrion
from pathutil import copy_asset, copy_asset_if_nonempty, resolve_target_dir, same_path
from ui import TaskSubmitter


def run_geo_workflow(args=None):
    base_dir = Path(".")
    target_dir = resolve_target_dir(args, default_name="geo", base=base_dir)
    target_folder = target_dir.name if target_dir != base_dir else "."
    in_place = same_path(target_dir, base_dir)

    print("\n" + "=" * 80)
    print(f" ⚙️  VASPFLOW 固定单胞几何优化工作流 -> [ 目标执行区: ./{target_dir.name}/ ]")
    print("=" * 80)

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前目录下未检测到任何有效的 POSCAR 或 CONTCAR 引导结构！")
        return 1

    print("-" * 80)
    print(" 🕹️  VASPFLOW GEO 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_algo = input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal"
    user_nelm = input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200"
    user_nsw = input("  -> 输入最大离子步弛豫步数 NSW (GEO 阶段默认稍微偏高: 500): ").strip() or "500"
    user_ediff = input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05"
    user_ediffg = input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02"
    user_isym = input("  -> 输入对称性控制开关 ISYM (GEO 阶段默认保留高对称加速: 2): ").strip() or "2"
    user_lreal = input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto"
    user_kspace = input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    print("-" * 80)

    target_dir.mkdir(parents=True, exist_ok=True)
    if not in_place:
        copy_asset(src_structure, target_dir / "POSCAR")
        for f in ["POTCAR", "INCAR", "vasp_slurm.sh"]:
            copy_asset_if_nonempty(base_dir / f, target_dir / f)
        print(f"  [√] 结构资产平移交割完毕: ./{target_folder}/POSCAR")
    else:
        # 原位模式：不改写母版 POSCAR；仅确保目标目录有可用 POSCAR
        if copy_asset(src_structure, target_dir / "POSCAR") or (target_dir / "POSCAR").is_file():
            print("[i] 原位模式：保留当前目录作为目标工作区")

    apply_vaspkit_kpoints(target_dir, user_kspace)
    grid = get_fft_grid_from_outcar(".")

    overrides = {
        'IBRION': ask_ibrion(default=2, isif=2),
        'ISIF': 2,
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

    # 纯金属体系：自动切到金属展宽（ISMEAR=1），SIGMA 交互确认（默认 0.2）
    try:
        g_elements, _, _, _, g_only_metals = parse_poscar(target_dir / "POSCAR")
        metal_sigma = resolve_metal_smearing(g_elements, g_only_metals, {})
        if metal_sigma is not None:
            overrides['ISMEAR'] = 1
            overrides['SIGMA'] = f"{metal_sigma:g}"
    except SystemExit:
        # parse_poscar 对坏 POSCAR 会 sys.exit；这里不阻断整个流程，交给 VASP 自己报
        pass

    incar_target = target_dir / "INCAR"
    if not incar_target.exists():
        print("  [-] 提示: 母版目录未提供 INCAR，已创建空白 INCAR 供后续写入显式参数。")
        incar_target.touch()

    smart_modify_incar(incar_target, overrides, to_disable=[])
    print("=" * 80 + "\n[√] 🎉 固定单胞几何结构弛豫环境组装大功告成！\n")

    # 统一使用 TaskSubmitter 处理提交
    if (target_dir / "vasp_slurm.sh").exists():
        if TaskSubmitter.confirm_submit("[?] 是否立即提交 GEO 优化作业？ (y/n, 回车默认 y): "):
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="GEO Optimization")
    return 0