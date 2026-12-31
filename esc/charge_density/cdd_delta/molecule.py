# -*- coding: utf-8 -*-
"""分子识别（按共价连接性找结构里所有符合化学式的分子）。

从 cdd_delta/workflow.py 拆出，供 `cdd --task=molecule` 使用；`--bond-tolerance`
控制成键判据（默认 1.0：含 H 键 1.25 Å，其它键 1.12×(r_i+r_j)）。
"""

import numpy as np


COVALENT_RADII = {
    "H": 0.31, "C": 0.76, "N": 0.71, "O": 0.66, "F": 0.57, "Na": 1.66,
    "P": 1.07, "S": 1.05, "Cl": 1.02, "K": 2.03, "Ca": 1.76, "Sc": 1.70,
    "Ti": 1.60, "V": 1.53, "Cr": 1.39, "Mn": 1.39, "Fe": 1.32, "Co": 1.26,
    "Ni": 1.24, "Cu": 1.32, "Zn": 1.22, "Ga": 1.22, "Ge": 1.20, "As": 1.19,
    "Se": 1.20, "Br": 1.20, "In": 1.42, "Sn": 1.39, "Sb": 1.39, "Te": 1.38,
    "I": 1.39,
    # 镧系 / 锕系（Cordero 等共价半径近似值，用于成键判据；缺失会退回过小的 1.5 Å）
    "La": 2.07, "Ce": 1.96, "Pr": 2.03, "Nd": 2.01, "Pm": 1.99, "Sm": 1.98,
    "Eu": 1.98, "Gd": 1.96, "Tb": 1.94, "Dy": 1.92, "Ho": 1.92, "Er": 1.89,
    "Tm": 1.90, "Yb": 1.87, "Lu": 1.87,
    "Ac": 2.15, "Th": 2.06, "Pa": 2.00, "U": 1.96, "Np": 1.90, "Pu": 1.87,
    "Am": 1.80, "Cm": 1.69, "Bk": 1.68, "Cf": 1.68, "Es": 1.65, "Fm": 1.67,
    "Md": 1.73, "No": 1.76, "Lr": 1.61,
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


def _bond_cut(el1, el2, tolerance=1.0):
    """成键判据（Å）：含 H 的键严格限制在 1.25 Å 内，避免把氢键算成共价键。"""
    if "H" in (el1, el2):
        base = 1.25
    else:
        base = (COVALENT_RADII.get(el1, 1.5) + COVALENT_RADII.get(el2, 1.5)) * 1.12
    return base * max(0.2, float(tolerance))


def find_molecules(cell, per_atom, cart, formula, tolerance=1.0, log=None):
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
            if _min_dist(cell, cart, i, j) <= _bond_cut(per_atom[i], per_atom[j], tolerance):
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


def _molecule_split(calc_dir, cell, per_atom, cart, formula, log=print, tolerance=1.0):
    """按化学式识别所有分子 -> (宿主元素/计数/坐标, 分子元素/计数/坐标, 分子原子序号)。

    宿主 = 不在任何分子里的原子；分子 = 所有识别到的分子原子（按原顺序）。
    """
    import numpy as np

    mols = find_molecules(cell, per_atom, cart, formula, tolerance=tolerance, log=log)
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
