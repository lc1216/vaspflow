# -*- coding: utf-8 -*-
import shutil
from pathlib import Path

import numpy as np

from .common import deploy_single_cell_calc, ask_vdw
from core import detect_vacuum_axis
from core import read_poscar_geometry
from pathutil import resolve_target_dir, same_path, copy_asset, first_positional
from ui import TaskSubmitter


def _looks_like_slab(poscar_path, min_gap=8.0):
    """检测 POSCAR 是否为带真空层的平板模型，返回 (是否平板, 轴名, 真空厚度)。"""
    try:
        cell, _el, _ct, cart = read_poscar_geometry(poscar_path)
        if cell is None or cart is None:
            return False, "", 0.0
        axis_idx, axis_name, gap = detect_vacuum_axis(np.asarray(cell), np.asarray(cart))
        return (gap >= min_gap), axis_name, gap
    except Exception:
        return False, "", 0.0


def run_cell_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 80)
    print(" ⚙️  VASPFLOW 变胞晶格体积完全弛豫控制台 (ISIF=3)")
    print("=" * 80)

    def _usable(p):
        try:
            return p.is_file() and p.stat().st_size > 0
        except OSError:
            return False

    if not _usable(base_dir / "POSCAR"):
        # POSCAR 缺失或为空时，若 CONTCAR 有效则复制一份（空 POSCAR 不能遮蔽 CONTCAR）
        contcar = base_dir / "CONTCAR"
        if _usable(contcar):
            copy_asset(contcar, base_dir / "POSCAR")
            print("  [i] 当前目录没有有效 POSCAR，已从 CONTCAR 复制一份")
        else:
            print("[-] VASPFLOW 错误: 当前目录下缺失核心母版 POSCAR（也没有有效 CONTCAR）！")
            return 1

    # ISIF=3 会让晶胞（含真空层）一起变。平板模型的真空层会被压实，
    # 表面原子随之被"推飞"——这类结构必须用 surf 的 ISIF=2。
    is_slab, vac_name, vac_gap = _looks_like_slab(base_dir / "POSCAR")
    if is_slab:
        print(f"\n[!] 检测到这是带真空层的平板模型（{vac_name.upper()} 轴真空 {vac_gap:.2f} Å）。")
        print("    ISIF=3 会连同真空层一起优化晶胞 —— 真空会被压实，表层原子沿真空轴被推走。")
        print("    平板模型请用 surf（ISIF=2，只弛豫原子并固定底层）：")
        print("        python vaspflow.py surf")
        ans = input("  [?] 仍要按 ISIF=3 变胞继续？(y/n, 回车默认 n 退回): ").strip().lower() or "n"
        if ans != "y":
            print("    已中止。")
            return

    # 文件夹参数通过统一解析器获取：自动跳过 --选项，且 '.'/当前目录按原位模式处理
    target_dir = resolve_target_dir(args, default_name=None, base=base_dir)
    is_folder_mode = not same_path(target_dir, base_dir)

    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU':
                        parent_ldauu_vals = v.split()
                        break
        except Exception:
            pass

    print("-" * 80)
    spin_choice = input("[?] 是否为本次变胞弛豫开启自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'

    # 色散校正：--novdw 关闭；--vdw / --vdw=12 / --vdw=d3bj 指定方法；否则交互选
    vdw_choice = None
    _vdw_given = False
    for _a in args:
        if _a in ("--novdw", "--no-vdw", "--nod3"):
            vdw_choice, _vdw_given = 0, True
        elif _a.startswith("--vdw="):
            from dispersion import parse_spec
            vdw_choice, _vdw_given = parse_spec(_a.split("=", 1)[1]), True
        elif _a in ("--vdw", "--d3"):
            vdw_choice, _vdw_given = 12, True
    if not _vdw_given:
        vdw_choice = ask_vdw(default=None, interactive=True)

    print("-" * 80)
    print(" 🕹️️  VASPFLOW CELL 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_inputs = {
        'isif': 3,
        'algo': input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal",
        'nelm': input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200",
        'nsw': input("  -> 输入最大离子步弛豫步数 NSW (默认 200): ").strip() or "200",
        'ediff': input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> 输入对称性控制开关 ISYM (0=关闭, 2=GGA, 默认 0): ").strip() or "0",
        'lreal': input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
        'kspace': input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    }
    print("-" * 80)

    if is_folder_mode:
        print(f"[*] 📂 [文件夹模式激活] 正在为您部署专属隔离工作区: {target_dir}/")
        target_dir.mkdir(parents=True, exist_ok=True)
        copy_asset(base_dir / "POSCAR", target_dir / "POSCAR")
    else:
        print(f"[*] 🚀 [原位模式激活] 将直接在当前 POSCAR 同级目录下原位生成/覆写计算输入文件。")

    deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals, vdw=vdw_choice)
    print("=" * 80 + f"\n[√] 🎉 变胞晶格体积完全弛豫环境部署就绪！\n")

    # 统一使用 TaskSubmitter 处理提交
    if (target_dir / "vasp_slurm.sh").exists():
        if TaskSubmitter.confirm_submit("[?] 是否立即提交 CELL 变胞优化作业？ (y/n, 回车默认 y): "):
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="CELL Relaxation")
    return 0