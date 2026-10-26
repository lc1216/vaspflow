# -*- coding: utf-8 -*-
"""`opt/sym_cluster.py` 的离线回归：纯几何 + 组合枚举，不需要 spglib / ase / numpy。

覆盖：
  1. 最小镜像距离（跨周期边界）
  2. 等价类汇总
  3. 代表原子搜索：团内两两距离之和最小，且"换掉任意一个都会变远"
  4. 多个不等价原子团的排序（1,3,7 与另一组 2,5,8 都能作为候选出现）
  5. 共掺杂置换方式的完全枚举：m=1→3、m=2→6、m=3→6（k=3）

跑法：``python samples/run_sym_cluster_samples.py``
"""
import sys
import pathlib
import types

SAMPLES = pathlib.Path(__file__).resolve().parent
REPO = SAMPLES.parent
sys.path.insert(0, str(REPO))

# 只加载 opt.sym_cluster：opt/__init__.py 会连带 import 依赖 numpy 的模块，
# 而这里要验的内核是纯 Python 的，不该被科学栈挡住。
_pkg = types.ModuleType("opt")
_pkg.__path__ = [str(REPO / "opt")]
sys.modules.setdefault("opt", _pkg)

from opt import sym_cluster as sc                              # noqa: E402

PASS, FAIL = [], []
CELL = [[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 10.0]]   # 简单立方 a=10 Å


def check(cond, msg):
    (PASS if cond else FAIL).append(msg)
    print(f"  [{'OK  ' if cond else 'FAIL'}] {msg}")


def frac(x, y, z):
    """分数坐标 -> 笛卡尔（简单立方直接乘 a）"""
    return [x * 10.0, y * 10.0, z * 10.0]


def main():
    print("### 1. 最小镜像距离")
    d = sc.mic_distance(frac(0.01, 0, 0), frac(0.99, 0, 0), CELL)
    check(abs(d - 0.2) < 1e-9, f"0.01 与 0.99 相邻跨边界 -> 0.2 Å（实得 {d:.6f}）")
    d2 = sc.mic_distance(frac(0.0, 0, 0), frac(0.25, 0, 0), CELL)
    check(abs(d2 - 2.5) < 1e-9, f"同晶胞内 0.25 分数 -> 2.5 Å（实得 {d2:.6f}）")
    inv = sc.invert3(CELL)
    check(all(abs(inv[i][j] - (0.1 if i == j else 0.0)) < 1e-12 for i in range(3) for j in range(3)),
          "3×3 求逆正确（对角 0.1）")

    print("\n### 2. 等价类汇总")
    symbols = ["Al", "Al", "O", "Al", "Al", "O"]
    eq_atoms = [0, 0, 2, 0, 0, 2]
    classes = sc.equivalent_members(eq_atoms, symbols, element="Al")
    check(len(classes) == 1 and classes[0]["members"] == [0, 1, 3, 4],
          f"Al 的等价类成员: {[c['members'] for c in classes]}")

    print("\n### 3. 代表原子搜索：距离最小 + 局部最优")
    # 3 个等价类，每类两个等价原子：一组挤在 x≈0，另一组在 x≈0.5
    cart = [frac(0.010, 0, 0), frac(0.510, 0, 0),      # 类 0
            frac(0.020, 0, 0), frac(0.520, 0, 0),      # 类 1
            frac(0.030, 0, 0), frac(0.530, 0, 0)]      # 类 2
    members = [[0, 1], [2, 3], [4, 5]]
    best = sc.best_representatives(members, cart, CELL)
    check(sorted(best["reps"]) == [0, 2, 4],
          f"选中最靠近的三个代表原子: {best['reps']}（应为 [0, 2, 4] 的某种顺序）")
    expect = abs(0.10) + abs(0.20) + abs(0.10)          # 0.1 + 0.2 + 0.1 = 0.4 Å
    check(abs(best["total"] - expect) < 1e-9,
          f"团内两两距离之和 = {best['total']:.6f} Å（期望 {expect:.6f}）")
    check(best["method"] == "exact", "组合数不大时走穷举，得到全局最优")

    # 需求里描述的性质：把任意一个换成同类的其它等价原子，距离都会变大
    from itertools import combinations as _combos

    def total_of(indices):
        return sum(sc.mic_distance(cart[i], cart[j], CELL) for i, j in _combos(indices, 2))

    worse = []
    for ci, members_i in enumerate(members):
        for alt in members_i:
            if alt == best["reps"][ci]:
                continue
            trial = list(best["reps"])
            trial[ci] = alt
            if total_of(trial) <= best["total"] + 1e-9:
                worse.append((alt, total_of(trial)))
    check(not worse, f"任一原子换成同类的其它等价原子后距离都更大（反例 {worse}）")

    print("\n### 4. 多个不等价原子团：两簇都能作为候选")
    # 簇 A: 类 0/1/2 都在原点附近；簇 B: 类 3/4/5 都在 (5,5,5) 附近
    cart2 = [frac(0.010, 0, 0), frac(0.012, 0, 0),      # 类 0
             frac(0.020, 0.01, 0), frac(0.022, 0.01, 0),  # 类 1
             frac(0.030, 0, 0.01), frac(0.032, 0, 0.01),  # 类 2
             frac(0.510, 0.5, 0.5), frac(0.512, 0.5, 0.5),  # 类 3
             frac(0.520, 0.51, 0.5), frac(0.522, 0.51, 0.5),  # 类 4
             frac(0.530, 0.5, 0.51), frac(0.532, 0.5, 0.51)]  # 类 5
    members2 = [[0, 1], [2, 3], [4, 5], [6, 7], [8, 9], [10, 11]]
    ranked = sc.rank_clusters(members2, cart2, CELL, k=3, top_n=2)
    groups = [tuple(sorted(c["class_indices"])) for c in ranked]
    check(len(ranked) == 2, f"给出 2 个候选团: {groups}")
    check((0, 1, 2) in groups and (3, 4, 5) in groups,
          f"两个空间上分开的团都被列为候选: {groups}")
    check(ranked[0]["total"] <= ranked[1]["total"], "候选按紧凑程度升序排列")

    print("\n### 5. 共掺杂置换方式的完全枚举（k=3）")
    sites = [0, 2, 4]
    p1 = sc.enumerate_patterns(sites, ["Al"])
    p2 = sc.enumerate_patterns(sites, ["Al", "Gd"])
    p3 = sc.enumerate_patterns(sites, ["Al", "Gd", "Cu"])
    check(len(p1) == 3, f"只给 Al -> {len(p1)} 种（期望 3）")
    check(len(p2) == 6, f"给 Al,Gd -> {len(p2)} 种（期望 6）")
    check(len(p3) == 6, f"给 Al,Gd,Cu -> {len(p3)} 种（期望 6 = 位点组合1 × 元素排列6）")

    labels2 = {sc.pattern_label(p["assignment"]) for p in p2}
    check(len(labels2) == 6, f"6 种方式的名字互不相同: {sorted(labels2)}")
    check("Al@1_Gd@3" in labels2 and "Gd@1_Al@3" in labels2,
          "Al@1+Gd@3 与 Gd@1+Al@3 被视为两种不同结构")
    check(all(len(p["assignment"]) == 2 for p in p2), "每种方式正好替换 2 个原子")
    dup = sc.enumerate_patterns(sites, ["Al", "Al"])
    check(len(dup) == 3, f"重复输入同一元素自动去重: {len(dup)} 种")

    print("\n### 6. 位点数不足时拒绝枚举")
    check(sc.enumerate_patterns([0, 2], ["Al", "Gd", "Cu"]) == [],
          "团里只有 2 个位点却要掺 3 个元素 -> 返回空（由上层报错）")
    check(sc.rank_clusters(members2, cart2, CELL, k=9, top_n=3) == [],
          "k 大于等价类个数 -> 返回空")

    print("\n### 7. 桥接图：共掺位点必须由桥接元素相连，且两端同种元素")
    # Fe0—O—Fe1—O—Fe2 链，Fe3 远离所有原子
    syms = ["Fe", "O", "Fe", "O", "Fe", "Fe"]
    pos = [[0, 0, 0], [2, 0, 0], [4, 0, 0], [6, 0, 0], [8, 0, 0], [16, 12, 12]]
    cell3 = [[20.0, 0, 0], [0, 20.0, 0], [0, 0, 20.0]]
    bm = sc.bridge_map(syms, pos, cell3, "O", 2.4, host_symbols={"Fe"})
    check(sorted(bm) == [(0, 2), (2, 4)], f"只有相邻两对由 O 桥接: {sorted(bm)}")
    check(sc.is_bridged([0, 2, 4], bm, "chain"), "链式 1-3-5 通过（相邻对都有桥）")
    check(not sc.is_bridged([0, 2, 4], bm, "clique"), "全连接 1-3-5 不通过（1-5 之间无桥）")
    check(not sc.is_bridged([0, 4], bm), "1-5 之间无桥 -> 不通过")
    check(sc.is_bridged([2], bm), "单点置换天然满足约束")
    check("1-3" in sc.describe_bridges([0, 2], bm),
          f"桥接描述可读: {sc.describe_bridges([0, 2], bm)}")
    check(sc.bridge_map(syms, pos, cell3, "N", 2.4, host_symbols={"Fe"}) == {},
          "结构里没有该元素时桥接图为空")
    bigger = sc.bridge_map(syms, pos, cell3, "O", 3.0, host_symbols={"Fe"})
    check((0, 2) in bigger, "放宽 cutoff 后仍保留原有桥接对")

    # 同一个 O 还连着 P / Na：混搭的 M–O–M' 不能算桥接
    syms2 = ["Fe", "O", "Fe", "P", "Na", "Na"]
    pos2 = [[0, 0, 0], [2, 0, 0], [4, 0, 0], [2, 2, 0], [2, -2, 0], [2, 0, 2]]
    allp = sc.bridge_map(syms2, pos2, cell3, "O", 2.4)
    fe_only = sc.bridge_map(syms2, pos2, cell3, "O", 2.4, host_symbols={"Fe"})
    check(len(allp) > 1, f"不限定元素时会把 Fe–P、Fe–Na 都算进去（{len(allp)} 对）")
    check(sorted(fe_only) == [(0, 2)], f"限定 Fe 后只剩 Fe–O–Fe: {sorted(fe_only)}")
    check((0, 3) not in fe_only and (2, 4) not in fe_only, "Fe–O–P / Fe–O–Na 被排除")
    syms3 = ["Fe", "O", "Na", "P"]
    pos3 = [[0, 0, 0], [2, 0, 0], [4, 0, 0], [2, 2, 0]]
    multi = sc.bridge_map(syms3, pos3, cell3, "O", 2.4, host_symbols={"Fe", "Na"})
    check(multi == {}, f"多母体时也只认同种元素，Fe–O–Na 不算: {sorted(multi)}")

    print("\n### 8. 分步取代用的桥接链枚举")
    # 0-2-4 链 + 0-4 直连
    chain_bm = {(0, 2): [1], (2, 4): [3], (0, 4): [5]}
    check(sc.bridge_neighbors(2, chain_bm) == [0, 4], "邻居含链条两端")
    check(sc.bridge_neighbors(9, chain_bm) == [], "孤立原子没有邻居")
    check(sc.enumerate_bridge_chains(0, chain_bm, 1) == [[0]], "长度 1 -> 只有自己")
    check(sorted(sc.enumerate_bridge_chains(0, chain_bm, 2)) == [[0, 2], [0, 4]],
          "长度 2 -> 两个直接伙伴各一条链")
    check(sorted(sc.enumerate_bridge_chains(0, chain_bm, 3)) == [[0, 2, 4], [0, 4, 2]],
          "长度 3 -> 沿桥接关系继续走，且不重复原子")
    check(sc.enumerate_bridge_chains(4, {(0, 2): [1]}, 2) == [],
          "没有桥接边时不存在链")

    print("\n" + "=" * 78)
    print(f"通过 {len(PASS)} 项，失败 {len(FAIL)} 项")
    for f in FAIL:
        print(f"  ✗ {f}")
    print("=" * 78)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
