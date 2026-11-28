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
from ..work_function.wf_report import read_locpot as read_grid
from ..work_function.wf import read_poscar_geometry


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
    """向上找最近一个"原子数更少的 CONTCAR"，作为干净基底。

    注意用 resolve() 转成绝对路径：scan_levels 给出的是相对路径（如 d2.00），
    而 Path(".").parent 仍是 Path(".")，会在原地打转。
    """
    cur = Path(calc_dir).resolve().parent
    for _ in range(6):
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


TASK_SURFACE = "surface"
TASK_DOPED = "doped"
TASK_TYPES = {
    "1": (TASK_SURFACE, "表面模型"),
    "2": (TASK_DOPED, "掺杂模型"),
}


def ask_task_type(interactive=True, default=TASK_SURFACE):
    """任务类型：表面模型（基底取上层干净 CONTCAR）还是掺杂模型（基底由整体扣掉分子得到）。"""
    if not interactive:
        return default
    print("\n[*] 差分任务类型 ——")
    print("      [1] 表面模型  基底取上层干净的 CONTCAR，分子按元素计数差切出来")
    print("      [2] 掺杂模型  基底 = 整体去掉分子（同一个掺杂结构，没有干净参考）")
    raw = input("  [?] 选择任务类型 (1/2, 回车默认 1): ").strip()
    if not raw:
        return default
    if raw in TASK_TYPES:
        print(f"      [√] {TASK_TYPES[raw][1]}")
        return TASK_TYPES[raw][0]
    low = raw.lower()
    if low in (TASK_SURFACE, TASK_DOPED):
        return low
    print(f"  [!] 无法识别 {raw}，沿用 {default}")
    return default


def ask_dopants(interactive=True, default=None):
    """掺杂元素，逗号或空格分隔，例如 V / V,Fe。返回元素符号列表（大写规范化）。"""
    if not interactive:
        return list(default or [])
    raw = input("  [?] 掺杂元素（逗号或空格分隔，如 V 或 V,Fe）: ").strip()
    return _parse_elements(raw) or list(default or [])


def _parse_elements(raw):
    out = []
    for tok in (raw or "").replace(",", " ").replace(";", " ").split():
        el = tok.strip()
        if not el:
            continue
        el = el[0].upper() + el[1:].lower() if len(el) > 1 else el.upper()
        if el not in out:
            out.append(el)
    return out


def ask_nmol(interactive=True, default=None, hint=None):
    """吸附分子有几个原子。hint 是自动推断值（整体 − 上层干净基底）。"""
    if not interactive:
        return default
    tip = f"，回车默认 {default}" if default else ""
    msg = f"  [?] 吸附分子有几个原子{tip}"
    if hint is not None:
        msg += f"（按上层 CONTCAR 推断是 {hint}）"
    raw = input(msg + ": ").strip()
    if not raw:
        return default
    try:
        n = int(raw)
        if n > 0:
            return n
    except ValueError:
        pass
    print(f"  [!] 无法解析 {raw}，沿用 {default}")
    return default


def _doped_split(calc_dir: Path, cell, per_atom, cart, nmol, dopants, log=print):
    """掺杂模型：基底 = 整体前 (total-nmol) 个原子，分子 = 最后 nmol 个原子。

    与表面模型的区别只在于基底来源 —— 掺杂体系没有"干净基底"这一算，
    所以直接按总体系几何切分，保证三个结构同晶胞、同原子顺序。
    返回 (slab_el, slab_ct, slab_cart, mol_el, mol_ct, mol_cart) 或 None。
    """
    total = len(per_atom)
    # 与"整体 − 上层干净基底"的推断值对比，不一致就提示（可能是分子原子数填错）
    _anc_path, _anc = _ancestor_slab(calc_dir, total)
    if _anc is not None and nmol:
        hint = total - len(_anc[4])
        if hint != nmol:
            log(f"  [!] {calc_dir.name}: 分子原子数给了 {nmol}，"
                f"但按上层干净 CONTCAR 推断是 {hint}，请确认")
    if nmol is None or nmol <= 0 or nmol >= total:
        log(f"  [-] {calc_dir.name}: 分子原子数不合法（nmol={nmol}，整体 {total}）")
        return None
    n_slab = total - nmol
    slab_per = per_atom[:n_slab]
    mol_per = per_atom[n_slab:]

    # 掺杂元素必须出现在基底里
    present = set(per_atom)
    for el in (dopants or []):
        if el not in present:
            log(f"  [-] {calc_dir.name}: 结构里没有掺杂元素 {el}（现有 {' '.join(sorted(present))}）")
            return None
        if el not in slab_per:
            log(f"  [-] {calc_dir.name}: 掺杂元素 {el} 全落在最后 {nmol} 个原子里，"
                f"分子原子数可能填错了")
            return None

    # 与上层干净基底对比（只做提示，不强制）
    anc_path, anc = _ancestor_slab(calc_dir, total)
    if anc is not None:
        anc_cnt = {}
        for el in _per_atom(anc[2], anc[3]):
            anc_cnt[el] = anc_cnt.get(el, 0) + 1
        cur_cnt = {}
        for el in slab_per:
            cur_cnt[el] = cur_cnt.get(el, 0) + 1
        diff = {el: cur_cnt.get(el, 0) - anc_cnt.get(el, 0)
                for el in set(anc_cnt) | set(cur_cnt)}
        diff = {k: v for k, v in diff.items() if v}
        if diff and dopants:
            log(f"  [i] {calc_dir.name}: 基底相对上层干净 CONTCAR 的成分差 "
                f"{', '.join(f'{k}{v:+d}' for k, v in sorted(diff.items()))}")

    def _group(per):
        order, cnt = [], {}
        for el in per:
            if el not in cnt:
                order.append(el)
                cnt[el] = 0
            cnt[el] += 1
        return order, [cnt[e] for e in order]

    slab_el, slab_ct = _group(slab_per)
    mol_el, mol_ct = _group(mol_per)
    return slab_el, slab_ct, cart[:n_slab], mol_el, mol_ct, cart[n_slab:]


def build_one(calc_dir: Path, submit=True, task=TASK_SURFACE, dopants=None,
              nmol=None, log=print):
    """为一个 d** 目录建 cdd/ 并（可选）提交两个单点计算。返回 cdd 目录或 None。

    task="surface": 基底取上层干净的 CONTCAR，分子按元素计数差切出（原有行为）
    task="doped"  : 基底 = 整体去掉最后 nmol 个原子（掺杂体系没有干净参考），
                    分子 = 最后 nmol 个原子
    """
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

    if task == TASK_DOPED:
        split = _doped_split(calc_dir, cell, per_atom, cart, nmol, dopants, log=log)
        if split is None:
            return None
        slab_el, slab_ct, slab_cart, mol_el, mol_ct, mol_cart = split
        n_slab = len(slab_cart)
        n_mol = len(mol_cart)
    else:
        # 表面模型：基底取最近的、原子数更少的祖先 CONTCAR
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
        mol_el_ct = {}
        for el in mol_per:
            mol_el_ct[el] = mol_el_ct.get(el, 0) + 1
        mol_el = list(mol_el_ct)
        mol_ct = [mol_el_ct[e] for e in mol_el]
        if total - n_slab != len(mol_per):
            log(f"  [-] {calc_dir.name}: 原子顺序与母版不一致（整体 {total}，基底 {n_slab}）")
            return None
        mol_cart = cart[n_slab:]
        n_mol = len(mol_cart)

    cdd = calc_dir / "cdd"
    c1 = cdd / "CONTCAR1"
    c2 = cdd / "CONTCAR2"
    c1.mkdir(parents=True, exist_ok=True)
    c2.mkdir(parents=True, exist_ok=True)

    (c1 / "POSCAR").write_text(
        _poscar_text(cell, slab_el, slab_ct, slab_cart,
                     f"CDD substrate [{task}] ({calc_dir.name})"),
        encoding="utf-8")
    (c2 / "POSCAR").write_text(
        _poscar_text(cell, mol_el, mol_ct, mol_cart,
                     f"CDD molecule [{task}] ({calc_dir.name})"),
        encoding="utf-8")

    # 记录任务类型，方便事后核对
    (cdd / "CDD_INFO.txt").write_text(
        f"task     = {task}\n"
        f"dopants  = {' '.join(dopants or []) or '(none)'}\n"
        f"n_total  = {total}\n"
        f"n_slab   = {n_slab}  ({' '.join(f'{e}{c}' for e, c in zip(slab_el, slab_ct))})\n"
        f"n_molecule = {n_mol}  ({' '.join(f'{e}{c}' for e, c in zip(mol_el, mol_ct))})\n",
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

    extra = f"  掺杂 {' '.join(dopants)}" if (task == TASK_DOPED and dopants) else ""
    log(f"  [√] {calc_dir.name}/cdd/  基底 {n_slab} 原子 + 分子 {n_mol} 原子"
        f"{'  [' + task + ']' if task == TASK_DOPED else ''}{extra}")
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
    """cdd batch [容器] [--depth=N] [--diff] [--list] [--no-submit] [--wait]

    阶段一（不带 --diff）：先选任务类型，再按层级建 cdd/CONTCAR1、cdd/CONTCAR2 并提交单点。
      --task=surface  表面模型：基底取上层干净 CONTCAR，分子按元素计数差切出
      --task=doped    掺杂模型：基底 = 整体去掉最后 nmol 个原子（--dopant=V --nmol=3）
    阶段二（--diff）：每个结构的两份 CHGCAR 都齐了就做差（整体 − CONTCAR1 − CONTCAR2）；
      --wait 时轮询直到全部完成。
    """
    from ui import TaskSubmitter  # noqa: F401

    args = list(args or [])
    root = Path(".")
    depth_sel = None
    do_diff = False
    list_only = False
    submit = True
    wait = False
    task_sel = None
    dopant_sel = None
    nmol_sel = None
    for a in args:
        if a in ("batch", "all"):
            continue
        if a in ("--wait", "--watch"):
            wait = True
        elif a.startswith("--depth="):
            depth_sel = int(a.split("=", 1)[1])
        elif a in ("--diff", "--difference"):
            do_diff = True
        elif a in ("--list", "-l"):
            list_only = True
        elif a == "--no-submit":
            submit = False
        elif a.startswith("--task="):
            raw = a.split("=", 1)[1].strip().lower()
            task_sel = TASK_TYPES.get(raw, (raw, raw))[0]
        elif a in ("--doped", "--dope"):
            task_sel = TASK_DOPED
        elif a == "--surface":
            task_sel = TASK_SURFACE
        elif a.startswith("--dopant="):
            dopant_sel = _parse_elements(a.split("=", 1)[1])
        elif a.startswith("--nmol="):
            nmol_sel = int(a.split("=", 1)[1])
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 🧬 VASPFLOW CDD: 三分量电荷密度差分  ➡️  {root.resolve()}")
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
        depth_sel = levels[0][0]
        print(f"\n[*] 自动使用最浅层 depth {depth_sel}")
    chosen = next((l for l in levels if l[0] == depth_sel), None)
    if chosen is None:
        print(f"[-] depth {depth_sel} 不存在。可选的: {[l[0] for l in levels]}")
        return 1
    dirs = chosen[1]
    print(f"[*] 使用 depth {depth_sel}：{len(dirs)} 个目录")

    # ---------- 阶段二：差分 ----------
    if do_diff:
        return _diff_loop(dirs, wait=wait)

    # ---------- 阶段一：建目录 + 提交 ----------
    # 先选任务类型：表面模型 / 掺杂模型
    if task_sel is None:
        task_sel = ask_task_type(interactive=True)
    if task_sel not in (TASK_SURFACE, TASK_DOPED):
        print(f"[-] 不支持的任务类型 {task_sel}（只认 {TASK_SURFACE} / {TASK_DOPED}）")
        return 1

    if task_sel == TASK_DOPED:
        if not dopant_sel:
            dopant_sel = ask_dopants(interactive=True)
        if not dopant_sel:
            print("[-] 掺杂模型必须指定掺杂元素（如 --dopant=V 或交互输入）")
            return 1
        # 分子原子数：先用第一个目录推断一个默认值
        hint = None
        try:
            first = dirs[0]
            g = _read_poscar_full(first / "CONTCAR")
            if g is not None:
                _anc_path, anc = _ancestor_slab(first, len(g[4]))
                if anc is not None:
                    hint = len(g[4]) - len(anc[4])
        except Exception:
            pass
        if nmol_sel is None:
            nmol_sel = ask_nmol(interactive=True, default=hint or 3, hint=hint)
        print(f"[*] 掺杂模型：元素 {' '.join(dopant_sel)}，分子 {nmol_sel} 原子")
    else:
        print("[*] 表面模型：基底取上层干净 CONTCAR，分子按元素计数差切出")

    built = []
    for d in dirs:
        got = build_one(d, submit=submit, task=task_sel,
                        dopants=dopant_sel, nmol=nmol_sel)
        if got is not None:
            built.append(got)
    print(f"\n[√] 准备了 {len(built)} 个 cdd 目录")

    if built and submit:
        ans = input("\n  [?] 是否启动后台监视，每个结构的两份 CHGCAR 算完就自动做差分？"
                    "(y/n, 回车默认 y): ").strip().lower() or "y"
        if ans == "y":
            _spawn_watcher(depth_sel)
        else:
            print("    作业算完后手动执行：")
            print(f"        python vaspflow.py cdd batch --diff --depth={depth_sel} --wait")
    elif built:
        print("    （--no-submit：未提交。算完后执行："
              f"python vaspflow.py cdd batch --diff --depth={depth_sel} --wait）")
    print("=" * 92)
    return 0 if built else 1


def _diff_loop(dirs, wait=False, interval=60):
    """对每个目录做差分；--wait 时轮询未完成的（每 interval 秒）。"""
    import time

    pending = list(dirs)
    done, failed = [], {}
    round_no = 0
    while True:
        round_no += 1
        print(f"\n[*] 第 {round_no} 轮差分：待处理 {len(pending)} 个")
        still = []
        for d in pending:
            status, dmax = diff_one(d, log=lambda *a, **k: None)
            if status.startswith("ok"):
                print(f"  [√] {d.name}/cdd/CHGCAR   {status}  最大 |Δρ| = {dmax:.4e} e/Å³")
                done.append(d.name)
            else:
                failed[d.name] = status
                still.append(d)
                print(f"  [·] {d.name}: {status}")
        pending = still
        if not pending or not wait:
            break
        print(f"      还有 {len(pending)} 个未完成，{interval} 秒后重试（Ctrl-C 退出）")
        try:
            time.sleep(interval)
        except KeyboardInterrupt:
            print("\n  已中断")
            break

    print(f"\n  完成 {len(done)} / {len(dirs)}")
    if pending:
        print(f"  未完成 {len(pending)} 个：")
        for d in pending[:10]:
            print(f"      {d.name}: {failed.get(d.name, '')}")
    print("=" * 92)
    return 0 if not pending else 1


def _spawn_watcher(depth_sel):
    """后台启动 cdd batch --diff --wait，日志写到 cdd_watch.log。"""
    import subprocess as sp
    import sys as _sys

    log_dir = Path(".")
    log = log_dir / "cdd_watch.log"
    cmd = [_sys.executable, str(Path(_sys.argv[0]).resolve()), "cdd", "batch",
           "--diff", "--wait", f"--depth={depth_sel}"]
    try:
        f = open(log, "a", encoding="utf-8")
        f.write(f"\n=== {__import__('time').strftime('%Y-%m-%d %H:%M:%S')} start watcher ===\n")
        f.flush()
        sp.Popen(cmd, cwd=str(log_dir), stdout=f, stderr=sp.STDOUT,
                 start_new_session=True)
        print(f"  [√] 后台监视已启动（{cmd[0]} cdd batch --diff --wait --depth={depth_sel}）")
        print(f"      日志: {log.resolve()}")
        print(f"      查看进度: tail -f {log.name}")
    except Exception as exc:
        print(f"  [!] 启动后台监视失败: {exc}")
        print(f"      可手动执行: python vaspflow.py cdd batch --diff --wait --depth={depth_sel}")
