# -*- coding: utf-8 -*-
"""energy —— 只做单点能计算的 INCAR 生成器。

物性和其他模块一致：母版 INCAR 全继承，再强制改成单点：

    NSW    = 0        不做离子步
    IBRION = -1       静态计算
    LCHARG = .TRUE.   写 CHGCAR（后续 chg/cdd/bader 都要用）
    LWAVE  = .TRUE.   写 WAVECAR（后续能带/DOS 可复用）
    EDIFFG / POTIM / ISIF  注释掉（单点用不到）

展宽、ENCUT、U 值、自旋、色散校正都按 `cell` 那套逻辑处理。
"""

import shutil
from pathlib import Path

from .common import ask_vdw, deploy_single_cell_calc, read_incar_value


def _ensure_poscar(base_dir: Path) -> bool:
    """没有 POSCAR 但有 CONTCAR 时自动复制一份。"""
    poscar = base_dir / "POSCAR"
    contcar = base_dir / "CONTCAR"
    if poscar.exists() and poscar.stat().st_size > 0:
        return True
    if contcar.exists() and contcar.stat().st_size > 0:
        shutil.copy2(contcar, poscar)
        print("  [i] 当前目录没有 POSCAR，已从 CONTCAR 复制一份作为 POSCAR")
        return True
    return False


def run_energy_workflow(args=None):
    """energy [--no-submit] [--vdw=...] —— 生成单点能计算的 INCAR 并（可选）提交。"""
    from ui import TaskSubmitter

    args = list(args or [])
    submit = True
    vdw_sel = None
    for a in args:
        if a == "--no-submit":
            submit = False
        elif a in ("--novdw", "--no-vdw"):
            vdw_sel = 0
        elif a.startswith("--vdw="):
            from dispersion import parse_spec
            vdw_sel = parse_spec(a.split("=", 1)[1])
        elif a in ("--vdw", "--d3"):
            vdw_sel = 12

    base_dir = Path(".")
    print("\n" + "=" * 80)
    print(" ⚡ VASPFLOW ENERGY: 单点能（static）计算环境构建")
    print("=" * 80)

    if not _ensure_poscar(base_dir):
        print("[-] VASPFLOW 错误: 当前目录下既没有 POSCAR 也没有 CONTCAR！")
        return 1

    # 母版 INCAR 里已有的 LDAUU，供 deploy 复用（保持 U 值不变）
    parent_ldauu_vals = None
    incar = base_dir / "INCAR"
    if incar.exists():
        val = read_incar_value(incar, "LDAUU")
        if val:
            parent_ldauu_vals = val.split()

    print("-" * 80)
    spin_choice = input("[?] 是否开启自旋极化? (y/n, 回车默认 y): ").strip().lower() or "y"

    if vdw_sel is None:
        vdw_sel = ask_vdw(default=None, interactive=True)

    print("-" * 80)
    print(" 🕹️  单点计算参数（其余全部继承母版 INCAR，回车用默认值）")
    print("-" * 80)
    user_inputs = {
        "algo": input("  -> ALGO (Normal/Fast/VeryFast, 默认 Fast): ").strip() or "Fast",
        "nelm": input("  -> 最大电子步 NELM (默认 400): ").strip() or "400",
        "ediff": input("  -> 电子步收敛 EDIFF (默认 1E-06，单点建议更紧): ").strip() or "1E-06",
        "isym": input("  -> ISYM (0=关闭, 2=GGA, 默认 0): ").strip() or "0",
        "lreal": input("  -> LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
        "kspace": input("  -> K-Spacing（0 = 锁定 Gamma 1x1x1，默认沿用): ").strip() or "0",
        # 单点固定值
        "isif": 2,
        "nsw": 0,
        "ibrion": -1,
        "ediffg": "-3E-02",
    }

    ans = input("\n[?] 是否写出 CHGCAR / WAVECAR？(y/n, 回车默认 y): ").strip().lower() or "y"
    want_chg = (ans == "y")

    print("-" * 80)
    deploy_single_cell_calc(
        base_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals,
        inherit_parent_incar=True, vdw=vdw_sel,
    )

    # 强制成"纯单点"：NSW=0 / IBRION=-1，并把单点用不到的标签注掉
    from core import smart_modify_incar

    overrides = {
        "NSW": 0,
        "IBRION": -1,
        "LCHARG": ".TRUE." if want_chg else ".FALSE.",
        "LWAVE": ".TRUE." if want_chg else ".FALSE.",
        "ISTART": 0,
        "ICHARG": 2,
    }
    smart_modify_incar(base_dir / "INCAR", overrides,
                       to_disable=["EDIFFG", "POTIM", "ISIF"])

    incar = base_dir / "INCAR"
    print(f"\n[√] 单点 INCAR 已生成: {incar.resolve()}")
    for key in ("NSW", "IBRION", "ALGO", "NELM", "EDIFF", "ISMEAR", "SIGMA",
                "ISPIN", "LCHARG", "LWAVE", "IVDW", "ENCUT"):
        val = read_incar_value(incar, key)
        if val is not None:
            print(f"      {key:<8s} = {val}")
    print("=" * 80)

    if not submit:
        print("[i] --no-submit：未提交。手动执行： sbatch vasp_slurm.sh")
        return 0

    ans = input("\n[?] 是否立即提交单点计算作业？(y/n, 回车默认 y): ").strip().lower() or "y"
    if ans != "y":
        print("[i] 未提交。手动执行： sbatch vasp_slurm.sh")
        return 0
    jid = TaskSubmitter.submit_job(base_dir, "vasp_slurm.sh", desc="Single-point energy")
    if jid:
        print(f"[√] 已提交，Job ID: {jid}")
        print("    算完后可直接做： chg / cdd / bader / dos")
    return 0
