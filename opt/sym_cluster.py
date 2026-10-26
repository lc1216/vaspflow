# -*- coding: utf-8 -*-
"""不等价原子团的几何筛选 + 多元共掺杂组合枚举（纯 Python 内核）。

为什么单独成模块
----------------
`opt/sym.py` 依赖 spglib / ase，没装科学栈的机器上无法单测；这里只吃
「晶胞矩阵 + 笛卡尔坐标 + 每组等价原子的原子索引」这些朴素数据，
所有几何与组合逻辑都能离线断言（见 ``samples/run_sym_cluster_samples.py``）。

术语
----
* 等价类（class）：空间群下互相等价的一组原子，如 Al 的 1,5,9,13 号；
* 代表原子（representative）：从每个等价类里挑出的那一个原子；
* 团（cluster）：k 个等价类，各自取一个代表原子后彼此靠得最近的那一组。

"最近"的判据
------------
给定 k 个等价类，枚举「每类取一个原子」的全部组合，取
**两两最小镜像距离之和最小**的那一组（并列时再比最大距离）。
因此对结果里的任意一个原子，换成它同类里的其它等价原子，总距离都只会变大
——这正是需求里描述的性质。
"""
from itertools import combinations, permutations, product

__all__ = [
    "invert3", "mic_distance", "class_min_distance", "best_representatives",
    "rank_clusters", "describe_cluster", "enumerate_patterns", "pattern_label",
    "equivalent_members", "bridge_map", "is_bridged", "describe_bridges",
    "bridge_neighbors", "enumerate_bridge_chains",
]


# --------------------------------------------------------------------------- #
# 基础线性代数 / 最小镜像距离
# --------------------------------------------------------------------------- #
def invert3(m):
    """3×3 矩阵求逆（不用 numpy）；奇异矩阵抛 ValueError"""
    a, b, c = m[0]
    d, e, f = m[1]
    g, h, i = m[2]
    det = a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)
    if abs(det) < 1e-12:
        raise ValueError("晶胞矩阵不可逆（体积为 0），请检查结构")
    return [
        [(e * i - f * h) / det, (c * h - b * i) / det, (b * f - c * e) / det],
        [(f * g - d * i) / det, (a * i - c * g) / det, (c * d - a * f) / det],
        [(d * h - e * g) / det, (b * g - a * h) / det, (a * e - b * d) / det],
    ]


def _frac_from_cart(cart, cell_inv):
    """笛卡尔 → 分数坐标（cell 的行是晶格矢量，即 r = f · cell）"""
    return [sum(cart[j] * cell_inv[j][i] for j in range(3)) for i in range(3)]


def _cart_from_frac(frac, cell):
    """分数 → 笛卡尔坐标"""
    return [sum(frac[i] * cell[i][j] for i in range(3)) for j in range(3)]


def _norm(v):
    return (v[0] ** 2 + v[1] ** 2 + v[2] ** 2) ** 0.5


def mic_distance(p1, p2, cell, cell_inv=None):
    """两点最小镜像距离（Å）。跨周期边界的近邻必须按 MIC 算，否则会误判成很远。"""
    if cell_inv is None:
        cell_inv = invert3(cell)
    d_cart = [p1[i] - p2[i] for i in range(3)]
    d_frac = _frac_from_cart(d_cart, cell_inv)
    d_frac = [x - round(x) for x in d_frac]
    return _norm(_cart_from_frac(d_frac, cell))


def class_min_distance(members_a, members_b, cart, cell, cell_inv=None):
    """两个等价类之间的最短原子间距（遍历全部成员对，取最小值）"""
    if cell_inv is None:
        cell_inv = invert3(cell)
    best = None
    for ia in members_a:
        for ib in members_b:
            d = mic_distance(cart[ia], cart[ib], cell, cell_inv)
            if best is None or d < best:
                best = d
    return best if best is not None else float("inf")


# --------------------------------------------------------------------------- #
# 等价类 / 代表原子
# --------------------------------------------------------------------------- #
def equivalent_members(eq_atoms, symbols, element=None):
    """把 spglib 的 ``equivalent_atoms`` 汇总成等价类。

    ``eq_atoms[i]`` 是原子 i 所属等价类的代表编号。返回
    ``[{ 'eq_id', 'members' }, ...]``，按类内第一个原子出现顺序排列。
    """
    classes = {}
    order = []
    for idx, sym in enumerate(symbols):
        if element is not None and sym != element:
            continue
        eid = int(eq_atoms[idx])
        if eid not in classes:
            classes[eid] = {"eq_id": eid, "members": []}
            order.append(eid)
        classes[eid]["members"].append(idx)
    return [classes[eid] for eid in order]


def _pairwise_stats(indices, cart, cell, cell_inv):
    """一组原子的两两 MIC 距离：返回 (总和, 最大值, [(i, j, d), ...])"""
    total, worst, pairs = 0.0, 0.0, []
    for i, j in combinations(indices, 2):
        d = mic_distance(cart[i], cart[j], cell, cell_inv)
        total += d
        worst = max(worst, d)
        pairs.append((i, j, d))
    return total, worst, pairs


def best_representatives(members_per_class, cart, cell, max_product=200000):
    """从每个等价类里各挑一个原子，使团内两两距离之和最小。

    * 组合数不超过 ``max_product``：**穷举**，得到全局最优；
    * 否则：从"各类中心"出发做坐标下降，得到局部最优（仍满足"换任何一个都会更远"）。

    返回 ``{'reps', 'total', 'max', 'pairs', 'method'}``。
    """
    if not members_per_class:
        return {"reps": [], "total": 0.0, "max": 0.0, "pairs": [], "method": "trivial"}
    cell_inv = invert3(cell)

    work = 1
    for members in members_per_class:
        work *= max(1, len(members))

    if work <= max_product:
        best = None
        for combo in product(*members_per_class):
            total, worst, pairs = _pairwise_stats(combo, cart, cell, cell_inv)
            if best is None or (total, worst) < (best["total"], best["max"]):
                best = {"reps": list(combo), "total": total, "max": worst,
                        "pairs": pairs, "method": "exact"}
        return best

    # 组合太多：先取"离各类共同中心最近"的成员当起点，再逐类坐标下降
    centroid = [sum(cart[i][k] for members in members_per_class for i in members)
                / sum(len(m) for m in members_per_class) for k in range(3)]
    reps = []
    for members in members_per_class:
        reps.append(min(members, key=lambda i: mic_distance(cart[i], centroid, cell, cell_inv)))

    def total_of(candidate):
        return _pairwise_stats(candidate, cart, cell, cell_inv)[:2]

    cur_total, cur_max = total_of(reps)
    improved = True
    while improved:
        improved = False
        for ci, members in enumerate(members_per_class):
            base = list(reps)
            for candidate in members:
                if candidate == reps[ci]:
                    continue
                trial = list(base)
                trial[ci] = candidate
                t_total, t_max = total_of(trial)
                if (t_total, t_max) < (cur_total, cur_max):
                    reps, cur_total, cur_max = trial, t_total, t_max
                    improved = True
    total, worst, pairs = _pairwise_stats(reps, cart, cell, cell_inv)
    return {"reps": list(reps), "total": total, "max": worst,
            "pairs": pairs, "method": "descent"}


def rank_clusters(members_per_class, cart, cell, k=3, top_n=5, prefilter=25):
    """枚举「取 k 个等价类」的全部组合，按团的紧凑程度排序，返回前 ``top_n`` 个。

    先用各类中心做一次便宜的排序筛出 ``prefilter`` 个候选，再对候选做精确的
    代表原子搜索（否则 C(类数, k) × 类内组合 会爆炸）。

    返回 ``[{'class_indices', 'reps', 'total', 'max', 'pairs', 'method'}, ...]``。
    """
    n = len(members_per_class)
    if k <= 0 or n < k:
        return []
    cell_inv = invert3(cell)
    centroids = []
    for members in members_per_class:
        centroids.append([sum(cart[i][j] for i in members) / len(members) for j in range(3)])

    coarse = []
    for combo in combinations(range(n), k):
        total = 0.0
        for ci, cj in combinations(combo, 2):
            total += mic_distance(centroids[ci], centroids[cj], cell, cell_inv)
        coarse.append((total, combo))
    coarse.sort(key=lambda x: x[0])

    results = []
    for _, combo in coarse[:max(top_n, prefilter)]:
        best = best_representatives([members_per_class[c] for c in combo], cart, cell)
        results.append({"class_indices": list(combo), **best})
    results.sort(key=lambda r: (r["total"], r["max"]))
    return results[:top_n]


# --------------------------------------------------------------------------- #
# 桥接关系（共掺位点必须由 O 之类的桥接元素相连）
# --------------------------------------------------------------------------- #
def bridge_map(symbols, cart, cell, bridge_symbol="O", cutoff=2.4, host_symbols=None):
    """找出所有"通过 bridge_symbol 原子桥接"的原子对。

    判据：存在一个 bridge_symbol 原子 b，使 d(i,b) ≤ cutoff 且 d(j,b) ≤ cutoff。

    ``host_symbols`` 给定时**只保留两端属于同一种元素的原子对**——这是
    "掺杂位点必须是同种母体元素的 M–O–M 桥接"这条要求的关键：
    指定 Fe 时只认 ``Fe–O–Fe``，``Fe–O–P``、``Fe–O–Na``、``P–O–P`` 一律不算。

    返回 ``{(i, j): [桥接原子索引, ...]}``（i < j）。
    """
    cell_inv = invert3(cell)
    host = set(host_symbols) if host_symbols is not None else None
    bridge_idx = [i for i, s in enumerate(symbols) if s == bridge_symbol]
    out = {}
    for b in bridge_idx:
        near = [j for j, s in enumerate(symbols)
                if j != b and s != bridge_symbol and (host is None or s in host)
                and mic_distance(cart[b], cart[j], cell, cell_inv) <= cutoff]
        if host is None:
            groups = [near]                      # 不限定元素时保持旧行为：全部两两成对
        else:
            by_el = {}
            for j in near:                       # 否则按元素分组，组内才成对
                by_el.setdefault(symbols[j], []).append(j)
            groups = list(by_el.values())
        for group in groups:
            for a in range(len(group)):
                for c in range(a + 1, len(group)):
                    i, j = sorted((group[a], group[c]))
                    out.setdefault((i, j), []).append(b)
    return out


def is_bridged(site_ids, bridged, mode="chain"):
    """一组位点是否满足桥接连通要求。

    * ``mode='chain'``：排序后**相邻两对**都被桥接（1-2、2-3 这样连成链）；
    * ``mode='clique'``：**任意两对**都被桥接（更严格，要求两两共享桥接原子）。

    少于 2 个位点时视为满足（单点置换无连通性问题）。
    """
    ids = sorted(site_ids)
    if len(ids) < 2:
        return True
    bridged = bridged or {}
    if mode == "clique":
        return all((a, b) in bridged for a, b in combinations(ids, 2))
    return all((a, b) in bridged for a, b in zip(ids, ids[1:]))


def describe_bridges(site_ids, bridged, one_based=True):
    """把"哪些对由哪些原子桥接"渲染成一行可读文本，如 ``O: 19-23, 23-27``"""
    ids = sorted(site_ids)
    parts = []
    for a, b in combinations(ids, 2):
        bs = (bridged or {}).get((a, b))
        if not bs:
            continue
        off = 1 if one_based else 0
        parts.append(f"{a + off}-{b + off}(via {'/'.join(str(x + off) for x in bs)})")
    return ", ".join(parts)


def bridge_neighbors(atom, bridged):
    """与 atom 直接桥接相连的全部原子（升序）"""
    out = set()
    for (a, b) in (bridged or {}):
        if a == atom:
            out.add(b)
        elif b == atom:
            out.add(a)
    return sorted(out)


def enumerate_bridge_chains(seed, bridged, length, limit=500):
    """从 seed 出发，沿桥接关系走 ``length-1`` 步的全部**简单路径**（不重复原子）。

    返回 ``[[seed, p1, p2, ...], ...]``；``length=1`` 时只返回 ``[[seed]]``。
    用于"分步取代"：元素 1 放在 seed，元素 2 放在 p1，元素 3 放在 p2……
    """
    if length <= 1:
        return [[seed]]
    out = []
    stack = [[seed]]
    while stack:
        path = stack.pop()
        if len(path) == length:
            out.append(path)
            continue
        for nb in bridge_neighbors(path[-1], bridged):
            if nb in path:
                continue
            stack.append(path + [nb])
            if len(out) + len(stack) > limit * 4:
                break
    out.sort()
    return out[:limit]


# --------------------------------------------------------------------------- #
# 多元共掺杂：置换方式的完全枚举
# --------------------------------------------------------------------------- #
def describe_cluster(atom_ids, cart, cell):
    """给定一组**具体**原子（用户手选的团），算团内两两最小镜像距离。

    与 :func:`rank_clusters` 的区别：这里不搜索代表原子，直接用你给的编号，
    所以可以指定"用 18 而不是 19 号"这种同等价类内的选择。
    """
    cell_inv = invert3(cell)
    total, worst, pairs = _pairwise_stats(list(atom_ids), cart, cell, cell_inv)
    return {"total": total, "max": worst, "pairs": pairs}


def enumerate_patterns(site_atom_ids, elements):
    """完全枚举「选 m 个位点 × 把 m 个元素排到 m 个位点」。

    ``site_atom_ids`` 是团内各等价类选定的代表原子索引（长度 k），
    ``elements`` 是待掺入的元素列表（长度 m ≤ k）。返回
    ``[{'sites': (原子索引...), 'assignment': {原子索引: 元素}}, ...]``。

    计数 = C(k, m) × m!：
      * m=1, k=3 → 3
      * m=2, k=3 → 3 × 2 = 6
      * m=3, k=3 → 1 × 6 = 6
    例：``Al@1 + Gd@3`` 与 ``Gd@1 + Al@3`` 是两种不同结构，分别列出。
    """
    m = len(elements)
    if m == 0 or m > len(site_atom_ids):
        return []
    seen, out = set(), []
    for site_combo in combinations(range(len(site_atom_ids)), m):
        atom_ids = tuple(site_atom_ids[i] for i in site_combo)
        for perm in permutations(elements):
            assignment = dict(zip(atom_ids, perm))
            key = tuple(sorted(assignment.items()))
            if key in seen:
                continue        # 同一元素重复输入时去重
            seen.add(key)
            out.append({"sites": atom_ids, "assignment": assignment})
    return out


def pattern_label(assignment, one_based=True):
    """给一个置换方式起个文件系统安全的短名，如 ``Al@2_Gd@5``"""
    items = sorted(assignment.items())
    return "_".join(f"{el}@{idx + 1 if one_based else idx}" for idx, el in items)
