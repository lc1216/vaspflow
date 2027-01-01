# -*- coding: utf-8 -*-
import os
import sys
import shutil
from pathlib import Path
from core import smart_modify_incar, get_fft_grid_from_outcar
from pathutil import copy_asset, copy_asset_if_nonempty, resolve_target_dir, same_path

def run_cont_workflow(args=None):
    """🚀 VASPFLOW CONT: 单胞/几何优化与常规计算高精度无损接续工作流"""
    base_dir = Path(".")
    target_dir = resolve_target_dir(args, default_name="restart", base=base_dir)
    target_folder = target_dir.name if target_dir != base_dir else "."
    in_place = same_path(target_dir, base_dir)

    print("\n" + "="*85)
    print(f" 🔄 VASPFLOW CONT: 资产接续计算环境构建总线 ➡️ [ 目标工作区: ./{target_folder}/ ]")
    print("="*85)

    # 1. 结构资产交割 (优先 CONTCAR，降级 POSCAR)
    contcar_path = base_dir / "CONTCAR"
    poscar_path = base_dir / "POSCAR"

    if contcar_path.exists() and contcar_path.stat().st_size > 0:
        src_structure = contcar_path
        print(f"  [√] 成功捕获上一轮有效基态弛豫资产: ./CONTCAR ➡️ 新 POSCAR")
    elif poscar_path.exists() and poscar_path.stat().st_size > 0:
        src_structure = poscar_path
        print(f"  [-] 警告: 未找到有效 CONTCAR，降级沿用母版初始结构: ./POSCAR")
    else:
        print("[-] VASPFLOW 错误: 当前目录下未检测到任何有效的 CONTCAR 或 POSCAR 结构资产！")
        return 1

    target_dir.mkdir(parents=True, exist_ok=True)
    if not in_place:
        copy_asset(src_structure, target_dir / "POSCAR")

        # 2. 基础计算环境资产迁移
        essential_files = ["INCAR", "POTCAR", "KPOINTS", "vasp_slurm.sh"]
        for f in essential_files:
            if copy_asset_if_nonempty(base_dir / f, target_dir / f):
                print(f"  [+] 成功平移关键运行文件: {f}")
    else:
        print("  [i] 原位模式：保留当前目录文件，不改写母版 POSCAR")

    # 3. 电子态波函数与电荷密度资产平移
    has_wavecar = False
    has_chgcar = False

    if (base_dir / "WAVECAR").exists() and (base_dir / "WAVECAR").stat().st_size > 0:
        print("  [*] 检测到母版有效 WAVECAR (波函数)，正在注入续算环境...")
        copy_asset(base_dir / "WAVECAR", target_dir / "WAVECAR")
        has_wavecar = True

    if (base_dir / "CHGCAR").exists() and (base_dir / "CHGCAR").stat().st_size > 0:
        print("  [*] 检测到母版有效 CHGCAR (电荷密度)，正在注入续算环境...")
        copy_asset(base_dir / "CHGCAR", target_dir / "CHGCAR")
        has_chgcar = True

    # 4. 智能交互配置 INCAR 续算标签
    print("-" * 85)
    user_nsw = input("  [?] 请输入续算的最大离子步数 NSW (回车默认沿用母版设置): ").strip()
    
    overrides = {}
    to_disable = []

    # 波函数与电荷读取策略
    if has_wavecar:
        overrides['ISTART'] = 1
        print("  [√] 已自动配置: ISTART = 1 (从已有 WAVECAR 重启波函数)")
    else:
        overrides['ISTART'] = 0

    if has_chgcar:
        overrides['ICHARG'] = 1
        print("  [√] 已自动配置: ICHARG = 1 (从已有 CHGCAR 重启电荷自洽)")

    if user_nsw.isdigit():
        overrides['NSW'] = int(user_nsw)
        print(f"  [√] 已更新离子步上限: NSW = {user_nsw}")

    # 锁定母版三维 FFT 网格防止插值误差
    grid = get_fft_grid_from_outcar(".")
    if grid:
        overrides.update(grid)
        print(f"  [√] [网格互锁] 成功继承母版精细空间 FFT 网格尺寸: {grid}")

    incar_target = target_dir / "INCAR"
    if incar_target.exists():
        smart_modify_incar(incar_target, overrides, to_disable=to_disable)
        print("  [√] 续算专用 INCAR 脚本重组完成！")

    print("=" * 85)
    print(f"[√] 🎉 接续计算环境组装就绪！进入目录即可一键提交：")
    print(f"    👉 cd {target_dir.resolve()}")
    print(f"    👉 sbatch vasp_slurm.sh")
    print("=" * 85 + "\n")
    return 0