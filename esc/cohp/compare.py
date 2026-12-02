# -*- coding: utf-8 -*-
"""cohp compare —— 两个 COHP 结果的对比汇总。

流程：
    1. 选两个目录（如 nfpp/cohp 与 nfpp_In/cohp）
    2. 读各自的 CONTCAR/POSCAR，把两套原子一一对应（按元素 + 最近距离）
       · 掺杂元素（对方结构里没有的元素）直接跳过
       · 被取代掉的原子（本方多出来的）也跳过
    3. 从各自的 cohp_pairs.csv / coop_pairs.csv / cobi_pairs.csv 取积分值，
       按"对应的键"配对
    4. 在当前目录输出：
         cohp_compare.csv   对应键相邻列 + Δ
         cohp_compare.png   两条点线图叠在一起
         coop/cobi_compare.* （有数据时同样输出）
         cohp_compare.md    说明与统计
"""

import csv
import math
from pathlib import Path

import numpy as np

KINDS = (
    ("ICOHP", "cohp_pairs.csv", "cohp_compare"),
    ("ICOP", "coop_pairs.csv", "coop_compare"),
    ("ICOBI", "cobi_pairs.csv", "cobi_compare"),
)


# --------------------------------------------------------------------------
# 结构读取与原子映射
# --------------------------------------------------------------------------
def _read_structure(folder: Path):
    """读目录里的 CONTCAR / POSCAR -> (cell, elements, counts, cart)。"""
    from esc.work_function.wf import read_poscar_geometry

    for name in ("CONTCAR", "POSCAR"):
        p = folder / name
        if p.is_file() and p.stat().st_size > 0:
            cell, elements, counts, cart = read_poscar_geometry(p)
            if cell is not None and cart is not None:
                cell = np.asarray(cell, dtype=float)
                cart = np.asarray(cart, dtype=float)
                if cart.ndim == 2 and cart.shape[0] == 3 and cart.shape[1] != 3:
                    cart = cart.T          # 3×N -> N×3
                return cell, list(elements), [int(c) for c in counts], cart
    return None


def _per_atom(elements, counts):
    out = []
    for el, c in zip(elements, counts):
        out.extend([el] * int(c))
    return out


def _min_image_dist(cell, d):
    """PBC 下的最小像距离（d 为任意笛卡尔差向量）。"""
    inv = np.linalg.inv(cell)
    frac = d @ inv
    frac -= np.round(frac)
    return float(np.linalg.norm(frac @ cell))


def map_atoms(cell, els_a, cart_a, els_b, cart_b, max_disp=1.6):
    """把结构 B 的原子映射到 A 上（同元素 + 最近距离）。

    返回 (mapping, dopants, removed)：
        mapping  dict  idxB(0基) -> idxA(0基)
        dopants  list  B 里没有匹配到的原子（掺杂/多余）
        removed  list  A 里没被匹配到的原子（被取代掉）
    """
    n_a, n_b = len(els_a), len(els_b)
    candidates = []
    for ib, el in enumerate(els_b):
        for ia in range(n_a):
            if els_a[ia] != el:
                continue
            d = _min_image_dist(cell, np.asarray(cart_b[ib]) - np.asarray(cart_a[ia]))
            if d <= max_disp:
                candidates.append((d, ib, ia))
    candidates.sort()

    mapping, used_b, used_a = {}, set(), set()
    for d, ib, ia in candidates:
        if ib in used_b or ia in used_a:
            continue
        mapping[ib] = ia
        used_b.add(ib)
        used_a.add(ia)

    dopants = [ib for ib in range(n_b) if ib not in mapping]
    removed = [ia for ia in range(n_a) if ia not in used_a]
    return mapping, dopants, removed


# --------------------------------------------------------------------------
# 积分值读取
# --------------------------------------------------------------------------
def _load_pairs(folder: Path, csv_name: str, kind: str):
    """读 pairs CSV -> ({(i,j): value}, {index: 'Fe17'})，索引是 1 基。"""
    p = folder / csv_name
    if not p.is_file() or p.stat().st_size == 0:
        return {}, {}
    try:
        rows = list(csv.reader(p.read_text(encoding="utf-8").splitlines()))
    except OSError:
        return {}, {}
    if len(rows) < 2:
        return {}, {}
    head, body = rows[0], rows[1:]
    val_idx = None
    for i in range(len(head) - 1, 1, -1):
        try:
            float(body[0][i])
            val_idx = i
            break
        except (ValueError, IndexError):
            continue
    if val_idx is None:
        return {}, {}

    import re
    pat = re.compile(r"^([A-Z][a-z]?)(\d+)$")
    bonds, labels = {}, {}
    for r in body:
        m1, m2 = pat.match(r[0].strip()), pat.match(r[1].strip())
        if not (m1 and m2):
            continue
        i, j = int(m1.group(2)), int(m2.group(2))
        labels[i] = r[0].strip()
        labels[j] = r[1].strip()
        try:
            val = float(r[val_idx])
        except (ValueError, IndexError):
            continue
        bonds[(min(i, j), max(i, j))] = val
    return bonds, labels


# --------------------------------------------------------------------------
# 对比表与图
# --------------------------------------------------------------------------
def _central_key(label):
    import re
    m = re.match(r"^([A-Z][a-z]?)(\d+)$", label or "")
    return (m.group(1), int(m.group(2))) if m else (label, 0)


def describe_dopants(cell, per_a, cart_a, per_b, cart_b, mapping, dopants, removed,
                     fallback=3.0):
    """指出 B 里每个掺杂原子最可能取代了 A 的哪个原子。

    优先在 A 的"无对应"原子里找最近的；都太远（> fallback Å）就退而取
    全结构里最近的 A 原子，并标注是"最近邻"而非"被取代"。
    返回 [{'dopant': 'In6', 'target': 'Fe28', 'dist': 0.51, 'kind': 'substituted'}]。
    """
    out = []
    for ib in dopants:
        best = None
        for ia in (removed or range(len(per_a))):
            d = _min_image_dist(cell, np.asarray(cart_b[ib]) - np.asarray(cart_a[ia]))
            if best is None or d < best[0]:
                best = (d, ia)
        if best is None:
            continue
        d, ia = best
        kind = "substituted" if (removed and ia in removed and d <= fallback) else "nearest"
        out.append({
            "dopant": f"{per_b[ib]}{ib + 1}",
            "target": f"{per_a[ia]}{ia + 1}",
            "dist": d,
            "kind": kind,
        })
    return out


def build_comparison(dir_a: Path, dir_b: Path, kind: str, csv_name: str):
    """返回 (rows, note)。rows 每项：dict(bondA, bondB, valA, valB, delta)。"""
    st_a, st_b = _read_structure(dir_a), _read_structure(dir_b)
    if st_a is None or st_b is None:
        return [], "缺少 CONTCAR/POSCAR，无法做原子对应", []
    cell_a, el_a, ct_a, cart_a = st_a
    cell_b, el_b, ct_b, cart_b = st_b

    per_a, per_b = _per_atom(el_a, ct_a), _per_atom(el_b, ct_b)
    mapping, dopants, removed = map_atoms(cell_a, per_a, cart_a, per_b, cart_b)

    bonds_a, lab_a = _load_pairs(dir_a, csv_name, kind)
    bonds_b, lab_b = _load_pairs(dir_b, csv_name, kind)
    if not bonds_a and not bonds_b:
        return [], f"两边都没有 {csv_name}", []

    # B 的键 -> A 的键（1 基索引 + 1 -> 0 基）
    b2a = {}
    for (i, j), val in bonds_b.items():
        ai, aj = mapping.get(i - 1), mapping.get(j - 1)
        if ai is None or aj is None:
            continue          # 涉及掺杂/缺失原子，跳过
        b2a[(min(ai, aj) + 1, max(ai, aj) + 1)] = val

    rows = []
    for key in sorted(bonds_a, key=lambda k: (_central_key(lab_a.get(k[0], "")),
                                             _central_key(lab_a.get(k[1], "")))):
        i, j = key
        va = bonds_a[key]
        vb = b2a.get(key)
        la = f"{lab_a.get(i, i)}-{lab_a.get(j, j)}"
        lb = f"{lab_b.get(mapping_inv(mapping, i), i)}-{lab_b.get(mapping_inv(mapping, j), j)}" \
            if vb is not None else ""
        rows.append({
            "bondA": la, "bondB": lb or la,
            "valA": va, "valB": vb,
            "delta": (vb - va) if vb is not None else None,
        })

    dop_info = describe_dopants(cell_a, per_a, cart_a, per_b, cart_b,
                                mapping, dopants, removed)
    note = (f"映射 {len(mapping)} 个原子；B 中跳过 {len(dopants)} 个掺杂/多余原子"
            f"（{', '.join(per_b[k] for k in dopants[:6])}{'…' if len(dopants) > 6 else ''}）；"
            f"A 中 {len(removed)} 个原子无对应")
    return rows, note, dop_info


def mapping_inv(mapping, idx_a):
    """A 的 1 基索引 -> B 的 1 基索引（找不到返回原值）。"""
    for ib, ia in mapping.items():
        if ia == idx_a - 1:
            return ib + 1
    return idx_a


def write_table(rows, out_csv: Path, kind: str):
    with open(out_csv, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow([f"bond_A", f"{kind}_A", f"bond_B", f"{kind}_B", f"delta({kind})"])
        for r in rows:
            vb = "" if r["valB"] is None else f"{r['valB']:.6f}"
            dd = "" if r["delta"] is None else f"{r['delta']:.6f}"
            w.writerow([r["bondA"], f"{r['valA']:.6f}", r["bondB"], vb, dd])
    return len(rows)


def plot_comparison(rows, out_png: Path, kind: str, label_a="A", label_b="B", dpi=300):
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False, "未安装 matplotlib"

    rows = [r for r in rows if r["valB"] is not None]
    if not rows:
        return False, "没有可对比的键（两套结构没有公共键）"

    xs = list(range(1, len(rows) + 1))
    va = [r["valA"] for r in rows]
    vb = [r["valB"] for r in rows]

    fig, ax = plt.subplots(figsize=(max(7.0, 0.16 * len(xs) + 3.0), 4.6))
    ax.plot(xs, va, "-o", color="#1f77b4", lw=1.2, ms=4.0,
            markerfacecolor="white", label=label_a)
    ax.plot(xs, vb, "-s", color="#d62728", lw=1.2, ms=3.6,
            markerfacecolor="white", label=label_b)
    ax.axhline(0.0, color="k", lw=0.6)

    # 按中心原子分组画分隔线
    groups = []
    for k, r in enumerate(rows):
        key = _central_key(r["bondA"].split("-")[0])
        g = f"{key[0]}{key[1]}"
        if not groups or groups[-1][0] != g:
            groups.append([g, k])
    if len(groups) > 1:
        for _g, idx in groups[1:]:
            ax.axvline(idx + 0.5, color="0.8", lw=0.6, ls="--", zorder=0)
        for k, (g, idx) in enumerate(groups):
            end = groups[k + 1][1] if k + 1 < len(groups) else len(xs)
            ax.text((idx + 1 + end) / 2.0, 1.005, g, transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=6.5, fontweight="bold")

    ax.set_xticks(xs)
    ax.set_xticklabels([r["bondA"] for r in rows], rotation=90, fontsize=5.2)
    ax.set_xlim(0.4, len(xs) + 0.6)
    ax.set_ylabel(kind, fontsize=9, fontweight="bold")
    ax.set_xlabel("Bond (matched pairs, grouped by central atom)", fontsize=9, fontweight="bold")
    ax.set_title(f"{kind}: {label_a} vs {label_b}", fontsize=10, pad=22)
    ax.legend(fontsize=8, frameon=False, ncol=2, loc="lower right")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.tick_params(axis="y", labelsize=8)
    fig.tight_layout()
    out_png.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(out_png, dpi=dpi)
    plt.close(fig)
    return True, f"{out_png.name}（{len(rows)} 对键）"


# --------------------------------------------------------------------------
# 交互入口
# --------------------------------------------------------------------------
def _ask(prompt, default=""):
    try:
        got = input(prompt).strip()
    except (EOFError, KeyboardInterrupt):
        print()
        return default
    return got or default


def run_cohp_compare_workflow(args=None):
    """cohp compare [目录A] [目录B] —— 两个 COHP 结果的汇总对比。"""
    args = [a for a in (args or []) if not a.startswith("-")]
    print("\n" + "=" * 88)
    print(" 🔀 VASPFLOW COHP COMPARE: 两个结构的 COHP 汇总对比")
    print("=" * 88)

    dir_a = Path(args[0]).expanduser() if len(args) >= 1 else Path(_ask("  [?] 结构A的 cohp 目录（如 nfpp/cohp）: ", "."))
    dir_b = Path(args[1]).expanduser() if len(args) >= 2 else Path(_ask("  [?] 结构B的 cohp 目录（如 nfpp_In/cohp）: ", "."))
    if not dir_a.is_dir():
        print(f"[-] 目录不存在: {dir_a}")
        return 1
    if not dir_b.is_dir():
        print(f"[-] 目录不存在: {dir_b}")
        return 1

    label_a, label_b = dir_a.resolve().parent.name or str(dir_a), dir_b.resolve().parent.name or str(dir_b)
    out_dir = Path(".").resolve()
    print(f"\n  A = {dir_a}   ({label_a})")
    print(f"  B = {dir_b}   ({label_b})")
    print(f"  输出到: {out_dir}")

    made, any_done = [], False
    dop_sites = []
    for kind, csv_name, stem in KINDS:
        rows, note, dop_info = build_comparison(dir_a, dir_b, kind, csv_name)
        if not rows:
            if "都没有" not in note:
                print(f"  [!] {kind}: {note}")
            continue
        any_done = True
        print(f"\n  [{kind}] {note}")
        if dop_info:
            for d in dop_info:
                tag = "取代了" if d["kind"] == "substituted" else "最近邻为"
                print(f"        掺杂位点: {d['dopant']} (B) {tag} {d['target']} (A)，"
                      f"距离 {d['dist']:.2f} Å")
            if kind == "ICOHP":
                dop_sites = dop_info
        table = out_dir / f"{stem}.csv"
        n = write_table(rows, table, kind)
        print(f"  [√] {table.name}（{n} 对键）")
        ok, msg = plot_comparison(rows, out_dir / f"{stem}.png", kind, label_a, label_b)
        if ok:
            print(f"  [√] {msg}")
            made += [table, out_dir / f"{stem}.png"]
        else:
            print(f"  [!] {msg}")

    # Markdown 汇总
    md = out_dir / "cohp_compare.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# COHP 对比：{label_a} vs {label_b}\n\n")
        f.write(f"- A: `{dir_a}`\n- B: `{dir_b}`\n\n")
        if dop_sites:
            f.write("## 掺杂位点\n\n")
            f.write("| B 中原子 | 对应 A 中原子 | 距离 (Å) | 判定 |\n|---|---|---|---|\n")
            for d in dop_sites:
                tag = "取代" if d["kind"] == "substituted" else "最近邻"
                f.write(f"| {d['dopant']} | {d['target']} | {d['dist']:.2f} | {tag} |\n")
            f.write("\n")
        for kind, csv_name, stem in KINDS:
            table = out_dir / f"{stem}.csv"
            if table.is_file():
                f.write(f"- `{stem}.csv` / `{stem}.png`（{kind}）\n")
    if any_done:
        made.append(md)
        print(f"\n  [√] {md.name}")
        print("\n  CSV 列：bond_A | <kind>_A | bond_B | <kind>_B | delta")
        print("  点线图：蓝点=结构A，红方=结构B，横轴为对应的键（按中心原子分组）")
    else:
        print("\n  [!] 两个目录都没有可用的 COHP 积分数据（缺 cohp_pairs.csv 等）")
    print("=" * 88)
    return 0 if any_done else 1
