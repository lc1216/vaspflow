# -*- coding: utf-8 -*-
"""cdd3 —— 三分量电荷密度差分（基底 + 分子 + 整体）。

对每个 d** 目录：

    d2.00/
    ├── CONTCAR            弛豫后的整体结构（基底 + 分子）
    ├── POSCAR / CHGCAR    整体（复用已有 CHGCAR）
    └── cdd/
        ├── CONTCAR1/      基底部分
        │   ├── POSCAR     从上层母版 CONTCAR 取干净基底（同一晶胞）
        │   ├── INCAR KPOINTS POTCAR vasp_slurm.sh
        │   └── CHGCAR     （算完）
        ├── CONTCAR2/      分子部分
        │   ├── POSCAR     只保留分子原子，晶胞与整体完全相同
        │   └── CHGCAR     （算完）
        └── CHGCAR         = 整体 − CONTCAR1 − CONTCAR2

关键约束：三个 POSCAR 必须**同晶胞、同原子顺序**，且 INCAR 的 ENCUT/PREC/NGXF
完全一致，否则 FFT 网格对不上、没法逐点相减。脚本会检查网格并给出明确报错。

用法
    cdd3 [容器]            建目录 + 写输入 + 提交两个单点计算
    cdd3 [容器] --diff     两份 CHGCAR 都算完后做差值
    cdd3 [容器] --list     只看有哪些层级
"""
import csv
import shutil
import subprocess
from pathlib import Path

import numpy as np

from core import smart_modify_incar
from .work_function.wf_report import read_locpot as read_grid
from .work_function.wf import read_poscar_geometry


def _poscar_text(cell, elements, counts, cart, comment="CDD part"):
    """写一个 POSCAR（分数坐标、Cartesian 或 Direct 都行，这里用 Direct）。"""
    cell = np.asarray(cell, dtype=float)
    frac = np.asarray(cart, dtype=float) @ np.linalg.inv(cell)
    lines = [comment, "1.0"]
    for row in cell:
        lines.append("  " + "  ".join(f"{v:.10f}" for v in row))
    lines.append("  " + "  ".join(elements))
    lines.append("  " + "  ".join(str(int(c)) for c in counts))
    lines.append("Direct")
    for f in frac:
        lines.append("  " + "  ".join(f"{v:.10f}" for v in (f % 1.0)))
    return "\n".join(lines) + "\n"


def _read_poscar_full(path: Path):
    """返回 (comment, cell, elements, counts, cart)。"""
    cell, elements, counts, cart = read_poscar_geometry(path)
    if cell is None or cart is None:
        return None
    comment = path.read_text(encoding="utf-8", errors="ignore").splitlines()[0]
    return comment, np.asarray(cell, dtype=float), list(elements), [int(c) for c in counts], np.asarray(cart, dtype=float)


def _per_atom(elements, counts):
    out = []
    for el, c in zip(elements, counts):
        out.extend([el] * int(c))
    return out


def _ancestor_slab(calc_dir: Path, n_atoms_total: int):
    """向上找最近一个"原子数更少的 CONTCAR"，作为干净基底。"""
    cur = calc_dir.parent
    for _ in range(5):
        for name in ("CONTCAR", "POSCAR"):
            p = cur / name
            if not p.exists() or p.stat().st_size == 0:
                continue
            got = _read_poscar_full(p)
            if got is None:
                continue
            if len(got[4]) < n_atoms_total:
                return p, got
        if cur.parent == cur:
            break
        cur = cur.parent
    return None, None


def build_one(calc_dir: Path, submit=True, log=print):
    """为一个 d** 目录建 cdd/ 并（可选）提交两个单点计算。返回 cdd 目录或 None。"""
    from ui import TaskSubmitter

    src_contcar = calc_dir / "CONTCAR"
    if not src_contcar.exists() or src_contcar.stat().st_size == 0:
        log(f"  [-] {calc_dir.name}: 没有 CONTCAR")
        return None
    got = _read_poscar_full(calc_dir / ("CONTCAR" if src_contcar.exists() else "POSCAR"))
    if got is None:
        log(f"  [-] {calc_dir.name}: 结构解析失败")
        return None
    _cmt, cell, elements, counts, cart = got
    per_atom = _per_atom(elements, counts)
    total = len(per_atom)

    # 基底：最近的、原子数更少的祖先 CONTCAR
    slab_path, slab = _ancestor_slab(calc_dir, total)
    if slab is None:
        log(f"  [-] {calc_dir.name}: 找不到干净基底（上层没有原子数更少的 CONTCAR）")
        return None
    _c2, slab_cell, slab_el, slab_ct, slab_cart = slab
    if not np.allclose(np.asarray(slab_cell), cell, atol=1e-4):
        log(f"  [-] {calc_dir.name}: 基底晶胞与整体不一致，无法相减")
        return None
    n_slab = len(slab_cart)

    # 分子：整体里"多出来"的那些原子（按元素计数差）
    slab_per = _per_atom(slab_el, slab_ct)
    mol_el_ct = {}
    remain = {}
    for el in slab_per:
        remain[el] = remain.get(el, 0) + 1
    mol_per = []
    for el in per_atom:
        if remain.get(el, 0) > 0:
            remain[el] -= 1
        else:
            mol_per.append(el)
    if not mol_per:
        log(f"  [-] {calc_dir.name}: 整体与基底原子数相同，没有分子")
        return None
    for el in mol_per:
        mol_el_ct[el] = mol_el_ct.get(el, 0) + 1
    mol_el = list(mol_el_ct)
    mol_ct = [mol_el_ct[e] for e in mol_el]
    # 分子几何：整体里属于分子的那部分（按"基底先、分子后"的顺序假定）
    mol_cart = cart[n_slab:] if len(cart) - n_slab == len(mol_per) else None
    if mol_cart is None or len(mol_cart) != len(mol_per):
        log(f"  [-] {calc_dir.name}: 原子顺序与母版不一致（整体 {total}，基底 {n_slab}）")
        return None

    cdd = calc_dir / "cdd"
    c1 = cdd / "CONTCAR1"
    c2 = cdd / "CONTCAR2"
    c1.mkdir(parents=True, exist_ok=True)
    c2.mkdir(parents=True, exist_ok=True)

    (c1 / "POSCAR").write_text(
        _poscar_text(cell, slab_el, slab_ct, slab_cart, f"CDD substrate ({calc_dir.name})"),
        encoding="utf-8")
    (c2 / "POSCAR").write_text(
        _poscar_text(cell, mol_el, mol_ct, mol_cart, f"CDD molecule ({calc_dir.name})"),
        encoding="utf-8")

    # 继承母版 INCAR/KPOINTS/脚本，注入静态单点参数
    parent_incar = calc_dir / "INCAR"
    for tdir, tag in ((c1, "substrate"), (c2, "molecule")):
        if parent_incar.exists():
            shutil.copy2(parent_incar, tdir / "INCAR")
        else:
            (tdir / "INCAR").touch()
        for name in ("KPOINTS", "vasp_slurm.sh"):
            src = calc_dir / name
            if src.exists() and src.stat().st_size > 0:
                shutil.copy2(src, tdir / name)
        overrides = {
            "NSW": 0, "IBRION": -1, "LCHARG": ".TRUE.", "LWAVE": ".FALSE.",
            "ISMEAR": 0, "SIGMA": 0.05,
            "ISTART": 0, "ICHARG": 2,
        }
        smart_modify_incar(tdir / "INCAR", overrides,
                           to_disable=["ISIF", "EDIFFG", "POTIM", "LDIPOL", "IDIPOL"])
        try:
            subprocess.run(["vaspkit"], cwd=tdir, input="103\n", text=True,
                           capture_output=True, timeout=180)
        except Exception as exc:
            log(f"  [!] {tag}: vaspkit 生成 POTCAR 失败: {exc}")
        if submit and (tdir / "vasp_slurm.sh").exists():
            TaskSubmitter.submit_job(tdir, "vasp_slurm.sh", desc=f"CDD {tag} {calc_dir.name}")

    log(f"  [√] {calc_dir.name}/cdd/  基底 {n_slab} 原子 + 分子 {len(mol_per)} 原子")
    return cdd


def diff_one(calc_dir: Path, out_name="CHGCAR", log=print):
    """做三分量差分，写 cdd/CHGCAR。返回 (状态, 最大 |Δρ|)。"""
    cdd = calc_dir / "cdd"
    paths = {
        "total": calc_dir / "CHGCAR",
        "substrate": cdd / "CONTCAR1" / "CHGCAR",
        "molecule": cdd / "CONTCAR2" / "CHGCAR",
    }
    for tag, p in paths.items():
        if not p.exists() or p.stat().st_size == 0:
            return f"缺少 {tag} 的 CHGCAR", None
    grids, data, vols = {}, {}, {}
    for tag, p in paths.items():
        parsed = read_grid(p)
        if parsed is None:
            return f"{tag} 的 CHGCAR 解析失败", None
        g, d, cell = parsed
        grids[tag] = g
        data[tag] = d
        vols[tag] = abs(float(np.linalg.det(cell)))
    if len(set(grids.values())) != 1:
        return f"三个 CHGCAR 的 FFT 网格不一致 {grids}", None
    nx, ny, nz = grids["total"]
    n = nx * ny * nz
    for tag in data:
        if data[tag].size < n:
            return f"{tag} 的 CHGCAR 数据不完整", None
    d_tot = data["total"][:n] / vols["total"]
    d_sub = data["substrate"][:n] / vols["substrate"]
    d_mol = data["molecule"][:n] / vols["molecule"]
    delta = d_tot - d_sub - d_mol

    # 写 cdd/CHGCAR（格式与 CHGCAR 一致：POSCAR 头 + 自旋标记 + 网格 + 数据）
    pos = cdd / "POSCAR"
    if not pos.exists():
        src = calc_dir / "CONTCAR"
        if src.exists():
            shutil.copy2(src, pos)
    header = pos.read_text(encoding="utf-8", errors="ignore").rstrip().splitlines()
    vol = vols["total"]
    values = delta * vol          # 与 VASP 的 rho*V 约定一致
    out = cdd / out_name
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n")
        f.write("1\n")
        f.write(f"  {nx}  {ny}  {nz}\n")
        chunk = 6
        for i in range(0, len(values), chunk):
            f.write(" ".join(f"{v:.8e}" for v in values[i:i + chunk]) + "\n")

    # 积分应为 ~0（电荷守恒的自检）
    dv = vol / n
    integral = float(delta.sum() * dv)
    return f"ok  积分 {integral:+.4f} e", float(np.abs(delta).max())


def scan_levels(root: Path, name="CONTCAR", max_depth=6):
    levels = {}
    base = len(root.parts)
    for pth in root.rglob(name):
        if not pth.is_file():
            continue
        d = pth.parent
        depth = len(d.parts) - base
        if depth > max_depth or depth == 0:
            continue
        levels.setdefault(depth, set()).add(d)
    return [(k, sorted(v)) for k, v in sorted(levels.items())]


def run_cdd3_workflow(args=None):
    """cdd3 [容器] [--depth=N] [--diff] [--list] [--no-submit]"""
    from ui import TaskSubmitter  # noqa: F401

    args = list(args or [])
    root = Path(".")
    depth_sel = None
    do_diff = False
    list_only = False
    submit = True
    for a in args:
        if a.startswith("--depth="):
            depth_sel = int(a.split("=", 1)[1])
        elif a in ("--diff", "--difference"):
            do_diff = True
        elif a in ("--list", "-l"):
            list_only = True
        elif a == "--no-submit":
            submit = False
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 🧬 VASPFLOW CDD3: 三分量电荷密度差分  ➡️  {root.resolve()}")
    print("=" * 92)

    levels = scan_levels(root, "CONTCAR")
    if not levels:
        print("[-] 没有找到任何含 CONTCAR 的目录")
        return 1
    print(f"[*] 发现 {len(levels)} 个含 CONTCAR 的层级：")
    for depth, ds in levels:
        sample = ", ".join(str(x.relative_to(root)) for x in ds[:2])
        if len(ds) > 2:
            sample += f", … 共 {len(ds)} 个"
        print(f"      depth {depth:<2d}  {len(ds):>3d} 个目录   {sample}")
    if list_only:
        print("=" * 92)
        return 0

    if depth_sel is None:
        raw = input(f"\n  [?] 处理哪一层（depth，回车默认 {levels[0][0]}）: ").strip() or str(levels[0][0])
        depth_sel = int(raw) if raw.isdigit() else levels[0][0]
    chosen = next((l for l in levels if l[0] == depth_sel), None)
    if chosen is None:
        print(f"[-] depth {depth_sel} 不存在")
        return 1
    dirs = chosen[1]
    print(f"\n[*] 使用 depth {depth_sel}：{len(dirs)} 个目录")

    if do_diff:
        print("\n[*] 差分模式：读取三份 CHGCAR 并相减")
        ok, bad = 0, []
        for d in dirs:
            status, dmax = diff_one(d)
            if status.startswith("ok"):
                print(f"  [√] {d.name}/cdd/CHGCAR   {status}  最大 |Δρ| = {dmax:.4e} e/Å³")
                ok += 1
            else:
                print(f"  [!] {d.name}: {status}")
                bad.append((d.name, status))
        print(f"\n  成功 {ok} / {len(dirs)}")
        print("=" * 92)
        return 0 if ok == len(dirs) else 1

    built = []
    for d in dirs:
        got = build_one(d, submit=submit)
        if got is not None:
            built.append(got)
    print(f"\n[√] 准备了 {len(built)} 个 cdd 目录")
    if submit and built:
        print("    作业提交后，等 CONTCAR1/CONTCAR2 的 CHGCAR 生成，再执行：")
        print(f"        python vaspflow.py cdd3 --depth={depth_sel} --diff")
    print("=" * 92)
    return 0 if built else 1
