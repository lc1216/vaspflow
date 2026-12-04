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
import os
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
TASK_MOLECULE = "molecule"    # 分子识别：按化学式找出结构里所有该分子
TASK_SITEREF = "siteref"      # 掺位点比对：当前(未掺杂) ↔ 指定掺杂目录
TASK_TYPES = {
    "1": (TASK_SURFACE, "表面模型"),
    "2": (TASK_DOPED, "掺杂模型"),
    "3": (TASK_MOLECULE, "分子识别"),
}


def ask_task_type(interactive=True, default=TASK_SURFACE):
    """任务类型：表面模型（基底取上层干净 CONTCAR）还是掺杂模型（基底由整体扣掉分子得到）。"""
    if not interactive:
        return default
    print("\n[*] 差分任务类型 ——")
    print("      [1] 表面模型  基底取上层干净的 CONTCAR，分子按元素计数差切出来")
    print("      [2] 掺杂模型  你选一个元素：CONTCAR2 = 该元素本身，CONTCAR1 = 其余原子（需重算两个单点）")
    print("      [3] 分子识别  输入化学式（如 H2O），CONTCAR2 = 所有该分子，CONTCAR1 = 其余骨架")
    raw = input("  [?] 选择任务类型 (1/2/3, 回车默认 1): ").strip()
    if not raw:
        return default
    if raw in TASK_TYPES:
        print(f"      [√] {TASK_TYPES[raw][1]}")
        return TASK_TYPES[raw][0]
    low = raw.lower()
    if low in (TASK_SURFACE, TASK_DOPED, TASK_MOLECULE, TASK_SITEREF):
        return low
    print(f"  [!] 无法识别 {raw}，沿用 {default}")
    return default


def ask_dopants(interactive=True, default=None, present=None):
    """掺杂元素：从 CONTCAR 里选，逗号或空格分隔（如 V 或 V,Fe）。present 用于提示可选元素。"""
    if not interactive:
        return list(default or [])
    tip = ""
    if present:
        tip = "  可选：" + " ".join(present)
    raw = input(f"  [?] 掺杂元素（从 CONTCAR 里选，逗号或空格分隔，如 V 或 V,Fe）{tip}: ").strip()
    els = _parse_elements(raw)
    if present:
        unknown = [e for e in els if e not in present]
        if unknown:
            # 允许输入当前结构里没有的元素：掺杂物通常只在**掺杂目录/参考结构**里，
            # 位点比对与"按位点建三分量"都能处理。
            print(f"  [i] {' '.join(unknown)} 不在当前结构里 —— 保留，"
                  "掺位点比对/掺杂目录里会用到它")
    return els or list(default or [])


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


def _incar_val(path: Path, key: str):
    """从 INCAR 里取某个键的（最后一个未注释的）值。"""
    try:
        lines = Path(path).read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None
    found = None
    for raw in lines:
        line = raw.split("#")[0].split("!")[0]
        if "=" not in line:
            continue
        k, v = line.split("=", 1)
        if k.strip().upper() == key.upper():
            found = v.strip()
    return found


def _compact_magmom(values, species=None):
    """把逐原子磁矩压成 VASP 简写：`0 0 0 4 4 4` -> `3*0 3*4`。

    给了 species（逐原子元素名）时，**按元素分别压缩**，不同元素绝不合并 ——
    这样 `Na16 Fe11 P16 O60` 会写成 `16*0 11*4 16*0 60*0`，一眼能对上元素，
    与母版 INCAR 的写法保持一致。
    """
    vals = [float(v) for v in values]
    out = []
    i = 0
    n = len(vals)
    while i < n:
        j = i
        while j + 1 < n and abs(vals[j + 1] - vals[i]) < 1e-9:
            if species is not None and species[j + 1] != species[i]:
                break                      # 换了元素，另起一段
            j += 1
        run = j - i + 1
        txt = f"{vals[i]:g}"
        out.append(f"{run}*{txt}" if run > 1 else txt)
        i = j + 1
    return " ".join(out)


def _expand_magmom(raw: str, nions: int):
    """把 `18*0 3*4.0 2.0` 展开成 per-atom 列表；长度不符返回 None。"""
    if not raw:
        return None
    out = []
    for tok in raw.replace(",", " ").split():
        m = __import__("re").match(r"^(\d+)\*(.+)$", tok)
        if m:
            out.extend([float(m.group(2))] * int(m.group(1)))
        else:
            try:
                out.append(float(tok))
            except ValueError:
                return None
    return out if len(out) == nions else None


COVALENT_RADII = {
    "H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "Na": 1.66,
    "P": 1.07, "S": 1.05, "Cl": 1.02, "K": 2.03, "Ca": 1.76, "Sc": 1.70,
    "Ti": 1.60, "V": 1.53, "Cr": 1.39, "Mn": 1.39, "Fe": 1.32, "Co": 1.26,
    "Ni": 1.24, "Cu": 1.32, "Zn": 1.22, "Ga": 1.22, "Ge": 1.20, "As": 1.19,
    "Se": 1.20, "Br": 1.20, "In": 1.42, "Sn": 1.39, "Sb": 1.39, "Te": 1.38,
    "I": 1.39, "Ce": 1.96, "La": 2.07, "U": 1.96,
}


def parse_formula(formula):
    """'H2O' -> [('H',2),('O',1)]；'C6H6'、'NaCl'、'Fe(CN)6' 这类也尽量吃下。"""
    import re
    text = str(formula).replace(" ", "")
    pairs, i = [], 0
    while i < len(text):
        m = re.match(r"([A-Z][a-z]?)", text[i:])
        if not m:
            i += 1
            continue
        el = m.group(1)
        i += len(el)
        m2 = re.match(r"(\d+)", text[i:])
        n = int(m2.group(1)) if m2 else 1
        if m2:
            i += len(m2.group(1))
        pairs.append((el, n))
    # 合并同元素
    merged = {}
    for el, n in pairs:
        merged[el] = merged.get(el, 0) + n
    return list(merged.items())


def _min_dist(cell, cart, i, j):
    import numpy as np
    inv = np.linalg.inv(cell)
    f = (cart[i] - cart[j]) @ inv
    f -= np.round(f)
    return float(np.linalg.norm(f @ cell))


def _bond_cut(el1, el2):
    """成键判据（Å）：含 H 的键严格限制在 1.25 Å 内，避免把氢键算成共价键。"""
    if "H" in (el1, el2):
        return 1.25
    return (COVALENT_RADII.get(el1, 1.5) + COVALENT_RADII.get(el2, 1.5)) * 1.12


def find_molecules(cell, per_atom, cart, formula, scale=1.25, log=None):
    """按化学连接性找出结构里所有符合化学式的分子（如 H2O、NH3、C6H6）。

    判据：
      * 含 H 的键 cutoff = 1.25 Å（氢键 ~1.8-2.0 Å 不会被算成共价键）
      * 其它键 cutoff = (r_i + r_j) × 1.12
    然后取连通分量、比对元素组成。
    返回 [(分子内原子序号 0基列表), ...]
    """
    import numpy as np
    want = dict(parse_formula(formula))
    n = len(per_atom)
    if n == 0 or not want:
        return []
    cart = np.asarray(cart, dtype=float)

    # 邻接表
    adj = [[] for _ in range(n)]
    for i in range(n):
        for j in range(i + 1, n):
            if _min_dist(cell, cart, i, j) <= _bond_cut(per_atom[i], per_atom[j]):
                adj[i].append(j)
                adj[j].append(i)

    # 连通分量
    seen = [False] * n
    comps = []
    for s in range(n):
        if seen[s]:
            continue
        stack, comp = [s], []
        seen[s] = True
        while stack:
            u = stack.pop()
            comp.append(u)
            for v in adj[u]:
                if not seen[v]:
                    seen[v] = True
                    stack.append(v)
        comps.append(sorted(comp))

    # 比对组成
    hits = []
    for comp in comps:
        cnt = {}
        for idx in comp:
            cnt[per_atom[idx]] = cnt.get(per_atom[idx], 0) + 1
        if cnt == want:
            hits.append(comp)
    if log:
        log(f"      连通分量 {len(comps)} 个，其中 {len(hits)} 个符合 {formula}")
    return hits


def _molecule_split(calc_dir, cell, per_atom, cart, formula, log=print, scale=1.30):
    """按化学式识别所有分子 -> (宿主元素/计数/坐标, 分子元素/计数/坐标, 分子原子序号)。

    宿主 = 不在任何分子里的原子；分子 = 所有识别到的分子原子（按原顺序）。
    """
    import numpy as np

    mols = find_molecules(cell, per_atom, cart, formula, scale=scale, log=log)
    if not mols:
        log(f"  [-] {calc_dir.name}: 结构里没找到 {formula}（可试 --scale 放宽判据）")
        return None
    mol_idx = sorted(i for m in mols for i in m)
    mol_set = set(mol_idx)
    host_idx = [i for i in range(len(per_atom)) if i not in mol_set]
    if not host_idx:
        log(f"  [-] {calc_dir.name}: 整个结构都是 {formula}，没有宿主")
        return None

    def _group(idx):
        order, cnt = [], {}
        for i in idx:
            el = per_atom[i]
            if el not in cnt:
                order.append(el)
                cnt[el] = 0
            cnt[el] += 1
        return order, [cnt[e] for e in order]

    host_el, host_ct = _group(host_idx)
    mol_el, mol_ct = _group(mol_idx)
    cart = np.asarray(cart, dtype=float)
    log(f"  [√] 识别到 {len(mols)} 个 {formula}"
        f"（{', '.join(f'{e}{c}' for e, c in zip(mol_el, mol_ct))}），"
        f"宿主 {len(host_idx)} 个原子（{', '.join(f'{e}{c}' for e, c in zip(host_el, host_ct))}）")
    log("      分子位置: " + ", ".join(
        "-".join(f"{per_atom[i]}{i + 1}" for i in m) for m in mols[:6])
        + (" …" if len(mols) > 6 else ""))
    return (host_el, host_ct, cart[host_idx],
            mol_el, mol_ct, cart[mol_idx],
            host_idx, mol_idx)

def _doped_split(calc_dir: Path, cell, per_atom, cart, nmol, dopants, log=print, sites=None):
    """掺杂模型：CONTCAR2 = 所选掺杂元素的全部原子，CONTCAR1 = 其余原子。

    掺杂体系没有"干净基底"这一算，所以直接按元素切分：
      * 你在 CONTCAR 里选的元素（如 V）整体放进 CONTCAR2；
      * 其余原子（宿主 + 可能存在的吸附物）放进 CONTCAR1。
    三者同晶胞、原子坐标一律取整体弛豫后的位置，保证 FFT 网格一致、可逐点相减。
    nmol 在这里不再使用（保留参数只是为了兼容旧调用）。
    """
    sel = set(dopants or [])
    site_idx = None
    if sites:
        # 按**具体原子序号**切分（0 基）：用于掺位点差分，只切出那一个原子
        site_idx = sorted({int(s) for s in sites if 0 <= int(s) < len(per_atom)})
        if not site_idx:
            log(f"  [-] {calc_dir.name}: 指定的原子序号无效")
            return None
    elif not sel:
        log(f"  [-] {calc_dir.name}: 掺杂模型必须指定掺杂元素")
        return None

    total = len(per_atom)
    if site_idx is not None:
        dop_idx = list(site_idx)
        log("  [i] 按位点切分：" + " ".join(f"{per_atom[i]}{i + 1}" for i in dop_idx))
    else:
        dop_idx = [i for i, el in enumerate(per_atom) if el in sel]
    if site_idx is not None:
        _dop_set = set(dop_idx)
        host_idx = [i for i in range(total) if i not in _dop_set]
    else:
        host_idx = [i for i, el in enumerate(per_atom) if el not in sel]
    if not dop_idx:
        log(f"  [-] {calc_dir.name}: 结构里没有掺杂元素 {' '.join(sorted(sel))}"
            f"（现有 {' '.join(dict.fromkeys(per_atom))}）")
        return None
    if not host_idx:
        log(f"  [-] {calc_dir.name}: 所选元素占了全部 {total} 个原子，没有宿主结构")
        return None
    if total == 0:
        log(f"  [-] {calc_dir.name}: 结构为空")
        return None

    # 提示：所选元素同时出现在别处（例如 O 既是掺杂又是水的成分）时要留意
    name_cnt = {}
    for el in dop_idx:
        name_cnt[per_atom[el]] = name_cnt.get(per_atom[el], 0) + 1
    log(f"  [i] {calc_dir.name}: 掺入 "
        + " ".join(f"{k}{v}" for k, v in name_cnt.items())
        + f"，其余 {len(host_idx)} 个原子作宿主")

    def _group(idx):
        order, cnt = [], {}
        for i in idx:
            el = per_atom[i]
            if el not in cnt:
                order.append(el)
                cnt[el] = 0
            cnt[el] += 1
        return order, [cnt[e] for e in order]

    # 按元素成组排序（POSCAR 的原子必须按元素连续，否则 MAGMOM/LDAU 对不上）
    species_order = {el: k for k, el in enumerate(dict.fromkeys(per_atom))}
    host_idx = sorted(host_idx, key=lambda i: (species_order[per_atom[i]], i))
    dop_idx = sorted(dop_idx, key=lambda i: (species_order[per_atom[i]], i))

    host_el, host_ct = _group(host_idx)
    dop_el, dop_ct = _group(dop_idx)
    return (host_el, host_ct, np.asarray(cart)[host_idx],
            dop_el, dop_ct, np.asarray(cart)[dop_idx],
            host_idx, dop_idx)


def build_one(calc_dir: Path, submit=True, task=TASK_SURFACE, dopants=None,
              nmol=None, log=print, sites=None, formula=None):
    """为一个 d** 目录建 cdd/ 并（可选）提交两个单点计算。返回 cdd 目录或 None。

    task="surface": 基底取上层干净的 CONTCAR，分子按元素计数差切出（原有行为）
    task="doped"  : CONTCAR2 = 你选的掺杂元素的全部原子，CONTCAR1 = 其余原子
                    （掺杂体系没有"干净基底"这一算，直接按元素切分）
    """
    from ui import TaskSubmitter

    src_contcar = calc_dir / "CONTCAR"
    if not src_contcar.exists() or src_contcar.stat().st_size == 0:
        log(f"  [-] {calc_dir.name}: 没有 CONTCAR（结构一律取自 CONTCAR，缺了就先算完弛豫）")
        return None
    got = _read_poscar_full(src_contcar)
    if got is None:
        log(f"  [-] {calc_dir.name}: 结构解析失败")
        return None
    _cmt, cell, elements, counts, cart = got
    per_atom = _per_atom(elements, counts)
    total = len(per_atom)

    _host_idx = None       # 拆分后各部分原子在母版里的序号（用于对齐 MAGMOM）
    _dop_idx = None
    _slab_idx = None       # 表面模型：基底是前 n_slab 个原子
    _mol_idx = None        #           分子是后面 n_mol 个原子

    if task == TASK_MOLECULE:
        formula = formula or "H2O"
        split = _molecule_split(calc_dir, cell, per_atom, cart, formula, log=log)
        if split is None:
            return None
        (slab_el, slab_ct, slab_cart, mol_el, mol_ct, mol_cart,
         _host_idx, _dop_idx) = split
        n_slab = len(slab_cart)
        n_mol = len(mol_cart)
    elif task == TASK_DOPED:
        split = _doped_split(calc_dir, cell, per_atom, cart, nmol, dopants,
                             log=log, sites=sites)
        if split is None:
            return None
        if len(split) == 8:
            (slab_el, slab_ct, slab_cart, mol_el, mol_ct, mol_cart,
             _host_idx, _dop_idx) = split
        else:
            slab_el, slab_ct, slab_cart, mol_el, mol_ct, mol_cart = split
            _host_idx = _dop_idx = None
        n_slab = len(slab_cart)
        n_mol = len(mol_cart)
    elif nmol:
        # 表面模型 + 显式给定分子原子数：跳过元素计数差，直接按末尾 nmol 个原子切
        if nmol <= 0 or nmol >= total:
            log(f"  [-] {calc_dir.name}: --nmol={nmol} 不合法（整体 {total} 个原子）")
            return None
        n_slab = total - nmol
        slab_per = per_atom[:n_slab]
        mol_per = per_atom[n_slab:]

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
        slab_cart = cart[:n_slab]
        mol_cart = cart[n_slab:]
        n_mol = nmol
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

    # 母版的 MAGMOM（每原子）与 LDAU*（每物种），拆分后要按新结构重建
    mother_mag = None
    mother_ldau = {}
    mother_species = list(dict.fromkeys(per_atom))
    _parent_incar = calc_dir / "INCAR"
    if _parent_incar.exists():
        mother_mag = _expand_magmom(_incar_val(_parent_incar, "MAGMOM"), total)
        for _k in ("LDAUL", "LDAUU", "LDAUJ"):
            _v = _incar_val(_parent_incar, _k)
            if _v:
                mother_ldau[_k] = _v.split()

    cdd = calc_dir / "cdd"
    c1 = cdd / "CONTCAR1"
    c2 = cdd / "CONTCAR2"
    c1.mkdir(parents=True, exist_ok=True)
    c2.mkdir(parents=True, exist_ok=True)

    if task == TASK_SURFACE:
        # 表面模型：基底取整体结构的前 n_slab 个原子，分子是剩下的
        _slab_idx = list(range(n_slab))
        _mol_idx = list(range(n_slab, total))

    (c1 / "POSCAR").write_text(
        _poscar_text(cell, slab_el, slab_ct, slab_cart,
                     f"CDD substrate [{task}] ({calc_dir.name})"),
        encoding="utf-8")
    (c2 / "POSCAR").write_text(
        _poscar_text(cell, mol_el, mol_ct, mol_cart,
                     f"CDD molecule [{task}] ({calc_dir.name})"),
        encoding="utf-8")

    # 记录任务类型，方便事后核对
    if task == TASK_DOPED:
        p1_tag, p2_tag = "宿主（其余原子）", "掺杂元素"
    elif task == TASK_MOLECULE:
        p1_tag, p2_tag = "骨架（扣掉分子）", f"分子 {formula or ''}".strip()
    else:
        p1_tag, p2_tag = "干净基底", "吸附分子"
    (cdd / "CDD_INFO.txt").write_text(
        f"task     = {task}\n"
        f"dopants  = {' '.join(dopants or []) or '(none)'}\n"
        f"sites    = {' '.join(str(s + 1) for s in (sites or [])) or '(none)'}\n"
        f"n_total  = {total}\n"
        f"part1    = {n_slab}  ({' '.join(f'{e}{c}' for e, c in zip(slab_el, slab_ct))})"
        f"   # {p1_tag}\n"
        f"part2    = {n_mol}  ({' '.join(f'{e}{c}' for e, c in zip(mol_el, mol_ct))})"
        f"   # {p2_tag}\n",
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
        disable = ["ISIF", "EDIFFG", "POTIM", "LDIPOL", "IDIPOL"]

        # ---- 按拆分后的结构重建 MAGMOM / LDAUL / LDAUU / LDAUJ ----
        # 母版这些是"整体结构"的长度/物种数，直接沿用会让 VASP 报
        # "MAGMOM 有 104 个值但 NIONS=103" 或把 U 加到错的物种上。
        _els = slab_el if tdir is c1 else mol_el
        if task in (TASK_DOPED, TASK_MOLECULE):
            _idx = _host_idx if tdir is c1 else _dop_idx
        else:
            _idx = _slab_idx if tdir is c1 else _mol_idx
        if mother_mag is not None and _idx is not None:
            # 逐个取母版的初值 —— ISPIN=2 时**必须**保留 MAGMOM，
            # 否则 VASP 会用默认 1 μB/原子，初始磁态完全跑偏
            _sel_els = [per_atom[i] for i in _idx]
            overrides["MAGMOM"] = _compact_magmom(
                [mother_mag[i] for i in _idx], species=_sel_els)
        elif mother_mag is not None:
            disable.append("MAGMOM")
        for _key, _vals in mother_ldau.items():
            if not _vals:
                continue
            pick = []
            for _el in _els:
                if _el in mother_species:
                    _k = mother_species.index(_el)
                    pick.append(_vals[_k] if _k < len(_vals) else ("-1" if _key == "LDAUL" else "0"))
                else:
                    pick.append("-1" if _key == "LDAUL" else "0")
            overrides[_key] = " ".join(pick)

        smart_modify_incar(tdir / "INCAR", overrides, to_disable=disable)
        from core import apply_f_block_lmaxmix
        # 用"整个体系"的元素判断：三分量必须用同一套设置，
        # 而且 f 是与母版 CHGCAR 对比，LMAXMIX 只在混合阶段起作用。
        if apply_f_block_lmaxmix(tdir / "INCAR", per_atom):
            log(f"  [√] {tag}: 体系含 f 区元素 -> LMAXMIX = 6")
        try:
            subprocess.run(["vaspkit"], cwd=tdir, input="103\n", text=True,
                           capture_output=True, timeout=180)
        except Exception as exc:
            log(f"  [!] {tag}: vaspkit 生成 POTCAR 失败: {exc}")
        _has_chg = (tdir / "CHGCAR").exists() and (tdir / "CHGCAR").stat().st_size > 0
        if _has_chg:
            log(f"  [i] {tag}: 已有 CHGCAR，跳过提交")
        elif submit and (tdir / "vasp_slurm.sh").exists():
            TaskSubmitter.submit_job(tdir, "vasp_slurm.sh", desc=f"CDD {tag} {calc_dir.name}")

    if task == TASK_DOPED:
        log(f"  [√] {calc_dir.name}/cdd/  宿主 {n_slab} 原子 + 掺杂 "
            f"{' '.join(f'{e}{c}' for e, c in zip(mol_el, mol_ct))}  [{task}]")
    else:
        log(f"  [√] {calc_dir.name}/cdd/  基底 {n_slab} 原子 + 分子 {n_mol} 原子")

    # 两份分量 CHGCAR 都在 -> 直接出「整体 − 分量1 − 分量2」，不用再等
    ready = all((tdir / "CHGCAR").exists() and (tdir / "CHGCAR").stat().st_size > 0
                for tdir in (c1, c2))
    if ready:
        status, dmax = diff_one(calc_dir, log=lambda *a, **k: None)
        if status.startswith("ok"):
            log(f"  [√] 三分量差分已完成: {cdd / 'CHGCAR'}   {status}  "
                f"最大 |Δρ| = {dmax:.4e} e/Å³")
        else:
            log(f"  [!] 三分量差分未完成: {status}")
    else:
        log(f"  [i] 两份分量还没算完；算完后执行:  "
            f"python vaspflow.py cdd --diff --depth=0")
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


def _frac(cell, cart):
    return np.asarray(cart, dtype=float) @ np.linalg.inv(np.asarray(cell, dtype=float))


def _min_image_dist(cell, fa, fb):
    """两个分数坐标之间的最小镜像距离（Å）。"""
    cell = np.asarray(cell, dtype=float)
    diff = np.asarray(fb, dtype=float) - np.asarray(fa, dtype=float)
    diff -= np.round(diff)
    return float(np.linalg.norm(diff @ cell))


def match_dopant_sites(cell, p_els, p_cart, d_els, d_cart):
    """掺杂结构里的掺杂物 → 未掺杂结构里被替换的那个原子。

    掺杂物 = 只出现在掺杂结构里的元素（例如 In）。对每个掺杂物原子，
    在未掺杂结构里找分数坐标最近的原子（含周期镜像），返回映射列表：

        [(掺杂物序号(0基), 掺杂物元素, 宿主序号(0基), 宿主元素, 距离 Å), ...]
    """
    cell = np.asarray(cell, dtype=float)
    p_set = set(p_els)
    extra = [el for el in dict.fromkeys(d_els) if el not in p_set]
    mapping = []
    if not extra or len(p_cart) == 0 or len(d_cart) == 0:
        return mapping, extra
    fp = _frac(cell, p_cart)
    fd = _frac(cell, d_cart)
    for i, el in enumerate(d_els):
        if el not in extra:
            continue
        dists = [(_min_image_dist(cell, fd[i], fp[j]), j) for j in range(len(p_els))]
        dist, j = min(dists)
        mapping.append((i, el, j, p_els[j], dist))
    return mapping, extra


def _sphere_mask(cell, grid, site_cart, radius):
    """返回布尔掩膜：与 site_cart 的最小镜像距离 < radius 的格点。"""
    nx, ny, nz = grid
    cell = np.asarray(cell, dtype=float)
    xs = np.arange(nx) / nx
    ys = np.arange(ny) / ny
    zs = np.arange(nz) / nz
    frac_site = np.asarray(site_cart, dtype=float) @ np.linalg.inv(cell)
    # 以位点为中心建相对分数坐标（取 -0.5~0.5 的最小镜像）
    dx = xs - frac_site[0]; dx -= np.round(dx)
    dy = ys - frac_site[1]; dy -= np.round(dy)
    dz = zs - frac_site[2]; dz -= np.round(dz)
    D = np.sqrt((dx[:, None, None] * cell[0, 0]) ** 2
                + (dy[None, :, None] * np.linalg.norm(cell[1])) ** 2
                + (dz[None, None, :] * np.linalg.norm(cell[2])) ** 2)
    # 上面的近似假设正交晶胞；三斜时用完整向量算
    if abs(cell[0, 1]) + abs(cell[0, 2]) + abs(cell[1, 0]) + \
       abs(cell[1, 2]) + abs(cell[2, 0]) + abs(cell[2, 1]) > 1e-6:
        DX, DY, DZ = np.meshgrid(dx, dy, dz, indexing="ij")
        cart = np.stack([DX, DY, DZ], axis=-1) @ cell
        D = np.linalg.norm(cart, axis=-1)
    return D < radius


def find_reference_candidates(base_dir: Path, dopants=None):
    """在上级目录里找"没有掺杂物"的目录，作为掺位点比对的未掺杂参考。

    判据：元素集合是当前结构的子集、且原子数与当前相同（取代关系）。
    """
    base = Path(base_dir).resolve()
    here = _read_poscar_full(base / "CONTCAR")
    if here is None:
        here = _read_poscar_full(base / "POSCAR")
    if here is None:
        return []
    _c, _cell, els, cnt, _cart = here
    mine = list(dict.fromkeys(els))
    n_mine = sum(int(x) for x in cnt)
    dop = set(dopants or [])
    out = []
    for sib in sorted(base.parent.iterdir()):
        if not sib.is_dir() or sib.name == base.name:
            continue
        got = _read_poscar_full(sib / "CONTCAR")
        if got is None:
            got = _read_poscar_full(sib / "POSCAR")
        if got is None:
            continue
        _c2, _cell2, els2, cnt2, _cart2 = got
        n_sib = sum(int(x) for x in cnt2)
        sib_set = set(els2)
        if n_sib != n_mine:
            continue
        # 参考结构里不能含掺杂物，且当前的多余元素只应是掺杂物
        if dop and (sib_set & dop):
            continue
        if not sib_set.issubset(set(mine)):
            continue
        extra = [e for e in mine if e not in sib_set]
        if extra:
            out.append((sib, extra))
    return out


def ask_siteref(base_dir: Path, dopants, interactive=True, default=None):
    """掺杂元素确定之后再问：要不要与该体系的未掺杂参考做位点比对？

    返回 (是否比对, 参考目录)。参考目录里应是**未掺杂**结构。
    """
    if not interactive:
        return (bool(default), Path(default) if default else None)
    print("\n[*] 掺位点比对（可选）——")
    print("     把当前掺杂结构与一份**未掺杂**参考结构逐点相减，"
          "并按分数坐标找出掺杂物对应母体的哪个原子。")
    print("     参考结构必须是同晶胞的取代关系，且已有 CHGCAR。")
    ans = input("  [?] 是否做掺位点比对？(y/n, 回车默认 n): ").strip().lower()
    if ans != "y":
        return (False, None)

    cands = find_reference_candidates(base_dir, dopants)
    if cands:
        print("\n[*] 上级目录里找到这些可能的未掺杂参考：")
        for i, (d, extra) in enumerate(cands, 1):
            print(f"      [{i}] {d.name:<26s} 相比当前少了: {' '.join(extra)}")
    raw = input("  [?] 未掺杂参考目录（序号或路径，如 ../nfpp_pristine）: ").strip()
    if not raw:
        print("  [!] 没有指定参考目录，跳过位点比对")
        return (False, None)
    if raw.isdigit() and cands and 1 <= int(raw) <= len(cands):
        return (True, cands[int(raw) - 1][0])
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = Path(base_dir) / p
    return (True, p)


def find_doped_candidates(base_dir: Path):
    """在上级目录里找"含当前结构没有的元素"的目录，作为掺杂结构候选。"""
    base = Path(base_dir).resolve()
    me = base.name
    out = []
    try:
        here = _read_poscar_full(base / "CONTCAR")
    except Exception:
        here = None
    if here is None:
        return out
    _c, _cell, els, cnt, _cart = here
    mine = set(els)
    for sib in sorted(base.parent.iterdir()):
        if not sib.is_dir() or sib.name == me:
            continue
        got = _read_poscar_full(sib / "CONTCAR")
        if got is None:
            continue
        _c2, _cell2, els2, _cnt2, _cart2 = got
        extra = [e for e in dict.fromkeys(els2) if e not in mine]
        if extra:
            out.append((sib, extra))
    return out


def ask_doped_dir(base_dir: Path, interactive=True, default=None):
    """问掺杂结构所在目录。"""
    if not interactive:
        return Path(default) if default else None
    cands = find_doped_candidates(base_dir)
    if cands:
        print("\n[*] 上级目录里找到这些可能含掺杂物（多出元素）的目录：")
        for i, (d, extra) in enumerate(cands, 1):
            print(f"      [{i}] {d.name:<24s} 多出元素: {' '.join(extra)}")
    tip = "直接输路径" if not cands else "序号或路径"
    raw = input(f"  [?] 掺杂结构目录（{tip}，如 ../nfpp_In）: ").strip()
    if not raw:
        return Path(default) if default else None
    if raw.isdigit() and cands and 1 <= int(raw) <= len(cands):
        return cands[int(raw) - 1][0]
    p = Path(raw).expanduser()
    if not p.is_absolute():
        p = Path(base_dir) / p
    return p


def _resolve_dir(p):
    """允许用户直接给 CONTCAR / POSCAR 文件路径，自动取它所在目录。"""
    p = Path(p).expanduser()
    if p.is_file():
        return p.parent
    return p


def siteref_pair(current_dir, ref_dir, radius=1.6, out_dir=None, log=print):
    """掺位点比对的统一入口：自动判断哪边是掺杂结构。

    用户经常在**未掺杂**目录里跑命令、把掺杂目录当参考，也可能反过来，
    所以这里按"元素集合差异"自动定向：多出元素的那一边 = 掺杂结构。

    返回 (状态, 站点列表)。
    """
    current_dir = _resolve_dir(current_dir)
    ref_dir = _resolve_dir(ref_dir)
    if current_dir.resolve() == ref_dir.resolve():
        return "当前目录与参考目录是同一个，无法比对", []

    got_a = _read_poscar_full(current_dir / "CONTCAR")
    got_b = _read_poscar_full(ref_dir / "CONTCAR")
    if got_a is None or got_b is None:
        return "读不到 CONTCAR（两个目录都要有 CONTCAR）", []

    _c, cell_a, el_a, ct_a, cart_a = got_a
    _c2, cell_b, el_b, ct_b, cart_b = got_b
    set_a, set_b = set(el_a), set(el_b)
    extra_a = sorted(set_a - set_b)
    extra_b = sorted(set_b - set_a)

    if extra_a and extra_b:
        return (f"两边都有对方没有的元素（当前: {' '.join(extra_a)} / "
                f"参考: {' '.join(extra_b)}），不是单纯取代关系"), []
    if not extra_a and not extra_b:
        return ("两个结构元素种类完全相同 —— 没有取代关系，掺位点比对本不适用"
                "（若只是原子位置不同，用普通的两次 CHGCAR 相减即可）"), []

    if extra_a:
        doped, pristine = current_dir, ref_dir
        log(f"  [i] 当前目录含 {' '.join(extra_a)} → 视为掺杂结构")
    else:
        doped, pristine = ref_dir, current_dir
        log(f"  [i] 参考目录含 {' '.join(extra_b)} → 视为掺杂结构")
        log(f"      （你在未掺杂目录里跑命令也可以，程序会自动反过来）")

    if sum(ct_a) != sum(ct_b):
        return (f"原子数不同（{sum(ct_a)} vs {sum(ct_b)}），不是取代关系，"
                "不能用这种差分"), []

    # 晶胞差异提醒：差别大时 FFT 网格很可能对不上
    try:
        va = abs(float(np.linalg.det(np.asarray(cell_a, dtype=float))))
        vb = abs(float(np.linalg.det(np.asarray(cell_b, dtype=float))))
        if vb > 0 and abs(va / vb - 1.0) > 0.01:
            log(f"  [!] 两边晶胞体积差 {abs(va / vb - 1.0) * 100:.2f}%；"
                "相减要求 FFT 网格一致，若报网格不一致请显式写相同的 NGXF/NGYF/NGZF")
    except Exception:
        pass

    return siteref_diff(pristine, doped, radius=radius, log=log, out_dir=out_dir)


def _potcar_zval_sum(potcar: Path):
    """POTCAR 里各物种 ZVAL × 原子数 的总和；读不到返回 None。"""
    try:
        text = Path(potcar).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    zv = None
    total = 0.0
    for line in text.splitlines():
        if "ZVAL" in line and "=" in line:
            try:
                zv = float(line.split("=")[1].split()[0])
            except (IndexError, ValueError):
                zv = None
        elif "TITEL" in line and zv is not None:
            pass
    return None if zv is None and total == 0 else total if total else None


def _read_zval_per_species(potcar: Path):
    """返回 POTCAR 里每个物种的 ZVAL 列表（按出现顺序）。"""
    vals = []
    try:
        text = Path(potcar).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return vals
    for line in text.splitlines():
        if "ZVAL" in line and "=" in line:
            try:
                vals.append(float(line.split("=")[1].split()[0]))
            except (IndexError, ValueError):
                continue
    return vals


def _expected_dn(pristine_dir: Path, doped_dir: Path):
    """预期 ΔN = Σ ZVAL(掺杂) − Σ ZVAL(母体)；两边 POTCAR 缺一个就返回 None。"""
    out = []
    for d in (pristine_dir, doped_dir):
        got = _read_poscar_full(Path(d) / "CONTCAR")
        if got is None:
            return None
        _c, _cell, els, cnt, _cart = got
        zvals = _read_zval_per_species(Path(d) / "POTCAR")
        if len(zvals) != len(cnt):
            return None
        out.append(sum(z * c for z, c in zip(zvals, cnt)))
    return out[1] - out[0]


def write_cube(path, cell, origin, grid, values):
    """把三维数据写成 Gaussian cube（VESTA / VMD / Jmol 都能直接打开）。"""
    nx, ny, nz = grid
    cell = np.asarray(cell, dtype=float)
    with open(path, "w", encoding="utf-8") as f:
        f.write("CDD: rho(doped) - rho(pristine)\n")
        f.write("vaspflow cdd siteref\n")
        f.write(f"{0:>4d} {0.0:>12.6f} {0.0:>12.6f} {0.0:>12.6f}\n")
        f.write(f"{nx:>4d} {cell[0][0]:>12.6f} {cell[0][1]:>12.6f} {cell[0][2]:>12.6f}\n")
        f.write(f"{ny:>4d} {cell[1][0]:>12.6f} {cell[1][1]:>12.6f} {cell[1][2]:>12.6f}\n")
        f.write(f"{nz:>4d} {cell[2][0]:>12.6f} {cell[2][1]:>12.6f} {cell[2][2]:>12.6f}\n")
        flat = np.asarray(values, dtype=float).ravel(order="C")
        for i in range(0, len(flat), 6):
            f.write(" ".join(f"{v: .6e}" for v in flat[i:i + 6]) + "\n")


def siteref_diff(pristine_dir: Path, doped_dir: Path, radius=1.6, log=print,
                 out_dir=None):
    """掺位点比对：Δρ = ρ(掺杂) − ρ(未掺杂)，并给出掺位点附近的电荷转移。

    两个结构是同晶胞的取代关系，所以 CHGCAR 网格一致、可以逐点相减；
    参考量就是**母体真实的单点**，不涉及拼接，最干净。

    返回 (状态字符串, 站点列表)
    """
    pristine_dir = Path(pristine_dir)
    doped_dir = Path(doped_dir)
    out_dir = Path(out_dir) if out_dir is not None else (Path(doped_dir) / "cdd")
    out_dir.mkdir(parents=True, exist_ok=True)

    p_chg = pristine_dir / "CHGCAR"
    d_chg = doped_dir / "CHGCAR"
    for tag, p in (("未掺杂", p_chg), ("掺杂", d_chg)):
        if not p.exists() or p.stat().st_size == 0:
            return f"{tag} 目录还没有 CHGCAR（{p.parent}），先算完单点", []

    gp = read_grid(p_chg)
    gd = read_grid(d_chg)
    if gp is None or gd is None:
        return "CHGCAR 解析失败", []
    (nx, ny, nz), dp, cell_p = gp
    (mx, my, mz), dd, cell_d = gd
    if (nx, ny, nz) != (mx, my, mz):
        return (f"两个 CHGCAR 的 FFT 网格不一致：{nx}x{ny}x{nz} vs {mx}x{my}x{mz}。"
                "常见原因是两个结构的晶胞略有差异（弛豫后 a/b/c 变了），"
                "导致自动网格取整不同。解决办法：两边 INCAR 里显式写同一组 "
                "NGXF/NGYF/NGZF 重算一次，或把掺杂结构固定到母体晶胞（ISIF=2）"), []
    n = nx * ny * nz
    if dp.size < n or dd.size < n:
        return "CHGCAR 数据不完整", []
    vol_p = abs(float(np.linalg.det(cell_p)))
    vol_d = abs(float(np.linalg.det(cell_d)))
    rho_p = dp[:n] / vol_p
    rho_d = dd[:n] / vol_d
    delta = (rho_d - rho_p).reshape(nx, ny, nz)

    # 结构：未掺杂（当前目录）与掺杂
    got_p = _read_poscar_full(pristine_dir / "CONTCAR")
    got_d = _read_poscar_full(doped_dir / "CONTCAR")
    if got_p is None or got_d is None:
        return "CONTCAR 解析失败", []
    _c1, cell_p2, p_el_names, p_ct, p_cart = got_p
    _c2, cell_d2, d_el_names, d_ct, d_cart = got_d
    p_els = _per_atom(p_el_names, p_ct)
    d_els = _per_atom(d_el_names, d_ct)

    mapping, extra = match_dopant_sites(cell_d2, p_els, p_cart, d_els, d_cart)
    if not mapping:
        return ("掺杂结构里没有找到只在它里面出现的元素（与未掺杂结构元素种类相同？），"
                "无法按元素定位掺杂物"), []

    dv = vol_d / n
    total = float(delta.sum() * dv)
    expect = _expected_dn(pristine_dir, doped_dir)
    if expect is not None:
        log(f"  [i] Δρ = ρ(掺杂) − ρ(未掺杂)，全胞积分 {total:+.4f} e"
            f"（POTCAR 预期 ΔZVAL = {expect:+.1f} e）")
        if abs(total - expect) > 0.5:
            log(f"  [!] 积分与预期差 {abs(total - expect):.2f} e —— 常见原因："
                "掺杂物多于 1 个但 ZVAL 抵消、CHGCAR 不是最终自洽结果、"
                "或两个计算用的 POTCAR 不同（如 In 与 In_d）")
    else:
        log(f"  [i] Δρ = ρ(掺杂) − ρ(未掺杂)，全胞积分 {total:+.4f} e"
            "（取代会改变价电子数，非零属正常）")

    rows = []
    for i, d_el, j, p_el, dist in mapping:
        mask = _sphere_mask(cell_d2, (nx, ny, nz), d_cart[i], radius)
        q = float(delta[mask].sum() * dv)
        rows.append((i + 1, d_el, j + 1, p_el, dist, q))
        log(f"  [√] {d_el}{i + 1} ↔ {p_el}{j + 1}  偏差 {dist:.3f} Å   "
            f"半径 {radius:.1f} Å 内 ΔQ = {q:+.4f} e")

    # 写 SITE_MAP.txt
    with open(out_dir / "SITE_MAP.txt", "w", encoding="utf-8") as f:
        f.write(f"未掺杂目录 : {pristine_dir.resolve()}\n")
        f.write(f"掺杂目录   : {doped_dir.resolve()}\n")
        f.write(f"球半径     : {radius} Å\n")
        f.write(f"全胞积分   : {total:+.4f} e\n")
        if expect is not None:
            f.write(f"POTCAR 预期: {expect:+.1f} e\n")
        f.write("\n")
        f.write("掺杂物序号  元素  宿主序号  元素  偏差(Å)  球内ΔQ(e)\n")
        for i, d_el, j, p_el, dist, q in rows:
            f.write(f"{i:>8d}  {d_el:<4s} {j:>8d}  {p_el:<4s} {dist:>8.4f} {q:>+10.4f}\n")

    # 写站点 CSV
    with open(out_dir / "site_charge.csv", "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["掺杂物", "宿主原子", "偏差_A", "半径_A", "球内dQ_e"])
        for i, d_el, j, p_el, dist, q in rows:
            w.writerow([f"{d_el}{i}", f"{p_el}{j}", f"{dist:.4f}", f"{radius}", f"{q:+.4f}"])

    # 写 cdd/CHGCAR（掺杂几何 + Δρ，格式与 CHGCAR 一致）
    pos_src = doped_dir / "CONTCAR"
    if pos_src.exists():
        shutil.copy2(pos_src, out_dir / "POSCAR")
    header = (out_dir / "POSCAR").read_text(encoding="utf-8", errors="ignore").rstrip().splitlines()
    values = delta.ravel() * vol_d
    with open(out_dir / "CHGCAR", "w", encoding="utf-8") as f:
        f.write("\n".join(header) + "\n")
        f.write("1\n")
        f.write(f"  {nx}  {ny}  {nz}\n")
        for k in range(0, len(values), 6):
            f.write(" ".join(f"{v:.8e}" for v in values[k:k + 6]) + "\n")

    # 额外写一个 Gaussian cube：VESTA / VMD / Jmol 都能直接读
    try:
        write_cube(out_dir / "delta.cube", cell_d2, (0.0, 0.0, 0.0),
                   (nx, ny, nz), delta)
        log(f"  [√] 另存 {out_dir / 'delta.cube'}（cube 格式，可直接用 VESTA/VMD 打开）")
    except Exception as exc:
        log(f"  [!] cube 写出失败: {exc}")

    return f"ok  掺杂物 {len(rows)} 个，全胞 {total:+.4f} e", rows


def scan_levels(root: Path, name="CONTCAR", max_depth=6):
    """扫出所有含 CONTCAR 的层级。depth 0 = 根目录自身（单目录模式）。"""
    levels = {}
    root = Path(root).resolve()
    base = len(root.parts)
    for pth in root.rglob(name):
        if not pth.is_file():
            continue
        d = pth.parent.resolve()
        depth = len(d.parts) - base
        if depth > max_depth or depth < 0:
            continue
        levels.setdefault(depth, set()).add(d)
    return [(k, sorted(v)) for k, v in sorted(levels.items())]


def run_cdd3_workflow(args=None):
    """cdd batch [容器] [--depth=N] [--diff] [--list] [--no-submit] [--wait]

    阶段一（不带 --diff）：先选任务类型，再按层级建 cdd/CONTCAR1、cdd/CONTCAR2 并提交单点。
      --task=surface  表面模型：基底取上层干净 CONTCAR，分子按元素计数差切出
      --task=doped    掺杂模型：CONTCAR2 = 所选元素，CONTCAR1 = 其余（--dopant=V）
      --task=molecule 分子识别：CONTCAR2 = 所有化学式为 --formula 的分子（如 H2O），
                      CONTCAR1 = 其余骨架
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
    dopant_sel = []        # 三个任务的变量统一在这里初始化，避免分支未走到时未绑定
    sites_sel = None
    formula_sel = ""
    ref_sel = None          # 掺位点比对用的未掺杂参考目录
    radius_sel = 1.6        # 球内电荷转移的积分半径（Å）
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
        elif a.startswith("--ref=") or a.startswith("--pristine=") or a.startswith("--doped-dir="):
            ref_sel = a.split("=", 1)[1].strip()
        elif a.startswith("--radius="):
            try:
                radius_sel = float(a.split("=", 1)[1])
            except ValueError:
                print(f"  [!] --radius 无法解析，用 1.6")
        elif a == "--siteref" or a == "--site":
            task_sel = TASK_DOPED      # 位点比对挂在掺杂模型后面
        elif not a.startswith("-"):
            root = Path(a)

    root = Path(root).resolve()

    print("\n" + "=" * 92)
    print(f" 🧬 VASPFLOW CDD: 三分量电荷密度差分  ➡️  {root}")
    print("=" * 92)

    levels = scan_levels(root, "CONTCAR")
    if not levels:
        print("[-] 没有找到任何含 CONTCAR 的目录")
        return 1
    print(f"[*] 发现 {len(levels)} 个含 CONTCAR 的层级：")
    for depth, ds in levels:
        sample = ", ".join(
            ("(当前目录)" if x == root else str(x.relative_to(root))) for x in ds[:2])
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
    if depth_sel == 0:
        print(f"[*] 单目录模式：{root}（它自己就是要处理的计算目录）")
    else:
        print(f"[*] 使用 depth {depth_sel}：{len(dirs)} 个目录")

    # ---------- 阶段二：差分 ----------
    if do_diff:
        return _diff_loop(dirs, wait=wait)

    # ---------- 阶段一：建目录 + 提交 ----------
    # 先选任务类型：表面模型 / 掺杂模型
    if task_sel is None:
        task_sel = ask_task_type(interactive=True)
    if task_sel == TASK_MOLECULE:
        formula_sel = ""
        for a in args:
            if a.startswith("--formula="):
                formula_sel = a.split("=", 1)[1].strip()
        if not formula_sel:
            raw = input("  [?] 要识别的分子化学式（如 H2O / NH3 / C6H6，回车默认 H2O）: ").strip()
            formula_sel = raw or "H2O"
        print(f"      [√] 分子识别：{formula_sel}")
    if task_sel not in (TASK_SURFACE, TASK_DOPED, TASK_MOLECULE):
        print(f"[-] 不支持的任务类型 {task_sel}"
              f"（只认 {TASK_SURFACE} / {TASK_DOPED} / {TASK_MOLECULE}）")
        return 1

    if task_sel == TASK_DOPED:
        # 先把第一个 CONTCAR 里的元素清单列出来，方便选
        inv = None
        try:
            g0 = _read_poscar_full(dirs[0] / "CONTCAR")
            if g0 is None:
                g0 = _read_poscar_full(dirs[0] / "POSCAR")
            if g0 is not None:
                cnt = {}
                for el in _per_atom(g0[2], g0[3]):
                    cnt[el] = cnt.get(el, 0) + 1
                inv = cnt
                print(f"\n[*] {dirs[0].name}/CONTCAR 里的元素："
                      + "  ".join(f"{k}({v})" for k, v in cnt.items()))
        except Exception:
            inv = None

        if not dopant_sel:
            dopant_sel = ask_dopants(interactive=True, present=inv)
        if not dopant_sel:
            print("[-] 掺杂模型必须指定掺杂元素（如 --dopant=V 或交互输入）")
            return 1
        if inv:
            missing = [el for el in dopant_sel if el not in inv]
            if missing:
                print(f"  [i] 当前结构里没有 {' '.join(missing)}（可选：{' '.join(inv)}）。"
                      "如果它是掺杂物（只在掺杂目录里），接下来选参考目录即可；"
                      "若要做三分量，程序会用掺杂结构来切")
        print(f"[*] 掺杂模型：CONTCAR2 = {' '.join(dopant_sel)}，CONTCAR1 = 其余原子")

        # ---- 按位点切分：只用掺杂结构的 CONTCAR 定位"被取代的是哪个原子" ----
        sites_sel = None
        ref_contcar = ref_sel
        if ref_contcar is None:
            print("\n[*] 按位点切分（可选）——")
            print("     给一份**掺杂结构**的 CONTCAR，程序按分数坐标找出它里面掺杂物"
                  "对应当前结构的哪个原子，")
            print("     然后 cdd/CONTCAR1 = 扣掉该原子的宿主、CONTCAR2 = 该原子本身。"
                  "只读 CONTCAR，不用它的 CHGCAR/POTCAR。")
            ans = input("  [?] 是否按位点切分？(y/n, 回车默认 n): ").strip().lower()
            if ans == "y":
                raw = input("  [?] 掺杂结构的 CONTCAR 路径（如 ../nfpp_In/CONTCAR）: ").strip()
                ref_contcar = raw or None

        if ref_contcar:
            ref_path = Path(ref_contcar).expanduser()
            if not ref_path.is_absolute():
                ref_path = root / ref_path
            ref_poscar = ref_path / "CONTCAR" if ref_path.is_dir() else ref_path
            if not ref_poscar.exists():
                print(f"[-] 找不到 {ref_poscar}")
                return 1
            got_cur = _read_poscar_full(root / "CONTCAR")
            got_ref = _read_poscar_full(ref_poscar)
            if got_cur is None or got_ref is None:
                print("[-] CONTCAR 解析失败")
                return 1
            _c1, cell_cur, el_cur, ct_cur, cart_cur = got_cur
            _c2, cell_ref, el_ref, ct_ref, cart_ref = got_ref
            if sum(ct_cur) != sum(ct_ref):
                print(f"[-] 原子数不同（当前 {sum(ct_cur)} vs 参考 {sum(ct_ref)}），不是取代关系")
                return 1

            extra_ref = [e for e in dict.fromkeys(el_ref) if e not in set(el_cur)]
            extra_cur = [e for e in dict.fromkeys(el_cur) if e not in set(el_ref)]
            if not extra_ref and not extra_cur:
                print("[-] 两边元素种类完全相同，没有取代关系，无法定位位点")
                return 1
            per_cur = _per_atom(el_cur, ct_cur)      # 逐原子元素序列（长度 = 原子数）
            per_ref = _per_atom(el_ref, ct_ref)
            if extra_ref:
                # 参考结构里多出元素 -> 参考是掺杂、当前是母体；掺杂物对应当前结构的原子
                mapping, _ex = match_dopant_sites(cell_cur, per_cur, cart_cur,
                                                  per_ref, cart_ref)
                sites_sel = [j for (_i, _de, j, _pe, _d) in mapping]
                pairs = [(f"{de}{i + 1}", f"{pe}{j + 1}", d)
                         for (i, de, j, pe, d) in mapping]
                print(f"  [i] 参考结构含 {' '.join(extra_ref)} → 视为掺杂结构")
            else:
                mapping, _ex = match_dopant_sites(cell_ref, per_ref, cart_ref,
                                                  per_cur, cart_cur)
                sites_sel = [i for (i, _de, _j, _pe, _d) in mapping]
                pairs = [(f"{de}{i + 1}", f"{pe}{j + 1}", d)
                         for (i, de, j, pe, d) in mapping]
                print(f"  [i] 当前结构含 {' '.join(extra_cur)} → 视为掺杂结构")
            if not sites_sel:
                print("[-] 没有定位到掺杂物对应的原子")
                return 1
            print("  [√] 位点对应（掺杂物 ↔ 当前结构中被取代的原子）：")
            for dop, host, dist in pairs:
                print(f"      {dop:<6s} ↔ {host:<6s}  偏差 {dist:.3f} Å")
            print(f"  [i] 将按位点切分：CONTCAR1 = 扣掉 "
                  f"{', '.join(f'第{s + 1}个原子' for s in sites_sel)}，"
                  f"CONTCAR2 = 该原子本身（POTCAR/KPOINTS/INCAR/脚本全部继承当前目录）")
        else:
            print("[*] 掺杂模型：CONTCAR2 = 你说的元素本身，CONTCAR1 = 其余原子")

    else:
        print("[*] 表面模型：基底取上层干净 CONTCAR，分子按元素计数差切出")

    built = []
    for d in dirs:
        got = build_one(d, submit=submit, task=task_sel,
                        dopants=dopant_sel, nmol=nmol_sel, sites=sites_sel,
                        formula=(formula_sel if task_sel == TASK_MOLECULE else None))
        if got is not None:
            built.append(got)
    print(f"\n[√] 准备了 {len(built)} 个 cdd 目录")

    # 已经出过差分（两份 CHGCAR 早就算好了）就不再问监视
    done_now = [d for d in dirs if (d / "cdd" / "CHGCAR").exists()
                and (d / "cdd" / "CHGCAR").stat().st_size > 0]
    if built and submit and len(done_now) < len(built):
        ans = input("\n  [?] 是否启动后台监视，每个结构的两份 CHGCAR 算完就自动做差分？"
                    "(y/n, 回车默认 y): ").strip().lower() or "y"
        if ans == "y":
            _spawn_watcher(depth_sel)
        else:
            print("    作业算完后手动执行：")
            print(f"        python vaspflow.py cdd batch --diff --depth={depth_sel} --wait")
    elif built and len(done_now) >= len(built):
        print("    [√] 所有目录的三分量差分都已完成（cdd/CHGCAR）")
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
