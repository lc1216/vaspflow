# -*- coding: utf-8 -*-
"""cdd —— 单个目录的差分电荷密度计算环境装配（NSW=0 静态，生成 CHGCAR）。

原来是 esc/esc_core.py 里的 run_cdd_workflow，随电荷密度相关代码一起归到这里。
"""
import shutil
import subprocess
from pathlib import Path

from core import get_fft_grid_from_outcar, smart_modify_incar
from ..esc_core import get_inherited_algo, get_kspacing_from_kpoints
from external import run_vaspkit
from pathutil import copy_asset_if_nonempty, first_positional, same_path
from ui import TaskSubmitter


def run_cdd_workflow(args):
    target_dir = first_positional(args, 'cdd')
    print(f"=== [VASPFLOW MODE: CDD] 建立差分电荷密度子目录 ===")
    tp = Path(target_dir); tp.mkdir(parents=True, exist_ok=True)
    for f in ["INCAR", "vasp_slurm.sh", "WAVECAR", "CHGCAR"]:
        copy_asset_if_nonempty(Path(f), tp / f)
    if not same_path(tp, Path(".")):
        if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
            copy_asset_if_nonempty(Path("CONTCAR"), tp / "POSCAR")
        elif Path("POSCAR").exists():
            copy_asset_if_nonempty(Path("POSCAR"), tp / "POSCAR")
    ok_pot, msg_pot = run_vaspkit(tp, "103\n")
    if not ok_pot:
        print(f"  [!] vaspkit 生成 POTCAR 失败: {msg_pot}")
    orig_ks = get_kspacing_from_kpoints("KPOINTS"); default_ks = orig_ks if orig_ks else "0.04"
    ks_input = input(f"  [?] 请输入自定义 K-Spacing (默认 {default_ks}): ").strip() or default_ks
    if ks_input in ["0", "0.0"]:
        ok_ks, msg_ks = run_vaspkit(tp, "102\n1\n1 1 1\n")
    else:
        ok_ks, msg_ks = run_vaspkit(tp, f"102\n2\n{ks_input}\n")
    if not ok_ks:
        print(f"  [!] vaspkit 生成 KPOINTS 失败: {msg_ks}")

    inherited_algo = get_inherited_algo()
    overrides = {'LWAVE': ".TRUE.", 'LCHARG': ".TRUE.", 'NSW': 0, 'IBRION': -1, 'ALGO': inherited_algo}

    grid = get_fft_grid_from_outcar(".")
    if grid: overrides.update(grid)
    smart_modify_incar(tp / "INCAR", overrides, to_disable=["ISIF", "EDIFFG"])
    print(f"[√] CDD 执行空间准备就绪（已同步继承母版 ALGO = {inherited_algo}）。")

    # 统一使用 TaskSubmitter 派发任务
    TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="ESC CDD")