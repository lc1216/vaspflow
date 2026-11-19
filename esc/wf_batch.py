# -*- coding: utf-8 -*-
"""wf batch / wf report —— 对一系列表面模型目录批量做功函数计算并汇总报表。

wf batch  [容器目录]   为每个子目录装配 wf/（CONTCAR→POSCAR + 继承 INCAR/KPOINTS/
                       POTCAR/vasp_slurm.sh + LVHAR/LVTOT/NSW=0/IBRION=-1 + 偶极修正）
                       并批量提交
wf report [容器目录]   扫描各子目录的 wf/，算 E_vacuum（LOCPOT 平面平均的平台值）
                       与 E_Fermi（OUTCAR），输出 功函数 = E_vac - E_Fermi，
                       在容器目录生成 wf_report.csv 与 wf_report.md
"""
import re
import shutil
import subprocess
import tarfile
import sys
from pathlib import Path

import numpy as np

from core import get_fft_grid_from_outcar, smart_modify_incar
from .wf import read_poscar_geometry, detect_vacuum_axis
# 注意：这里必须用绝对导入 —— esc 是顶层包，`..conv` 会越界
from conv.status import inspect_dir as inspect_calc_dir, STATE_OK
from ui import TaskSubmitter

WF_INHERIT = ["INCAR", "POTCAR", "KPOINTS", "vasp_slurm.sh", "CHGCAR"]


def _structure_of(d: Path):
    """优先 CONTCAR，其次 POSCAR。**不要求弛豫收敛** —— 只要 CONTCAR 存在就用它。"""
    for name in ("CONTCAR", "POSCAR"):
        p = d / name
        if p.exists() and p.stat().st_size > 0:
            return p
    return None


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


def setup_one_wf(src_dir: Path, target: str = "wf", log=print):
    """在 src_dir 下装配 target/ 目录，返回 target_dir 或 None。"""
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
    grid = get_fft_grid_from_outcar(str(src_dir))
    if grid:
        overrides.update(grid)

    incar = tdir / "INCAR"
    if not incar.exists():
        incar.touch()
    smart_modify_incar(incar, overrides, to_disable=[
        "ISIF", "EDIFFG", "POTIM", "SPRING", "IMAGES",
        "LCLIMB", "ICHAIN", "IOPT", "MDALGO", "SMASS", "TEBEG", "TEEND",
    ])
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


def _find_series(root: Path, depth=1):
    """收集含 CONTCAR/POSCAR 的子目录。"""
    out = []
    try:
        subs = sorted([p for p in root.iterdir() if p.is_dir()])
    except OSError:
        return out
    for d in subs:
        if d.name.startswith(".") or d.name in ("wf", "dos", "elf", "bader", "parchg"):
            continue
        if _structure_of(d) is not None:
            out.append(d)
        elif depth > 1:
            for dd in d.iterdir():
                if dd.is_dir() and _structure_of(dd) is not None:
                    out.append(dd)
    return out


def _wf_done(tdir: Path):
    """wf/ 是否已经算完（有 LOCPOT 且有 E-fermi）。"""
    return (tdir / "LOCPOT").exists() and _read_fermi(tdir / "OUTCAR") is not None


def _read_fermi(outcar: Path):
    if not outcar.exists():
        return None
    try:
        txt = outcar.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    m = re.findall(r"E-fermi\s*:\s*(-?[\d\.]+)", txt)
    return float(m[-1]) if m else None


def read_locpot(locpot: Path):
    """解析 LOCPOT，返回 (grid, data_1d, cell)。只取第一个数据集（自旋极化时有两个）。"""
    try:
        lines = locpot.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None
    if len(lines) < 9:
        return None
    try:
        scale = float(lines[1])
        cell = np.array([[float(x) for x in lines[i].split()[:3]] for i in (2, 3, 4)]) * scale
    except (ValueError, IndexError):
        return None

    idx = 5
    parts = lines[idx].split()
    if parts and parts[0].isalpha():
        counts = [int(x) for x in lines[idx + 1].split()]
        idx += 2
    else:
        counts = [int(x) for x in parts]
        idx += 1
    natoms = sum(counts)
    if lines[idx].strip()[:1].isalpha():
        idx += 1
    idx += 1 + natoms                    # 坐标类型行 + 原子坐标
    if idx < len(lines) and re.fullmatch(r"\s*\d+\s*", lines[idx] or ""):
        idx += 1                         # 自旋分量行（"1"）

    while idx < len(lines) and not re.fullmatch(r"\s*\d+\s+\d+\s+\d+\s*", lines[idx]):
        idx += 1
    if idx >= len(lines):
        return None
    nx, ny, nz = (int(x) for x in lines[idx].split()[:3])
    idx += 1

    tokens = " ".join(lines[idx:]).split()
    need = nx * ny * nz
    try:
        data = np.array(tokens[:need], dtype=float)
    except ValueError:
        return None
    if data.size < need:
        return None
    return (nx, ny, nz), data, cell


def vacuum_level(tdir: Path, axis_idx=2):
    """从 LOCPOT 提取真空能级（平面平均在真空中段的平台值）。"""
    loc = tdir / "LOCPOT"
    parsed = read_locpot(loc)
    if parsed is None:
        return None, "LOCPOT 读取失败"
    (nx, ny, nz), data, cell = parsed
    vol = data.reshape(nz, ny, nx)       # VASP 写入顺序：x 最快，其次 y，最后 z
    if axis_idx == 2:
        prof = vol.mean(axis=(1, 2)); length = nz
    elif axis_idx == 1:
        prof = vol.mean(axis=(0, 2)); length = ny
    else:
        prof = vol.mean(axis=(0, 1)); length = nx

    pos = tdir / "POSCAR"
    cell2, _el, _ct, cart = read_poscar_geometry(pos)
    if cart is None or cell2 is None:
        return None, "POSCAR 读取失败"
    zmax = float(cart[:, axis_idx].max())
    L = float(np.linalg.norm(cell2[axis_idx]))
    # 真空区间在原子最高点之上；取其上 20%~80% 作为平台
    lo = min(max(zmax + 0.15 * (L - zmax), 0.0), L)
    hi = L
    if hi - lo < 1.0:
        return None, f"真空区太薄（{hi-lo:.2f} Å）"
    a = int(np.floor(lo / L * length))
    b = int(np.ceil(hi / L * length))
    a = max(0, min(a, length - 2)); b = max(a + 1, min(b, length))
    seg = prof[a:b]
    q1, q3 = int(len(seg) * 0.2), max(int(len(seg) * 0.8), 1)
    plat = seg[q1:q3] if len(seg[q1:q3]) > 0 else seg
    return float(plat.mean()), f"平台 {a}-{b} of {length}"


def run_wf_batch_workflow(args=None):
    """wf batch [容器目录] —— 批量装配并提交功函数计算。"""
    args = list(args or [])
    root = Path(".")
    force = False
    no_submit = False
    for a in args:
        if a == "--force":
            force = True
        elif a == "--no-submit":
            no_submit = True
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" ⚡ VASPFLOW WF BATCH: 批量功函数计算  ➡️  {root.resolve()}")
    print("=" * 92)

    series = _find_series(root, 1)
    if not series:
        print("[-] 没有找到含 CONTCAR/POSCAR 的子目录")
        return 1
    print(f"[*] 发现 {len(series)} 个构型目录\n")

    made, skipped = [], []
    for d in series:
        tdir = d / "wf"
        if tdir.exists() and _wf_done(tdir) and not force:
            skipped.append((d, "wf/ 已有 LOCPOT 与 E-fermi"))
            print(f"  [=] {d.name}: 已完成，跳过（--force 可重做）")
            continue
        if tdir.exists() and force:
            try:
                shutil.rmtree(tdir)
            except OSError as exc:
                print(f"  [!] {d.name}: 清理旧 wf/ 失败: {exc}")
        got = setup_one_wf(d, "wf")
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
                scr = d / "wf" / "vasp_slurm.sh"
                if not scr.exists():
                    print(f"  [!] {d.name}: 缺少 vasp_slurm.sh，跳过")
                    continue
                jid = TaskSubmitter.submit_job(d / "wf", "vasp_slurm.sh",
                                                desc=f"WF {d.name}")
                print(f"      {d.name:<14s} -> Job {jid}")
                submitted += 1
            print(f"\n[√] 已提交 {submitted} 个作业")
            print("    算完后运行:  python vaspflow.py wf report " + str(root))
    return 0


def archive_locpots(root: Path, series, out_name="LOCPOTs.tar.gz", log=print):
    """把各子目录 wf/LOCPOT 打包到容器目录下的 out_name。

    只打包不删除 —— 各 wf/LOCPOT 原文件保留。返回 (路径, 文件数, 原始字节数) 或 None。
    """
    targets = []
    for d in series:
        p = d / "wf" / "LOCPOT"
        if p.exists() and p.stat().st_size > 0:
            targets.append((p, f"{d.name}/wf/LOCPOT"))
    if not targets:
        log("  [!] 没有可归档的 LOCPOT")
        return None

    total = sum(p.stat().st_size for p, _ in targets)
    out = root / out_name
    try:
        with tarfile.open(out, "w:gz") as tf:
            for p, arc in targets:
                tf.add(p, arcname=arc)
    except OSError as exc:
        log(f"  [!] 归档失败: {exc}")
        return None
    log(f"  [√] LOCPOT 归档: {out}")
    log(f"      {len(targets)} 个文件，原始 {total/2**20:.0f} MB → "
        f"压缩后 {out.stat().st_size/2**20:.0f} MB（原文件保留）")
    return out, len(targets), total


def run_wf_report_workflow(args=None):
    """wf report [容器目录] —— 汇总各子目录 wf/ 的功函数，生成报表。"""
    args = list(args or [])
    root = Path(".")
    do_archive = True
    for a in args:
        if a in ("--no-archive", "--no-pack"):
            do_archive = False
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 📊 VASPFLOW WF REPORT: 功函数汇总  ➡️  {root.resolve()}")
    print("=" * 92)

    series = _find_series(root, 1)
    if not series:
        print("[-] 没有找到含 CONTCAR/POSCAR 的子目录")
        return 1

    rows = []
    for d in series:
        tdir = d / "wf"
        if not tdir.exists():
            rows.append((d.name, None, None, None, "未做 wf 计算"))
            continue
        e_fermi = _read_fermi(tdir / "OUTCAR")
        if e_fermi is None:
            rows.append((d.name, None, None, None, "wf 未算完（无 E-fermi）"))
            continue
        # 真空轴：从 wf/POSCAR 重新检测
        cell, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
        axis_idx = 2
        if cell is not None and cart is not None:
            axis_idx, _name, _gap = detect_vacuum_axis(cell, cart)
        e_vac, note = vacuum_level(tdir, axis_idx)
        # 标注母计算是否收敛（不收敛也照常出功函数，只是备注里写明）
        try:
            if inspect_calc_dir(d)["state"] != STATE_OK:
                note = "弛豫未收敛；" + note
        except Exception:
            pass
        if e_vac is None:
            rows.append((d.name, e_fermi, None, None, note))
            continue
        rows.append((d.name, e_fermi, e_vac, e_vac - e_fermi, note))

    ok = [r for r in rows if r[3] is not None]
    print(f"\n  构型              E_Fermi(eV)   E_vac(eV)    功函数(eV)   备注")
    print(f"  {'-'*16} {'-'*12} {'-'*11} {'-'*11}  {'-'*24}")
    for name, ef, ev, wf_, note in rows:
        f1 = f"{ef:>12.4f}" if ef is not None else f"{'-':>12}"
        f2 = f"{ev:>11.4f}" if ev is not None else f"{'-':>11}"
        f3 = f"{wf_:>11.4f}" if wf_ is not None else f"{'-':>11}"
        print(f"  {name:<16} {f1} {f2} {f3}  {note}")

    print(f"\n  成功 {len(ok)}/{len(rows)}")
    if ok:
        vals = [r[3] for r in ok]
        print(f"  功函数区间: {min(vals):.3f} ~ {max(vals):.3f} eV   "
              f"平均 {sum(vals)/len(vals):.3f} eV")

    # 输出报表
    csv_path = root / "wf_report.csv"
    with open(csv_path, "w", encoding="utf-8") as f:
        f.write("config,E_fermi_eV,E_vac_eV,work_function_eV,note\n")
        for name, ef, ev, wf_, note in rows:
            f.write(f"{name},"
                    f"{'' if ef is None else f'{ef:.6f}'},"
                    f"{'' if ev is None else f'{ev:.6f}'},"
                    f"{'' if wf_ is None else f'{wf_:.6f}'},"
                    f"{note}\n")
    print(f"\n[√] CSV 报表: {csv_path}")

    md_path = root / "wf_report.md"
    with open(md_path, "w", encoding="utf-8") as f:
        f.write("# 表面功函数汇总\n\n")
        f.write(f"- 目录: `{root.resolve()}`\n")
        f.write(f"- 成功: {len(ok)}/{len(rows)}\n")
        if ok:
            vals = [r[3] for r in ok]
            f.write(f"- 区间: {min(vals):.3f} ~ {max(vals):.3f} eV，"
                    f"平均 {sum(vals)/len(vals):.3f} eV\n\n")
        f.write("| 构型 | E_Fermi (eV) | E_vacuum (eV) | 功函数 (eV) | 备注 |\n")
        f.write("|---|---|---|---|---|\n")
        for name, ef, ev, wf_, note in rows:
            f.write(f"| {name} | "
                    f"{'' if ef is None else f'{ef:.4f}'} | "
                    f"{'' if ev is None else f'{ev:.4f}'} | "
                    f"{'' if wf_ is None else f'{wf_:.4f}'} | {note} |\n")
    print(f"[√] Markdown 报表: {md_path}")

    # 把所有 wf/LOCPOT 打包到与报表同级的压缩包（只打包，不删除原文件）
    if do_archive:
        res = archive_locpots(root, series)
        if res is not None:
            out, cnt, total = res
            with open(md_path, "a", encoding="utf-8") as f:
                f.write(f"\n- LOCPOT 归档: `{out.name}`（{cnt} 个，压缩前 {total/2**20:.0f} MB）\n")
    else:
        print("  [i] 按 --no-archive，跳过 LOCPOT 归档")

    print("=" * 92)
    return 0 if len(ok) == len(rows) else 1
