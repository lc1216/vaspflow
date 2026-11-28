# -*- coding: utf-8 -*-
"""吸附构型距离扫描（adsorb）。

职责：在已有 slab（可含初始吸附分子）上，按用户指定的"分子参考原子到基底表面的
距离"生成一系列构型目录，每个目录里固定基底（并可固定分子/分子中的指定原子），
继承母版 INCAR 与作业脚本，批量提交结构优化。

核心约定
- 基底 = 位于底部的若干原子层（层检测复用 surf 的 detect_layer_groups）
- 分子 = 不属于"基底元素"的原子；若基底与分子共元素（如 H2O/TiO2 的 O），
  可交互确认/纠正
- 距离基准：参考原子的 z 减去"基底顶层平均 z"；参考原子默认取被固定的分子原子，
  未固定时取分子中最低的原子
- 平移：整体刚性平移分子，保持分子内部相对位置不变
"""
import re
import shutil
import subprocess
from pathlib import Path

import numpy as np

from core import smart_modify_incar, NON_METALS
from .common import (potcar_recommended_encut, read_incar_value,
                     resolve_metal_smearing, ask_ibrion, suggest_ibrion)
from .surf_opt import (detect_layer_groups, detect_vacuum_axis, find_ancestor_file,
                       write_selective_poscar)
from ui import TaskSubmitter

# 重复执行时需要清空的 VASP 输出（输入文件 POSCAR/INCAR/KPOINTS/POTCAR/脚本不在其列）
VASP_OUTPUTS = (
    "OUTCAR", "OSZICAR", "vasp.log", "CONTCAR", "CHGCAR", "CHG", "DOSCAR",
    "EIGENVAL", "IBZKPT", "PCDAT", "REPORT", "XDATCAR", "vasprun.xml", "WAVECAR",
)

# 色散校正选项（VASP 的 IVDW）
VDW_OPTIONS = {
    "0": (None, "不开启"),
    "1": (11, "DFT-D3(BJ)  IVDW=11（最常用）"),
    "2": (12, "DFT-D3      IVDW=12"),
    "3": (21, "TS/HI       IVDW=21"),
    "4": (20, "TS          IVDW=20"),
}


def read_poscar_full(path):
    """读 POSCAR，返回 dict(elements, counts, cell, frac, cart, comment)。"""
    raw = [l.strip() for l in Path(path).read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
    comment = raw[0]
    scale = float(raw[1])
    cell = np.array([[float(x) for x in raw[i].split()[:3]] for i in range(2, 5)]) * scale

    line5 = raw[5].split()
    if line5[0].isalpha():
        elements = line5
        counts = [int(x) for x in raw[6].split()]
        idx = 7
    else:
        counts = [int(x) for x in line5]
        elements = [f"X{i+1}" for i in range(len(counts))]
        idx = 6

    if raw[idx].lower().startswith("s"):      # Selective dynamics
        idx += 1
    coord_type = raw[idx].lower()
    idx += 1

    n = sum(counts)
    vals = np.array([[float(x) for x in raw[idx + i].split()[:3]] for i in range(n)])
    if coord_type.startswith(("d", "f")):
        frac, cart = vals, vals @ cell
    else:
        cart, frac = vals, vals @ np.linalg.inv(cell)
    frac = frac % 1.0                        # 折回原胞
    cart = frac @ cell
    return {"elements": elements, "counts": counts, "cell": cell,
            "frac": frac, "cart": cart, "comment": comment}


def expand_elements(elements, counts):
    """按 POSCAR 的分组顺序展开成逐原子元素列表。"""
    out = []
    for el, c in zip(elements, counts):
        out.extend([el] * int(c))
    return out


def atom_labels(elements, counts, mask=None):
    """逐原子标签：同种元素按出现顺序编号，如 Mo1..Mo48、O1、H1、H2。

    给了 mask 时**只在 mask 覆盖的原子内部编号**（各自从 1 开始）——
    这样基底的 O 是 O1..O32、分子的 O 是 O1，两者编号互不干扰。
    """
    counter = {}
    labels = []
    for i, el in enumerate(expand_elements(elements, counts)):
        if mask is not None and not mask[i]:
            labels.append(None)
            continue
        counter[el] = counter.get(el, 0) + 1
        labels.append(f"{el}{counter[el]}")
    return labels


def periodic_prefix(counts, max_period=6, tol_frac=0.2):
    """从底部起找最长的"周期层数"前缀。

    基底沿 z 是周期排列的，所以各层原子数会重复，例如
        8, 8, 8, 8, 8            -> 周期 1，重复 5 层
        6, 4, 6, 4, 6, 4         -> 周期 2，重复 6 层
    吸附物只会出现在顶部一两层，破坏这个重复。返回 (周期 p, 前缀层数 m)。
    要求至少重复两个完整周期；允许 ±20%（至少 ±1 个原子）的松弛偏差。
    """
    n = len(counts)
    best_p, best_m = 1, 0
    for p in range(1, max_period + 1):
        if n < 2 * p:
            continue
        m = 0
        for i in range(n):
            ref = counts[i % p]
            tol = max(1, int(round(tol_frac * max(ref, 1))))
            if abs(counts[i] - ref) > tol:
                break
            m = i + 1
        if m >= 2 * p and (m > best_m or (m == best_m and p < best_p)):
            best_p, best_m = p, m
    return best_p, best_m


def classify_slab_and_molecule(cart, elements, counts, axis_idx=2, layer_tol=0.5):
    """把原子分成基底与分子。

    判据 —— 基底沿真空轴是**周期排列**的：

    1. 沿真空轴分层，得到每层原子数，例如 8,8,8,8,8,1,2；
    2. 从底部起找最长的周期前缀（周期 1/2/3…，至少重复两个完整周期），
       这一段就是基底 —— 8,8,8,8,8 是周期 1、重复 5 层；
       6,4,6,4 这种交替层也能识别为周期 2；
    3. 前缀之后再往上的原子全部是分子（吸附物破坏了周期性）。

    这样不依赖层间距（bcc(110) 的 2.1 Å、台阶面都没问题），也不依赖元素
    （H2O/TiO2 共用的 O 也能正确归到分子）。
    返回 dict(slab_mask, mol_mask, slab_elements, mol_atoms, z_surface, layers)。
    """
    cart = np.asarray(cart, dtype=float)
    per_atom = expand_elements(elements, counts)
    z = cart[:, axis_idx]
    groups = detect_layer_groups(z, tol=layer_tol)
    n_atom = len(per_atom)
    layer_counts = [len(g[2]) for g in groups]

    p, m = periodic_prefix(layer_counts)
    if m < 1:
        # 退化（层数太少或完全不周期）：整块都当基底，不做分子识别
        m = len(groups)
        p = 1

    slab_mask = np.zeros(n_atom, dtype=bool)
    for _lo, _hi, idxs in groups[:m]:
        for i in idxs:
            slab_mask[i] = True
    mol_mask = ~slab_mask

    if m > 0:
        top_idxs = groups[m - 1][2]
        z_surface = float(np.mean(z[top_idxs])) if top_idxs else float(np.max(z))
    else:
        z_surface = float(np.max(z))

    slab_elements = sorted({per_atom[i] for i in range(n_atom) if slab_mask[i]})

    # 基底与分子各自独立编号，互不混用：
    #   基底 -> Ti1..Ti16, O1..O32
    #   分子 -> O1, H1, H2
    slab_labels = atom_labels(elements, counts, mask=slab_mask)
    mol_labels = atom_labels(elements, counts, mask=mol_mask)
    mol_atoms = [(i, mol_labels[i], per_atom[i]) for i in range(n_atom) if mol_mask[i]]
    return {
        "slab_mask": slab_mask,
        "mol_mask": mol_mask,
        "slab_elements": slab_elements,
        "slab_labels": slab_labels,
        "mol_labels": mol_labels,
        "mol_atoms": mol_atoms,
        "z_surface": z_surface,
        "layers": groups,
        "per_atom": per_atom,
        "period": p,
        "n_slab_layers": m,
        "layer_counts": layer_counts,
    }


def molecule_by_labels(cart, elements, counts, wanted_labels):
    """手工指定分子：按"元素+序号"标签精确挑选（如 O17 H1 H2）。

    标签沿用 atom_labels 的全局编号（每个元素各自从 1 开始，基底与分子共用同一套）。
    """
    cart = np.asarray(cart, dtype=float)
    per_atom = expand_elements(elements, counts)
    all_labels = atom_labels(elements, counts)
    want = {lab.strip() for lab in wanted_labels if lab.strip()}
    idxs = [i for i, lab in enumerate(all_labels) if lab in want]
    if not idxs:
        return None
    mol_mask = np.zeros(len(per_atom), dtype=bool)
    for i in idxs:
        mol_mask[i] = True
    slab_mask = ~mol_mask
    slab_labels = atom_labels(elements, counts, mask=slab_mask)
    mol_labels = atom_labels(elements, counts, mask=mol_mask)
    mol_atoms = [(i, mol_labels[i], per_atom[i]) for i in range(len(per_atom)) if mol_mask[i]]
    return {
        "slab_mask": slab_mask,
        "mol_mask": mol_mask,
        "slab_labels": slab_labels,
        "mol_labels": mol_labels,
        "mol_atoms": mol_atoms,
        "per_atom": per_atom,
        "all_labels": all_labels,
        "missing": sorted(want - {all_labels[i] for i in idxs}),
    }


def molecule_by_elements(cart, elements, counts, mol_elements, z_surface,
                         axis_idx=2, layer_tol=0.5):
    """手工指定分子：分子 = 元素在 mol_elements 里 **且** z 高于基底顶层 + layer_tol。

    基底与分子共元素时（H2O/TiO2 的 O）用它兜底：只把浮在基底之上的那些挑出来。
    """
    cart = np.asarray(cart, dtype=float)
    per_atom = expand_elements(elements, counts)
    z = cart[:, axis_idx]
    want = set(mol_elements)
    mol_mask = np.zeros(len(per_atom), dtype=bool)
    for i, el in enumerate(per_atom):
        if el in want and z[i] > z_surface + layer_tol:
            mol_mask[i] = True
    slab_mask = ~mol_mask
    slab_labels = atom_labels(elements, counts, mask=slab_mask)
    mol_labels = atom_labels(elements, counts, mask=mol_mask)
    mol_atoms = [(i, mol_labels[i], per_atom[i]) for i in range(len(per_atom)) if mol_mask[i]]
    return {
        "slab_mask": slab_mask,
        "mol_mask": mol_mask,
        "slab_labels": slab_labels,
        "mol_labels": mol_labels,
        "mol_atoms": mol_atoms,
        "per_atom": per_atom,
    }


def parse_distance_spec(text):
    """解析距离列表。

    支持：
      "2 3.5 0.1"      -> 2.0 .. 3.5 步长 0.1
      "2,2.1,2.2,2.5"  -> 手写列表
      "2.0"            -> 单个值
    返回 (列表, 描述字符串)；非法返回 (None, 错误信息)。
    """
    s = (text or "").strip()
    if not s:
        return None, "输入为空"
    nums = [float(x) for x in re.findall(r"[-+]?\d*\.?\d+", s)]
    if not nums:
        return None, "没有识别到数字"

    if len(nums) == 1:
        vals, desc = [nums[0]], f"单点 {nums[0]:.3f} Å"
    elif len(nums) == 2:
        lo, hi = sorted(nums)
        vals, desc = [lo, hi], f"两点 {lo:.3f}, {hi:.3f} Å"
    elif len(nums) == 3 and ("," not in s):
        lo, hi, step = nums
        if step <= 0:
            return None, "步长必须为正"
        lo, hi = sorted((lo, hi))
        n = int(round((hi - lo) / step)) + 1
        if n <= 0 or n > 200:
            return None, f"点数异常（{n}），请检查范围与步长"
        vals = [round(lo + k * step, 6) for k in range(n)]
        desc = f"{lo:.3f} → {hi:.3f} 步长 {step:.3f}，共 {len(vals)} 个"
    else:
        vals = sorted(set(round(v, 6) for v in nums))
        desc = f"手写列表，共 {len(vals)} 个"
    if any(v <= 0 for v in vals):
        return None, "距离必须为正数"
    return vals, desc


def shift_molecule(cart, mol_mask, delta, axis_idx=2, dx=0.0, dy=0.0):
    """把分子整体平移：沿真空轴 delta（距离），横向 (dx, dy)（对齐用）。

    刚性平移 —— 基底不动，分子内部相对位置不变。
    """
    out = np.array(cart, dtype=float, copy=True)
    lateral = [i for i in range(3) if i != axis_idx]
    out[mol_mask, axis_idx] += delta
    out[mol_mask, lateral[0]] += dx
    out[mol_mask, lateral[1]] += dy
    return out


def align_to_nearest_surface_atom(cart, slab_mask, z_surface, ref_index,
                                  axis_idx=2, layer_tol=1.0):
    """把参考原子横向对齐到"正下方最近的基底顶层原子"。

    只改横向（与真空轴垂直的两个分量），纵向由距离扫描控制。
    返回 (dx, dy, 表面原子索引)；找不到返回 None。

    注意 slab_mask 必须传**完整基底**（不是"被固定的那几层"），
    否则 N=1 时会拿埋在最底下的那一层当表面。
    """
    cart = np.asarray(cart, dtype=float)
    lateral = [i for i in range(3) if i != axis_idx]
    z = cart[:, axis_idx]
    top = [i for i in range(len(cart))
           if slab_mask[i] and z[i] >= float(z_surface) - layer_tol]
    if not top:
        top = [i for i in range(len(cart)) if slab_mask[i]]
    if not top:
        return None
    ref_lat = cart[ref_index, lateral]
    best = min(top, key=lambda i: float(np.hypot(*(cart[i, lateral] - ref_lat))))
    d = cart[best, lateral] - ref_lat
    return float(d[0]), float(d[1]), int(best)


def reference_atom(mol_atoms, cart, axis_idx=2):
    """未指定固定原子时，参考原子取分子中沿真空轴最低的原子。"""
    if not mol_atoms:
        return None
    return min(mol_atoms, key=lambda t: cart[t[0], axis_idx])


def molecule_surface_distance(cart, ref_index, z_surface, axis_idx=2):
    return float(cart[ref_index, axis_idx]) - float(z_surface)


def build_fixed_mask(slab_mask, fixed_mol_indices, total):
    mask = [bool(x) for x in slab_mask]
    for i in fixed_mol_indices:
        mask[i] = True
    return mask


def guess_ncore_from_slurm(script_path, max_ncore=4):
    """从作业脚本里读 MPI rank 数，给出一个安全且高效的 NCORE。

    NCORE 只能取"整除 rank 总数"的值（VASP 硬性要求），且不能大于 rank 数。
    这里取不超过 max_ncore 的最大 2 的幂因子：64 rank -> 4，2 rank -> 2，1 rank -> 1。
    """
    if script_path is None:
        return None
    try:
        text = Path(script_path).read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    ranks = None
    for pat in (r"-np\s+(\d+)", r"--ntasks=(\d+)", r"--ntasks\s+(\d+)"):
        m = re.search(pat, text)
        if m:
            ranks = int(m.group(1))
            break
    if ranks is None:
        m = re.search(r"SLURM_NTASKS\D*?(\d+)", text)
        if m:
            ranks = int(m.group(1))
    if not ranks or ranks < 1:
        return None
    best = 1
    n = 2
    while n <= max_ncore and ranks % n == 0:
        best = n
        n *= 2
    return best


def run_adsorb_workflow(args=None):
    """吸附距离扫描主流程。"""
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else None
    out_root = base_dir / target_folder if target_folder else base_dir

    print("\n" + "=" * 90)
    print(" 🧪 VASPFLOW ADSORB: 吸附构型距离扫描（固定基底 / 可选固定分子）")
    print("=" * 90)

    # 1) 结构文件：当前目录 POSCAR 优先，其次向上找
    src = base_dir / "POSCAR"
    if not src.exists() or src.stat().st_size == 0:
        src = find_ancestor_file(base_dir, "POSCAR", prefer_parent=True)
    if src is None:
        print("[-] 错误：找不到 POSCAR（当前目录与上级都没有）")
        return
    print(f"[*] 吸附模型来源: {src}")

    pos = read_poscar_full(src)
    cell, elements, counts = pos["cell"], pos["elements"], pos["counts"]
    cart = pos["cart"]
    total = len(cart)

    axis_idx, axis_name, max_gap = detect_vacuum_axis(cell, cart)
    print(f"[*] 真空轴: {axis_name.upper()} 轴（连续真空 {max_gap:.3f} Å），原子总数 {total}")

    info = classify_slab_and_molecule(cart, elements, counts, axis_idx)
    slab_mask, mol_mask = info["slab_mask"], info["mol_mask"]
    per_atom = info["per_atom"]
    mol_labels = info["mol_labels"]
    mol_atoms = info["mol_atoms"]
    z_surface = info["z_surface"]

    print(f"\n[+] 组成识别：")
    print(f"    • 基底元素   : {' '.join(info['slab_elements'])}")
    _lc = info.get("layer_counts", [])
    if _lc:
        _head = ",".join(str(x) for x in _lc[:info.get("n_slab_layers", 0)])
        print(f"    • 层原子数   : {','.join(str(x) for x in _lc)}"
              f"   （基底 {info.get('n_slab_layers', 0)} 层：{_head}，周期 {info.get('period', 1)}）")
    print(f"    • 基底原子数 : {int(slab_mask.sum())}")
    print(f"    • 分子原子   : {len(mol_atoms)} 个", end="")
    if mol_atoms:
        print("  ->  " + ", ".join(f"{lab}(z={cart[i, axis_idx]:.2f}Å)" for i, lab, _ in mol_atoms))
        print(f"    • 基底表面参考面: {axis_name.upper()} = {z_surface:.3f} Å（基底顶层平均）")
    else:
        print("  （没有识别到分子，将只做基底弛豫）")

    if mol_atoms:
        ans = input("\n  [?] 分子识别是否正确？(y/n, 回车默认 y): ").strip().lower() or "y"
        if ans != "y":
            _all_lab = atom_labels(elements, counts)
            high = [(i, _all_lab[i]) for i in range(total)
                    if cart[i, axis_idx] > z_surface + 0.2]
            print(f"  [*] 基底顶层（{z_surface:.3f} Å）之上的原子："
                  + (", ".join(lab for _, lab in high) if high else "（无）"))
            print("      可以给元素（如 `O H`，脚本只挑基底顶层之上的同种原子）")
            print("      也可以给精确标签（如 `O17 H1 H2`，按元素各自编号）")
            raw = input("  [?] 分子包含哪些原子: ").strip()
            if not raw:
                print("  [-] 没有输入，已取消")
                return
            toks = [t for t in raw.replace(",", " ").split() if t]
            if any(any(ch.isdigit() for ch in t) for t in toks):
                info2 = molecule_by_labels(cart, elements, counts, toks)
                if info2 is None:
                    print(f"  [-] 这些标签都不存在。可选：{' '.join(_all_lab[:12])} …")
                    return
                if info2.get("missing"):
                    print(f"  [!] 忽略不存在的标签：{' '.join(info2['missing'])}")
            else:
                els = [t.capitalize() for t in toks]
                els = [e[0].upper() + e[1:].lower() if len(e) > 1 else e.upper() for e in els]
                unknown = [e for e in els if e not in set(per_atom)]
                if unknown:
                    print(f"  [-] 结构里没有 {' '.join(unknown)}（现有：{' '.join(dict.fromkeys(per_atom))}）")
                    return
                info2 = molecule_by_elements(cart, elements, counts, els, z_surface, axis_idx)
                if not info2["mol_atoms"]:
                    print(f"  [-] 基底顶层之上没有 {' '.join(els)}，改用精确标签试试"
                          f"（可选：{' '.join(lab for _, lab in high)}）")
                    return
            mol_mask = info2["mol_mask"]
            slab_mask = info2["slab_mask"]
            mol_labels = info2["mol_labels"]
            mol_atoms = info2["mol_atoms"]
            print(f"  [√] 重新识别：基底 {int(slab_mask.sum())} 个原子，分子 {len(mol_atoms)} 个 -> "
                  + ", ".join(f"{lab}(z={cart[i, axis_idx]:.2f}Å)" for i, lab, _ in mol_atoms))

    # 2) 基底固定层数
    groups = info["layers"]
    print(f"\n  [*] 沿 {axis_name.upper()} 轴检出 【{len(groups)}】 个原子层")
    for li, (lo, hi, idxs) in enumerate(groups, 1):
        span = f"{lo:.3f} Å" if abs(hi - lo) < 1e-6 else f"{lo:.3f} ~ {hi:.3f} Å"
        print(f"       第 {li:>2d} 层: {span:<22s} 原子数 {len(idxs):>3d}")
    _full_slab_mask = np.asarray(slab_mask, dtype=bool).copy()   # 对齐时要用完整基底
    n_layer_raw = input(f"  [?] 固定基底底部层数 N (1-{len(groups)}, 回车默认 1): ").strip() or "1"
    n_layer = int(n_layer_raw) if n_layer_raw.isdigit() else 1
    n_layer = max(1, min(n_layer, len(groups)))
    # 按用户选定的层数**重建**基底固定掩码（classify 给的 slab_mask 是"全部基底候选"，
    # 直接沿用会把所有基底原子都固定住，层数选择就失效了）
    slab_mask = np.zeros(total, dtype=bool)
    for _lo, _hi, idxs in groups[:n_layer]:
        for i in idxs:
            if not mol_mask[i]:
                slab_mask[i] = True

    # 3) 分子固定方式
    fixed_mol_indices = []
    mol_mode = "0"
    ref_index = None
    if mol_atoms:
        print("\n  [?] 分子如何处理：")
        print("      [0] 完全不固定（基底固定，分子自由弛豫）")
        print("      [1] 固定整个分子（刚性保持，测单点/距离扫描常用）")
        print("      [2] 只固定分子中的指定原子")
        mol_mode = input("      请选择 (0/1/2, 回车默认 1): ").strip() or "1"

        if mol_mode == "1":
            fixed_mol_indices = [i for i, _lab, _el in mol_atoms]
        elif mol_mode == "2":
            mol_elements = sorted({el for _i, _lab, el in mol_atoms})
            print(f"\n  [*] 分子内元素种类: {' '.join(mol_elements)}")

            # 标签已经是"分子内编号"（O1/H1/H2），与基底编号（Ti1..Ti16、O1..O32）互相独立
            label2idx = {lab: i for i, lab, _el in mol_atoms}
            print("      可选原子: " + ", ".join(label2idx))

            attempts = 0
            while not fixed_mol_indices:
                attempts += 1
                if attempts > 5:
                    print("  [-] 连续 5 次没有匹配到原子，已中止（未生成任何目录）。")
                    print("      提示：也可以选 [0] 分子完全自由，或 [1] 固定整个分子。")
                    return
                wanted = input("  [?] 输入要固定的原子标签（空格或逗号分隔，"
                               "如 'O1' 或 'O1 H1'）: ").strip()
                if not wanted:
                    continue
                tokens = [t for t in re.split(r"[\s,]+", wanted.replace(",", " ")) if t]
                for t in tokens:
                    key = t.strip()
                    idx = label2idx.get(key)
                    if idx is None:
                        cand = [lab for lab in label2idx if lab.lower() == key.lower()]
                        idx = label2idx[cand[0]] if cand else None
                    if idx is None:
                        print(f"  [!] 未找到原子 '{t}'，可选: {', '.join(label2idx)}")
                    elif idx not in fixed_mol_indices:
                        fixed_mol_indices.append(idx)
            chosen = [lab for i, lab, _el in mol_atoms if i in fixed_mol_indices]
            print(f"      [√] 将固定分子中的: {', '.join(chosen)}")

        # 参考原子：优先用被固定的分子原子（取最低的那个），否则取分子最低原子
        if fixed_mol_indices:
            ref_index = min(fixed_mol_indices, key=lambda i: cart[i, axis_idx])
        else:
            ref_index = reference_atom(mol_atoms, cart, axis_idx)[0]
        ref_label = info["mol_labels"][ref_index]
        d0 = molecule_surface_distance(cart, ref_index, z_surface, axis_idx)
        print(f"\n  [*] 距离基准原子: {ref_label}（当前 {d0:.3f} Å 到基底表面参考面）")

        # 4) 距离序列
        print("\n  [?] 目标距离序列（分子参考原子到基底表面）")
        print("      范围写法: '2 3.5 0.1'   -> 2.0, 2.1, ... 3.5")
        print("      手写列表: '2,2.1,2.2,2.5'")
        spec = input("  [?] 输入距离 (回车默认沿用当前值): ").strip()
        if spec:
            targets, desc = parse_distance_spec(spec)
            if targets is None:
                print(f"[-] 距离解析失败: {desc}")
                return
        else:
            targets, desc = [round(d0, 6)], f"单点（当前值 {d0:.3f} Å）"
        print(f"      [√] {desc}")
        # 记录每个目标距离对应的刚性平移量
        shifts = [(t, t - d0) for t in targets]
    else:
        shifts = [(0.0, 0.0)]

    # 6.2) 横向对齐：把参考原子放到"正下方最近的基底顶层原子"正上方
    _dx = _dy = 0.0
    _align_target = None
    if mol_atoms:
        ans = input("\n  [?] 是否把参考原子横向对齐到正下方最近的表面原子？"
                    "(y/n, 回车默认 y): ").strip().lower() or "y"
        if ans == "y":
            got = align_to_nearest_surface_atom(cart, _full_slab_mask, z_surface,
                                                ref_index, axis_idx)
            if got is None:
                print("  [!] 没找到可对齐的表面原子，保持原位置")
            else:
                _dx, _dy, _align_target = got
                print(f"      [√] 对齐到基底 {info['slab_labels'][_align_target]}："
                      f"分子横向平移 dx={_dx:+.3f} Å, dy={_dy:+.3f} Å")
        else:
            print("      [√] 保持原始横向位置")

    # 5) 色散校正
    print("\n  [?] 是否开启色散校正（吸附能必需）:")
    for k, (_v, label) in VDW_OPTIONS.items():
        print(f"      [{k}] {label}")
    vdw_key = input("      请选择 (回车默认 1): ").strip() or "1"
    ivdw, vdw_label = VDW_OPTIONS.get(vdw_key, VDW_OPTIONS["1"])
    print(f"      [√] {vdw_label}")

    # 6) 电子/离子参数（继承母版，必要时覆盖）
    inherited_incar = find_ancestor_file(base_dir, "INCAR", prefer_parent=True)
    # POTCAR 是**组分绑定**的：必须与当前 POSCAR 的物种严格一致。
    # 只能取当前目录（吸附模型本身）的 POTCAR；没有就稍后用 vaspkit 就地生成。
    # ⚠️ 绝不能用上级干净 slab 的 POTCAR —— 物种数不同会让 VASP 报
    #    "number of potentials on File POTCAR incompatible with number of species"。
    potcar_src = (base_dir / "POTCAR") if (base_dir / "POTCAR").exists() else None
    kpoints_src = find_ancestor_file(base_dir, "KPOINTS", prefer_parent=True)
    slurm_src = find_ancestor_file(base_dir, "vasp_slurm.sh", prefer_parent=True)

    parent_lreal = (read_incar_value(inherited_incar, "LREAL") if inherited_incar else None) or "Auto"
    lreal_raw = input(f"\n  [?] LREAL (Auto/.FALSE./.TRUE., 回车沿用 {parent_lreal}): ").strip()
    lreal_val = lreal_raw or parent_lreal

    enc_suggest = potcar_recommended_encut(potcar_src) if potcar_src else None
    enc_raw = input(f"  [?] ENCUT (eV, 回车用 {'推荐 ' + str(enc_suggest) if enc_suggest else 'POTCAR 默认'}): ").strip()
    try:
        enc_val = int(float(enc_raw)) if enc_raw else enc_suggest
    except ValueError:
        enc_val = enc_suggest

    parent_ediffg = (read_incar_value(inherited_incar, "EDIFFG") if inherited_incar else None) or "-3E-02"
    ediffg_raw = input(f"  [?] EDIFFG（eV/Å，负值为力判据；含 H 建议 -0.01，回车沿用 {parent_ediffg}）: ").strip()
    ediffg_val = ediffg_raw or parent_ediffg

    submit_raw = input("\n  [?] 生成后是否立即批量提交？(y/n, 回车默认 y): ").strip().lower() or "y"

    # 6.35) 热启动种子：**只能来自同结构**的密度。
    #   CHGCAR 是与离子构型绑定的实空间电荷密度。母版 001/ 的 CHGCAR 是不含
    #   吸附分子的干净 slab —— 拿它当"含分子体系"的初始密度是错误的：网格上
    #   根本没有分子的电子，第一步的能量和力都会严重偏离。
    #   所以只认当前目录（吸附模型本身）的 CHGCAR/WAVECAR：它与各 d<距离>/
    #   是同一套原子，只是分子整体平移了几十到几百 meV 的距离。
    #   ⚠️ 绝不要用 find_ancestor_file 去上级找 CHGCAR。
    _seed_chgcar = (base_dir / "CHGCAR") if (base_dir / "CHGCAR").exists() else None
    _seed_wavecar = (base_dir / "WAVECAR") if (base_dir / "WAVECAR").exists() else None
    if _seed_chgcar is not None:
        print(f"  [*] 找到同结构的初始密度 {_seed_chgcar.name}，将作为 ICHARG=1 的初始猜测")

    # 6.4) 从母版作业脚本读 rank 数，算出安全的 NCORE（必须整除 rank 数）
    _ncore = guess_ncore_from_slurm(slurm_src)
    if _ncore:
        print(f"  [*] 从作业脚本推断 NCORE = {_ncore}（会随 rank 数自动适配，避免"
              f"CPU/GPU 切换时报 'NCORE must be a divisor'）")

    # 6.5) 基底金属判定：在循环外只问一次（否则每个距离目录都会重复提问）
    slab_is_metal = all(e not in NON_METALS for e in info["slab_elements"])
    _metal_sigma = resolve_metal_smearing(info["slab_elements"], slab_is_metal, {}, what="基底")

    # 6.45) 离子弛豫算法（吸附模型：自由度很少时建议准牛顿）
    _n_free_atoms = int(total - int(slab_mask.sum()) - len(fixed_mol_indices))

    # 零自由度是几乎肯定填错参数的信号（例如把层数填成全部层、又选"固定整个分子"）。
    # 这里直接停下来问，避免用户拿到一个 NSW=0 的单点作业还以为是弛豫。
    if _n_free_atoms <= 0:
        print(f"\n  [!] 当前设置下没有任何可自由弛豫的原子：")
        print(f"      总原子 {total} = 固定基底 {int(slab_mask.sum())}"
              f" + 固定分子 {len(fixed_mol_indices)}")
        print(f"      这通常会生成 NSW=0 / IBRION=-1 的**单点计算**，而不是结构优化。")
        print(f"      常见原因：基底层数填成了全部层，或分子选了「固定整个分子」。")
        ans = input("  [?] 仍按单点继续？(y/n, 回车默认 n 退回): ").strip().lower() or "n"
        if ans != "y":
            print("      已中止。请重跑并把层数/分子固定方式改小（例如 N=2 + 只固定贴面原子）。")
            return
    _ads_ibrion = ask_ibrion(default=suggest_ibrion(2, _n_free_atoms), isif=2,
                             n_free=_n_free_atoms,
                             note=f"本次自由原子 {max(_n_free_atoms, 0)} 个")

    # 6.9) 重复执行时：检测上一次的产物，询问是否清空后重新生成
    #      （默认清空 —— 否则残留的 WAVECAR/CHGCAR 会被新作业读取，或旧 OUTCAR
    #        让人误以为新作业已经跑完）
    _planned = [out_root / f"d{t:.2f}" for t, _d in shifts]
    _stale = [d for d in _planned
              if d.exists() and (any((d / n).exists() for n in VASP_OUTPUTS)
                                 or any(d.glob("vasp_*.out")) or any(d.glob("vasp_*.err")))]
    _overwrite = False
    if _stale:
        print(f"\n  [!] 有 {len(_stale)} 个目标目录已存在上一次运行的输出：")
        for d in _stale[:6]:
            print(f"      · {d.name}/")
        if len(_stale) > 6:
            print(f"      · ...（共 {len(_stale)} 个）")
        ans = input("  [?] 清空这些目录里的 VASP 输出后重新生成？(y/n, 回车默认 y): ").strip().lower() or "y"
        _overwrite = (ans == "y")
        if _overwrite:
            print("      [√] 将删除 OUTCAR/OSZICAR/WAVECAR/CHGCAR 等输出（输入文件会被重新生成）")
            print("      ⚠️ 如果这些目录里的作业还在跑，请先 scancel 再执行本命令")
        else:
            print("      [√] 保留原有输出，仅覆盖输入文件")
    # 提示：新距离列表里没有的旧 d*/ 目录不会自动删除
    _planned_names = {d.name for d in _planned}
    _extra = []
    if out_root.exists():
        _extra = [d.name for d in out_root.iterdir()
                  if d.is_dir() and re.fullmatch(r"d\d+\.\d+", d.name) and d.name not in _planned_names]
    if _extra:
        print(f"\n  [i] 另有 {len(_extra)} 个目录不在本次距离列表里，未作处理：{', '.join(sorted(_extra)[:8])}")
        print("      如需删除：rm -rf " + " ".join(sorted(_extra)[:8]))

    # 7) 生成各距离目录
    made = []
    for target, delta in shifts:
        # 永远建 d<距离>/ 子目录：即使只有 1 个距离也不能写到当前目录，
        # 否则会覆盖输入的 POSCAR（上一个版本这么做过，很危险）
        sub = out_root / f"d{target:.2f}"
        if _overwrite and sub.exists():
            # 整目录清空重建：旧的 POTCAR 也是组分绑定的（可能是干净 slab 的
            # 1 物种版本），只删 VASP 输出而保留 POTCAR 会让新作业继续用错文件。
            try:
                shutil.rmtree(sub)
            except OSError as exc:
                print(f"  [!] 清空 {sub} 失败: {exc}")
        sub.mkdir(parents=True, exist_ok=True)

        new_cart = shift_molecule(cart, mol_mask, delta, axis_idx, _dx, _dy)
        fixed_mask = build_fixed_mask(slab_mask, fixed_mol_indices, total)

        # POSCAR（Selective dynamics）
        write_selective_poscar(
            output_path=sub / "POSCAR",
            cell=cell,
            elements=elements,
            counts=counts,
            coords_cart=new_cart,
            fixed_mask=fixed_mask,
            comment=f"Adsorption d={target:.3f} A (ref {info['mol_labels'][ref_index] if mol_atoms else '-'})",
        )

        # KPOINTS / vasp_slurm.sh 继承（这两个与组分无关）
        for name, srcdir in (("KPOINTS", kpoints_src), ("vasp_slurm.sh", slurm_src)):
            if srcdir is not None and Path(srcdir).resolve() != (sub / name).resolve():
                shutil.copy2(srcdir, sub / name)

        # POTCAR：只能来自同结构，否则就地用 vaspkit(103) 生成，并校验物种数
        # POTCAR 一律在目标目录用 vaspkit(103) 生成 —— 它是组分绑定的，
        # 复制上级的（可能是干净 slab 的 1 物种版本）会直接让作业失败。
        potcar_dst = sub / "POTCAR"
        try:
            subprocess.run(["vaspkit"], cwd=sub, input="103\n", text=True,
                           capture_output=True, timeout=180)
        except Exception as exc:
            print(f"  [!] 调用 vaspkit 生成 POTCAR 失败: {exc}")
        # 统计 POTCAR 里的物种数：优先数 TITEL（标准写法），退化时数 PAW 头
        def _count_species(text):
            lines = text.splitlines()
            n = sum(1 for ln in lines if ln.strip().startswith("TITEL"))
            if n:
                return n
            return sum(1 for ln in lines
                       if re.match(r"^\s*(PAW|TITEL)\b", ln) and "ENMAX" not in ln)
        n_titel = 0
        if potcar_dst.exists():
            try:
                n_titel = _count_species(potcar_dst.read_text(encoding="utf-8", errors="ignore"))
            except OSError:
                n_titel = 0
        if n_titel != len(elements):
            print(f"  [!] {sub.name}: POTCAR 物种数 {n_titel} 与 POSCAR 的 {len(elements)} 不一致，"
                  f"跳过提交（否则 VASP 会报 'number of potentials incompatible'）")
            print(f"      请在该目录确认 POTCAR（可手工运行 vaspkit 103 生成）")
            continue

        # 用**同结构**的 CHGCAR/WAVECAR 热启动（每个距离目录各复制一份，互不影响）
        for _name, _seed in (("CHGCAR", _seed_chgcar), ("WAVECAR", _seed_wavecar)):
            if _seed is None:
                continue
            try:
                shutil.copy2(_seed, sub / _name)
            except OSError as exc:
                print(f"  [!] 复制 {_name} 失败: {exc}")

        # INCAR：继承母版后覆盖表面相关项
        incar_dst = sub / "INCAR"
        if inherited_incar is not None:
            shutil.copy2(inherited_incar, incar_dst)
        else:
            incar_dst.touch()

        overrides = {
            "IBRION": _ads_ibrion,
            "ISIF": 2,
            "NSW": 500,
            "EDIFF": "1E-05",
            "EDIFFG": ediffg_val,
            "ISYM": 0,
            "LREAL": lreal_val,
        }
        # 偶极修正只对非金属基底有意义：金属平板会屏蔽这个人为电势台阶，
        # VASP 会给出沿真空轴的巨大非物理力（实测六方 Ti 顶层原子被推 -43.8 Å）。
        # 基底全金属时不设 LDIPOL/IDIPOL，并把母版里可能存在的旧设置注掉。
        _ads_substrate_els = {per_atom[i] for i in range(len(per_atom)) if slab_mask[i]}
        _ads_metal_substrate = (bool(_ads_substrate_els)
                                and all(e not in NON_METALS for e in _ads_substrate_els))
        if not _ads_metal_substrate:
            overrides["LDIPOL"] = ".TRUE."
            overrides["IDIPOL"] = axis_idx + 1
        if enc_val:
            overrides["ENCUT"] = enc_val
        if ivdw is not None:
            overrides["IVDW"] = ivdw
        if _ncore:
            overrides["NCORE"] = _ncore
        if _seed_chgcar is not None:
            overrides["ICHARG"] = 1
        if _seed_wavecar is not None:
            overrides["ISTART"] = 1
        if _metal_sigma is not None:
            overrides["ISMEAR"] = 1
            overrides["SIGMA"] = f"{_metal_sigma:g}"
            # 金属 slab 的混合与算法：默认 ALGO=Fast + AMIX=0.4 + Kerker(BMIX=1)
            # 会让 SCF 电荷剧烈震荡（能量来回摆几百 eV）。改用 Normal + 硬混合，
            # 并关掉 Kerker（它假设均匀电子气，对 slab/界面不适用）。
            overrides.setdefault("ALGO", "Normal")
            overrides["ALGO"] = "Normal"
            overrides["AMIX"] = 0.2
            overrides["BMIX"] = 0.0001

        # 全固定保护：没有任何可动原子时，弛豫毫无意义（力判据永远不满足，
        # 会白跑几百个离子步）。自动降级为静态单点计算。
        if sum(fixed_mask) >= total:
            overrides["IBRION"] = -1
            overrides["NSW"] = 0
            print(f"  [!] 所有 {total} 个原子都被固定（零自由度）-> 自动改为单点计算"
                  f"（IBRION=-1, NSW=0）")

        smart_modify_incar(incar_dst, overrides,
                           to_disable=["LDIPOL", "IDIPOL"] if _ads_metal_substrate else [])
        made.append((target, sub))
        print(f"\n  [√] 已生成 {sub}/  （距离 {target:.3f} Å，分子平移 {delta:+.3f} Å，"
              f"固定 {sum(fixed_mask)}/{total} 个原子，IVDW={ivdw}）")

    print(f"\n[√] 共生成 {len(made)} 个构型目录 → {out_root.resolve()}")

    # 8) 批量提交
    if submit_raw == "y":
        jobs = []
        for target, sub in made:
            script = sub / "vasp_slurm.sh"
            if not script.exists():
                print(f"  [!] {sub} 缺少 vasp_slurm.sh，跳过提交")
                continue
            job_id = TaskSubmitter.submit_job(sub, "vasp_slurm.sh",
                                              desc=f"Adsorb d={target:.2f}A")
            jobs.append((target, sub.name, job_id))
        if jobs:
            print(f"\n[√] 已提交 {len(jobs)} 个作业：")
            for target, name, jid in jobs:
                print(f"    · {name:<12s} d={target:.2f} Å  -> Job {jid}")
