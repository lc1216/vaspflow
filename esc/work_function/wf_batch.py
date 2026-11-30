# -*- coding: utf-8 -*-
"""wf batch —— 为一系列表面模型目录装配 wf/ 并批量提交功函数计算。

功函数的计算与报表见 wf_report.py（wf report）。
"""
import shutil
import subprocess
from pathlib import Path

from core import get_fft_grid_from_outcar, smart_modify_incar
from .wf import (read_poscar_geometry, detect_vacuum_axis, ask_gga,
                 strip_paren_descriptions)
from .wf_report import _read_fermi, _structure_of, _find_series
from conv.status import inspect_dir as inspect_calc_dir, STATE_OK
from ui import TaskSubmitter

WF_INHERIT = ["INCAR", "POTCAR", "KPOINTS", "vasp_slurm.sh", "CHGCAR"]


def _inherited_algo(d: Path):
    """从母版 INCAR 读 ALGO，读不到就用 Normal。"""
    p = d / "INCAR"
    if p.exists():
        for ln in p.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = ln.split("#")[0].split("!")[0].strip()
            if s.upper().startswith("ALGO"):
                parts = s.split("=", 1)
                if len(parts) == 2 and parts[1].strip():
                    return parts[1].strip().split()[0]
    return "Normal"


def setup_one_wf(src_dir: Path, target: str = "wf", gga: str = None,
                 novdw: bool = False, log=print):
    """在 src_dir 下装配 target/ 目录，返回 target_dir 或 None。

    PBEsol（GGA=PS）时目录名用 wf_sol，与 PBE 的 wf/ 分开。
    """
    if gga == "PS" and target == "wf":
        target = "wf_sol"
    src = _structure_of(src_dir)
    if src is None:
        log(f"  [-] {src_dir.name}: 没有 CONTCAR / POSCAR，跳过")
        return None

    cell, _el, _ct, cart = read_poscar_geometry(src)
    if cell is None:
        log(f"  [-] {src_dir.name}: 无法解析结构，跳过")
        return None

    axis_idx, axis_name, max_gap = detect_vacuum_axis(cell, cart)
    tdir = src_dir / target
    tdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, tdir / "POSCAR")

    for name in WF_INHERIT:
        s = src_dir / name
        if s.exists() and s.stat().st_size > 0:
            shutil.copy2(s, tdir / name)

    pot = tdir / "POTCAR"
    if not pot.exists() or pot.stat().st_size == 0:
        try:
            subprocess.run(["vaspkit"], cwd=tdir, input="103\n", text=True,
                           capture_output=True, timeout=180)
        except Exception as exc:
            log(f"  [!] {src_dir.name}: vaspkit 生成 POTCAR 失败: {exc}")

    overrides = {
        "NSW": 0,
        "IBRION": -1,
        "ALGO": _inherited_algo(src_dir),
        "LWAVE": ".FALSE.",
        "LCHARG": ".TRUE.",
        "LVTOT": ".TRUE.",
        "LVHAR": ".TRUE.",
        "LDIPOL": ".TRUE.",
        "IDIPOL": axis_idx + 1,
    }
    # 交换关联泛函：PBEsol 需要 GGA = PS，PBE 显式写 PE（覆盖母版可能残留的 PS）
    if gga in ("PE", "PS"):
        overrides["GGA"] = gga
    grid = get_fft_grid_from_outcar(str(src_dir))
    if grid:
        overrides.update(grid)

    incar = tdir / "INCAR"
    if not incar.exists():
        incar.touch()
    _disable = [
        "ISIF", "EDIFFG", "POTIM", "SPRING", "IMAGES",
        "LCLIMB", "ICHAIN", "IOPT", "MDALGO", "SMASS", "TEBEG", "TEEND",
        # VASP 按前缀读 GGA，GGA_COMPAT 会被当成第二个泛函标签而直接退出
        "GGA_COMPAT",
    ]
    if gga == "PS" or novdw:
        # PBEsol：IVDW(D3) 参数按 PBE 拟合，与 GGA=PS 共存会报 "Only one functional"；
        # novdw：用户明确要求不加色散校正。
        _disable.append("IVDW")
    smart_modify_incar(incar, overrides, to_disable=_disable)
    strip_paren_descriptions(incar)
    # 标注弛豫是否收敛 —— 不收敛也照样算功函数（用 CONTCAR 的几何），只是提示一下
    try:
        st = inspect_calc_dir(src_dir)["state"]
    except Exception:
        st = None
    if st == STATE_OK:
        relax_txt = "弛豫已收敛"
    elif src.name == "CONTCAR":
        relax_txt = "弛豫未收敛（仍用 CONTCAR 的几何算功函数）"
    else:
        relax_txt = "无 CONTCAR，改用 POSCAR（初始结构）"

    log(f"  [√] {src_dir.name}/{target}/  结构={src.name}  "
        f"真空轴={axis_name.upper()}  IDIPOL={axis_idx+1}")
    log(f"        {relax_txt}")
    return tdir


def _wf_done(tdir: Path):
    """wf/ 是否已经算完（有 LOCPOT 且有 E-fermi）。"""
    return (tdir / "LOCPOT").exists() and _read_fermi(tdir / "OUTCAR") is not None


def run_wf_batch_workflow(args=None):
    """wf batch [容器目录] —— 批量装配并提交功函数计算。"""
    args = list(args or [])
    root = Path(".")
    force = False
    no_submit = False
    gga_sel = None
    novdw_sel = None
    for a in args:
        if a == "--force":
            force = True
        elif a == "--no-submit":
            no_submit = True
        elif a.startswith("--gga="):
            gga_sel = a.split("=", 1)[1].upper()
        elif a in ("--novdw", "--no-vdw", "--nod3"):
            novdw_sel = True
        elif a in ("--vdw", "--d3"):
            novdw_sel = False
        elif a == "--no-ask":
            gga_sel = gga_sel or "PE"
            novdw_sel = True if novdw_sel is None else novdw_sel
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" ⚡ VASPFLOW WF BATCH: 批量功函数计算  ➡️  {root.resolve()}")
    print("=" * 92)

    series = _find_series(root, 1)
    if not series:
        print("[-] 没有找到含 CONTCAR/POSCAR 的子目录")
        return 1
    print(f"[*] 发现 {len(series)} 个构型目录")

    # 泛函只问一次，整批统一
    if gga_sel is None:
        gga_sel = ask_gga("PE", interactive=True)
    elif gga_sel not in ("PE", "PS"):
        print(f"[-] --gga 只支持 PE / PS（收到 {gga_sel}）")
        return 1
    print(f"[*] 泛函: GGA = {gga_sel}")

    if novdw_sel is None:
        print("\n[*] 色散校正（IVDW / DFT-D3）——")
        print("      [1] 沿用母版 INCAR 的设置（默认）")
        print("      [2] 关闭色散校正（目录名加 _novdw）")
        novdw_sel = (input("  [?] 选择 (1/2, 回车默认 1): ").strip() or "1") == "2"

    _target = "wf_sol" if gga_sel == "PS" else "wf"
    if _target != "wf":
        print(f"[*] 使用 PBEsol -> 目录名用 {_target}/（与 PBE 的 wf/ 分开）")
    if novdw_sel:
        _target = f"{_target}_novdw"
        print(f"[*] 关闭色散校正 -> 目录名用 {_target}/")
    print()

    made, skipped = [], []
    for d in series:
        tdir = d / _target
        if tdir.exists() and _wf_done(tdir) and not force:
            skipped.append((d, "wf/ 已有 LOCPOT 与 E-fermi"))
            print(f"  [=] {d.name}: 已完成，跳过（--force 可重做）")
            continue
        if tdir.exists() and force:
            try:
                shutil.rmtree(tdir)
            except OSError as exc:
                print(f"  [!] {d.name}: 清理旧 wf/ 失败: {exc}")
        got = setup_one_wf(d, _target, gga=gga_sel, novdw=novdw_sel)
        if got is not None:
            made.append(d)

    n_unconv = 0
    for d in made:
        try:
            if inspect_calc_dir(d)["state"] != STATE_OK:
                n_unconv += 1
        except Exception:
            pass

    print(f"\n[√] 装配完成 {len(made)} 个，跳过 {len(skipped)} 个")
    if n_unconv:
        print(f"    [!] 其中 {n_unconv} 个的母计算**未收敛**，已按其 CONTCAR 的几何照常装功函数")
        print(f"        （功函数只依赖电子结构与几何，不要求弛豫收敛）")

    if no_submit:
        print("[i] 按 --no-submit，不提交作业")
    elif made:
        ans = input(f"\n[?] 是否提交这 {len(made)} 个 wf 作业？(y/n, 回车默认 y): ").strip().lower() or "y"
        if ans == "y":
            submitted = 0
            for d in made:
                scr = d / _target / "vasp_slurm.sh"
                if not scr.exists():
                    print(f"  [!] {d.name}: 缺少 vasp_slurm.sh，跳过")
                    continue
                jid = TaskSubmitter.submit_job(d / _target, "vasp_slurm.sh",
                                                desc=f"WF {d.name}")
                print(f"      {d.name:<14s} -> Job {jid}")
                submitted += 1
            print(f"\n[√] 已提交 {submitted} 个作业")
            print("    算完后运行:  python vaspflow.py wf report " + str(root))
    return 0
