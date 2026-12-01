# -*- coding: utf-8 -*-
"""model surf —— 从 CONTCAR 切表面（任意 Miller 指数），扩胞、选暴露层、加真空、平移。

流程：
    读当前目录 CONTCAR  ->  输入 (hkl)  ->  切面并转到 xy 面（产物写进子目录）
    ->  显示一个堆垛周期内各层的元素种类与原子数
    ->  选厚度（单位：周期，可给 1.5 / 1.2 这类小数）
    ->  面内扩胞（2x2 …）
    ->  选暴露层（例如默认顶层 8 个原子，可换成下面 6 个原子那层）
    ->  给总厚度 c（= 切面厚度 + 真空）
    ->  可选把整体原子沿 z 平移若干 Å
"""
import math
from pathlib import Path

import numpy as np

LAYER_TOL = 0.25        # Å，投影距离相差小于它就算同一层


# ---------------------------------------------------------------- 基础工具
def read_structure(path: Path):
    """读 POSCAR/CONTCAR，返回 (cell 3x3, elements, counts, cart)。"""
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    if len(lines) < 8:
        raise ValueError(f"{path.name} 行数不足")
    scale = float(lines[1].split()[0])
    cell = np.array([[float(x) for x in lines[2 + i].split()[:3]] for i in range(3)]) * scale
    els = lines[5].split()
    cnt = [int(x) for x in lines[6].split()]
    n = sum(cnt)
    start, mode = None, "direct"
    for k in range(7, min(len(lines), 12)):
        s = lines[k].strip().lower()
        if s.startswith("direct"):
            mode, start = "direct", k + 1
            break
        if s.startswith("cart"):
            mode, start = "cart", k + 1
            break
    if start is None:
        raise ValueError(f"{path.name} 找不到 Direct/Cartesian 标记")
    coords = np.array([[float(x) for x in lines[start + i].split()[:3]] for i in range(n)])
    cart = coords @ cell if mode == "direct" else coords * scale
    return cell, els, cnt, cart


def per_atom_elements(elements, counts):
    out = []
    for el, c in zip(elements, counts):
        out.extend([el] * int(c))
    return out


def composition_str(els_of_layer):
    order, cnt = [], {}
    for el in els_of_layer:
        if el not in cnt:
            order.append(el)
            cnt[el] = 0
        cnt[el] += 1
    return " ".join(f"{e}{cnt[e]}" for e in order)


def reciprocal(cell):
    a1, a2, a3 = cell
    v = abs(float(np.linalg.det(cell)))
    if v < 1e-9:
        raise ValueError("晶胞体积为 0")
    return (np.cross(a2, a3) / v, np.cross(a3, a1) / v, np.cross(a1, a2) / v)


def plane_normal(cell, hkl):
    """返回 (单位法向 n̂, 倒空间面间距 d0, 约化后的 hkl)。"""
    h, k, l = [int(x) for x in hkl]
    g = math.gcd(math.gcd(abs(h), abs(k)), abs(l))
    if g == 0:
        raise ValueError("Miller 指数不能全为 0")
    h, k, l = h // g, k // g, l // g
    b1, b2, b3 = reciprocal(cell)
    G = h * b1 + k * b2 + l * b3
    glen = float(np.linalg.norm(G))
    if glen < 1e-12:
        raise ValueError("法向长度为 0")
    return G / glen, 1.0 / glen, (h, k, l)


def in_plane_vectors(cell, hkl, n_hat, max_idx=4):
    """找两个最短的面内晶格矢量，并保证 (a' × b')·n̂ > 0。"""
    h, k, l = hkl
    cands = []
    for u in range(-max_idx, max_idx + 1):
        for v in range(-max_idx, max_idx + 1):
            for w in range(-max_idx, max_idx + 1):
                if u == v == w == 0 or u * h + v * k + w * l != 0:
                    continue
                vec = u * cell[0] + v * cell[1] + w * cell[2]
                ln = float(np.linalg.norm(vec))
                if ln < 1e-6 or abs(float(vec @ n_hat)) > 1e-3:
                    continue
                cands.append((ln, abs(u) + abs(v) + abs(w), vec))
    cands.sort(key=lambda t: (t[0], t[1]))
    if not cands:
        raise ValueError(f"({h}{k}{l}) 找不到面内矢量，换个指数试试")
    v1 = cands[0][2]
    v2 = None
    for _ln, _rank, vec in cands[1:]:
        if np.linalg.norm(np.cross(v1, vec)) > 1e-3:
            v2 = vec
            break
    if v2 is None:
        raise ValueError(f"({h}{k}{l}) 只找到一个独立的面内矢量")
    if float(np.cross(v1, v2) @ n_hat) < 0:
        v2 = -v2
    return v1, v2


def group_layers(z, tol=LAYER_TOL):
    """按投影坐标分层，返回 [(mean_z, [idx...]), ...]（从低到高）。"""
    order = np.argsort(z)
    layers, cur = [], []
    for i in order:
        if not cur or abs(z[i] - z[cur[0]]) <= tol:
            cur.append(int(i))
        else:
            layers.append(cur)
            cur = [int(i)]
    if cur:
        layers.append(cur)
    return [(float(np.mean(z[idx])), idx) for idx in layers]


def layer_signature(layer_idx, uv):
    """层的特征：面内分数坐标（不中心化、取 mod 1）排序后的取值。

    不中心化是关键 —— 相邻层常常是"整体平移半个格子"，中心化后看起来一样，
    会算出过短的周期；保留绝对位置才能得到真正沿法向重复的层数。
    """
    pts = np.round(np.mod(uv[layer_idx], 1.0), 3)
    order = np.lexsort((pts[:, 1], pts[:, 0]))
    return tuple(map(tuple, pts[order].tolist()))


def stacking_period(sigs, max_period=12):
    """找层序列的最小重复周期（至少重复两遍）。"""
    n = len(sigs)
    for p in range(1, min(max_period, n // 2) + 1):
        if all(sigs[i] == sigs[i + p] for i in range(n - p)):
            return p
    return n


# ---------------------------------------------------------------- 交互辅助
def ask_int(prompt, default):
    raw = input(f"  [?] {prompt} (回车默认 {default}): ").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError:
        print(f"  [!] 无法解析 {raw}，用默认 {default}")
        return default


def ask_float(prompt, default, lo=None, hi=None):
    raw = input(f"  [?] {prompt} (回车默认 {default:g}): ").strip()
    if not raw:
        return default
    try:
        val = float(raw)
    except ValueError:
        print(f"  [!] 无法解析 {raw}，用默认 {default:g}")
        return default
    if lo is not None and val < lo:
        print(f"  [!] 不能小于 {lo:g}，用默认 {default:g}")
        return default
    if hi is not None and val > hi:
        print(f"  [!] 不能大于 {hi:g}，用默认 {default:g}")
        return default
    return val


def ask_hkl(prompt, default=(1, 0, 0)):
    raw = input(f"  [?] {prompt} (如 100 / 110 / 111，回车默认 "
                f"{''.join(str(x) for x in default)}): ").strip()
    if not raw:
        return default
    parts = raw.replace(",", " ").split()
    if len(parts) == 3:
        try:
            return tuple(int(p) for p in parts)
        except ValueError:
            pass
    digits = "".join(ch for ch in raw if ch.isdigit() or ch == "-")
    if len(digits) == 3:
        return (int(digits[0]), int(digits[1]), int(digits[2]))
    print(f"  [!] 无法解析 {raw}，用默认 {default}")
    return default


BACK = object()


def ask_step(prompt, default, kind="int", lo=None, hi=None):
    """一步一问。返回解析后的值，或 BACK（用户输入 q 返回上一步）。"""
    if kind == "float":
        show = f"{default:g}"
    else:
        show = str(default)
    raw = input(f"  [?] {prompt} (回车默认 {show}，q 返回上一步): ").strip()
    if raw.lower() in ("q", "back"):
        return BACK
    if not raw:
        return default
    try:
        val = int(raw) if kind == "int" else (float(raw) if kind == "float" else raw)
    except ValueError:
        print(f"  [!] 无法解析 {raw}，用默认 {show}")
        return default
    if lo is not None and val < lo:
        print(f"  [!] 不能小于 {lo:g}，用默认 {show}")
        return default
    if hi is not None and val > hi:
        print(f"  [!] 不能大于 {hi:g}，用默认 {show}")
        return default
    return val


def ask_hkl_step(prompt, default=(1, 0, 0)):
    show = "".join(str(x) for x in default)
    raw = input(f"  [?] {prompt} (如 100 / 110 / 111，回车默认 {show}，q 返回上一步): ").strip()
    if raw.lower() in ("q", "back"):
        return BACK
    if not raw:
        return default
    parts = raw.replace(",", " ").split()
    if len(parts) == 3:
        try:
            return tuple(int(p) for p in parts)
        except ValueError:
            pass
    digits = "".join(ch for ch in raw if ch.isdigit() or ch == "-")
    if len(digits) == 3:
        return (int(digits[0]), int(digits[1]), int(digits[2]))
    print(f"  [!] 无法解析 {raw}，用默认 {show}")
    return default


def _expand_cart(cell, cart, per_atom, reps=2):
    """把体相扩成 reps×reps×reps 超胞（带元素）。

    关键一步：只用一个原胞的原子去分层会丢信息 —— 比如 bcc Nb 的原胞只有 2 个原子，
    其中一个的分数坐标可能是 (1,0,1)，投影到 (110) 法向时与 (0,0,0) 只差一个面间距，
    两个原子就被并成同一层，相邻层之间的错位也就丢了（切出来层与层垂直堆叠、最近邻变成 d）。
    """
    carts, els = [], []
    for i in range(reps):
        for j in range(reps):
            for k in range(reps):
                shift = i * cell[0] + j * cell[1] + k * cell[2]
                for p, el in zip(cart, per_atom):
                    carts.append(p + shift)
                    els.append(el)
    return np.array(carts, dtype=float), els


def _build_geometry(cell, cart, per_atom, hkl):
    """算切面相关量：法向、面内矢量、每层的面内原子排布、堆垛周期。"""
    n_hat, d0, hkl_red = plane_normal(cell, hkl)
    a_vec, b_vec = in_plane_vectors(cell, hkl_red, n_hat)
    G = np.array([[float(a_vec @ a_vec), float(a_vec @ b_vec)],
                  [float(a_vec @ b_vec), float(b_vec @ b_vec)]])

    # 扩 3x3x3：只扩 2x 时层数太少，周期识别会误判（bcc(110) 会算成 3 层周期）
    big, big_el = _expand_cart(cell, cart, per_atom, 3)
    rhs = np.stack([big @ a_vec, big @ b_vec], axis=1)
    uv = np.linalg.solve(G, rhs.T).T
    w = big @ n_hat

    raw = group_layers(w)
    if not raw:
        return None

    # 每层：面内分数坐标取 mod 1 去重 -> 单胞内这一层有哪些原子、在什么位置
    layers = []
    for z0, idx in raw:
        seen = {}
        for i in idx:
            key = (round(float(uv[i][0]) % 1.0, 3) % 1.0,
                   round(float(uv[i][1]) % 1.0, 3) % 1.0)
            seen.setdefault(key, big_el[i])
        layers.append({"z": float(z0),
                       "atoms": [(k[0], k[1], el) for k, el in sorted(seen.items())]})

    sigs = [tuple(sorted(L["atoms"])) for L in layers]
    P = max(1, min(stacking_period(sigs), len(layers)))

    if len(layers) >= 2:
        gap = float(np.mean([layers[k + 1]["z"] - layers[k]["z"]
                             for k in range(len(layers) - 1)]))
    else:
        gap = float(d0)

    la, lb = float(np.linalg.norm(a_vec)), float(np.linalg.norm(b_vec))
    cosab = max(-1.0, min(1.0, float(a_vec @ b_vec) / (la * lb)))
    e1 = a_vec / la
    e2 = np.cross(n_hat, e1)
    return {
        "n_hat": n_hat, "d0": d0, "hkl": hkl_red, "a_vec": a_vec, "b_vec": b_vec,
        "layers": layers, "P": P, "gap": gap,
        "la": la, "lb": lb, "angle": math.degrees(math.acos(cosab)),
        "a2d": np.array([float(a_vec @ e1), float(a_vec @ e2)]),
        "b2d": np.array([float(b_vec @ e1), float(b_vec @ e2)]),
    }


def _print_period(geo):
    P, gap = geo["P"], geo["gap"]
    hkl = geo["hkl"]
    print(f"[*] ({hkl[0]}{hkl[1]}{hkl[2]}) 面：倒空间面间距 d = {geo['d0']:.4f} Å，"
          f"实测层间距 {gap:.4f} Å")
    print(f"    面内晶格 |a'|={geo['la']:.3f}  |b'|={geo['lb']:.3f} Å，"
          f"夹角 {geo['angle']:.1f}°")
    print(f"    堆垛周期 P = {P} 层（1 个周期厚 {gap * P:.4f} Å）")
    print(f"\n[+] 一个周期（{P} 层）内的原子层，从下往上：")
    for i in range(P):
        L = geo["layers"][i]
        rel = L["z"] - geo["layers"][0]["z"]
        comp = composition_str([a[2] for a in L["atoms"]])
        print(f"      第 {i + 1} 层  相对高度 {rel:6.3f} Å ({rel / max(gap, 1e-9):4.2f} d)   "
              f"原子 {len(L['atoms']):>2d} 个   {comp}")


def _format_counts(counts):
    """{'O': 24, 'Ti': 12} -> 'O24 Ti12'（按元素符号排序）。"""
    return " ".join(f"{el}{counts[el]}" for el in sorted(counts))


def _stoich_check(bulk_counts, slab_counts, first_comp, last_comp):
    """化学计量 / 极性自检，返回要打印的若干行。

    TiO2 之类的氧化物：只有**化学计量**且上下终止相同的 slab 才是电中性的。
    非化学计量（例如少了半层 O）会在表面留下剩余电荷，正确做法是换终止层、
    补/移半层原子，或换成重构面；**不建议用 H 硬补**（H 会成键、给电子，
    把表面还原掉，功函数和带边都会变）。
    """
    lines = []
    if not bulk_counts or not slab_counts:
        return lines

    # 元素比例：以体相中最少的元素为基准归一化
    ref = min(bulk_counts, key=lambda el: bulk_counts[el] / max(sum(bulk_counts.values()), 1))
    base_bulk = bulk_counts[ref]
    base_slab = slab_counts.get(ref, 0)
    if base_slab == 0:
        return lines
    dev = []
    for el in sorted(bulk_counts):
        r_bulk = bulk_counts[el] / base_bulk
        r_slab = slab_counts.get(el, 0) / base_slab
        if abs(r_bulk - r_slab) > 0.02:
            dev.append(f"{el}/{ref}: 体相 {r_bulk:.2f} vs slab {r_slab:.2f}")

    if dev:
        lines.append("  ⚠ 非化学计量：" + "；".join(dev))
        lines.append("     表面会有剩余电荷/悬挂键，建议换暴露面(term)或补/移半层原子；"
                     "不要用 H 硬补（H 会成键给电子，把表面还原掉）")
    else:
        lines.append(f"  [√] 化学计量：{_format_counts(slab_counts)}（与体相比例一致，电中性）")

    if first_comp != last_comp:
        lines.append(f"  ⚠ 上下表面终止不同：顶面 {first_comp} / 底面 {last_comp}")
        lines.append("     属于非对称 slab，会有偶极阶跃（功函数图的『两个平台』就来自这里）；"
                     "做极性面时还需额外补偿")
    return lines


def _print_report(state, geo, slab_thick, n_layers_total, total_c, vacuum, n_atom, comp,
                  bulk_counts=None, slab_counts=None):
    hkl, P, gap = geo["hkl"], geo["P"], geo["gap"]
    term = min(max(1, state["term"] or P), P)
    top_comp = composition_str([a[2] for a in geo["layers"][term - 1]["atoms"]])
    na, nb = state["na"], state["nb"]
    print("\n" + "=" * 92)
    print(" 📋 模型参数汇总（总厚度 c 由切面厚度 + 真空层厚度得到）")
    print("-" * 92)
    print(f"  切面 (hkl)      : ({hkl[0]}{hkl[1]}{hkl[2]})")
    print(f"  面间距/层间距   : {geo['d0']:.4f} Å / {gap:.4f} Å")
    print(f"  堆垛周期        : {P} 层 = {gap * P:.4f} Å")
    print(f"  切面厚度        : {state['periods']:g} 个周期 = {n_layers_total} 层 "
          f"= {slab_thick:.4f} Å")
    print(f"  暴露面          : 周期内第 {term}/{P} 层（{top_comp}）")
    print(f"  面内扩胞        : {na}x{nb}   |a'| = {geo['la'] * na:.3f} Å"
          f"   |b'| = {geo['lb'] * nb:.3f} Å   夹角 {geo['angle']:.1f}°")
    print(f"  真空层厚度      : {vacuum:.4f} Å")
    print(f"  ------------------ 总厚度 c = {slab_thick:.4f} + {vacuum:.4f} "
          f"= {total_c:.4f} Å")
    print(f"  整体 z 平移     : {state['shift']:+.4f} Å")
    print(f"  原子数 / 成分   : {n_atom} 个  {comp}")
    first_comp = composition_str([a[2] for a in geo["layers"][0]["atoms"]]) if geo["layers"] else ""
    last_comp = (composition_str([a[2] for a in geo["layers"][n_layers_total - 1]["atoms"]])
                 if geo["layers"] and n_layers_total <= len(geo["layers"]) else "")
    for line in _stoich_check(bulk_counts, slab_counts, first_comp, last_comp):
        print(line)
    print("=" * 92)


def run_model_surf_workflow(args=None):
    """model surf —— 切表面模型（逐步交互，任何一步输入 q 可回上一步）。

    问的是**真空层厚度**；总厚度 c = 切面厚度 + 真空，在最后的汇总表里给出。
    产物写进按「切面 + 层数（+ 扩胞）」命名的子目录（如 110_6L / 111_2L_2x2），
    当前目录只新增这一个文件夹。--out=名字 可自定义。
    """
    out_name = None
    for a in list(args or []):
        if a.startswith("--out="):
            out_name = a.split("=", 1)[1].strip() or None

    src = Path("CONTCAR") if (Path("CONTCAR").exists()
                              and Path("CONTCAR").stat().st_size > 0) else Path("POSCAR")
    if not src.exists():
        print("[-] 当前目录没有 CONTCAR 也没有 POSCAR")
        return 1

    print("\n" + "=" * 92)
    print(f" ✂️  VASPFLOW MODEL SURF: 切表面  ➡️  {Path.cwd()}")
    print("=" * 92)
    print(f"[*] 读入体相结构: {src.name}")

    try:
        cell, els, cnt, cart = read_structure(src)
    except Exception as exc:
        print(f"[-] 结构解析失败: {exc}")
        return 1
    per_atom = per_atom_elements(els, cnt)
    print(f"[*] 晶胞: a={np.linalg.norm(cell[0]):.3f}  b={np.linalg.norm(cell[1]):.3f}  "
          f"c={np.linalg.norm(cell[2]):.3f} Å   原子 {len(per_atom)} 个 "
          f"({composition_str(per_atom)})")
    print("[*] 任何一步输入 q 都可以回到上一步重新调整")

    # 输入必须是体相；如果已经带真空（slab），切面没有意义
    try:
        from esc.work_function.wf import detect_vacuum_axis
        _axis, _axis_name, _max_gap = detect_vacuum_axis(cell, cart)
        if _max_gap > 8.0:
            print(f"[!] 该结构沿 {_axis_name.upper()} 轴已有 {_max_gap:.2f} Å 真空 —— "
                  f"看起来是 slab，不是体相")
            _ans = input("  [?] 还是要切面吗？(y/n，回车默认 n): ").strip().lower() or "n"
            if _ans != "y":
                print("[-] 已取消。切面请用体相结构（例如 CIF/Nb/CONTCAR）")
                return 1
    except Exception:
        pass

    state = {"hkl": (1, 0, 0), "periods": 1.0, "na": 1, "nb": 1,
             "term": None, "vacuum": 15.0, "shift": 0.0}
    steps = ["hkl", "periods", "na", "nb", "term", "vacuum", "shift"]

    i = 0
    while True:                       # 汇总表里选 q 时，只回到最后一步（shift）再走一遍
        while i < len(steps):
            step = steps[i]
            geo = _build_geometry(cell, cart, per_atom, state["hkl"])
            if geo is None:
                print("[-] 分不出原子层，换个切面试试")
                return 1

            if step == "hkl":
                print()
                val = ask_hkl_step("输入切面 Miller 指数", state["hkl"])
                if val is BACK:
                    print("  [i] 已经是第一步")
                    i = 0
                    continue
                state["hkl"] = val
                state["term"] = None
                geo = _build_geometry(cell, cart, per_atom, state["hkl"])
                print()
                _print_period(geo)

            elif step == "periods":
                val = ask_step("切面厚度（单位：周期，可给 1.5 / 1.2）",
                               state["periods"], "float", lo=0.05)
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["periods"] = val
                nl = max(1, int(round(geo["P"] * val)))
                print(f"      -> {nl} 层，厚 {nl * geo['gap']:.4f} Å")
                if nl < 3:
                    print(f"  [!] 只有 {nl} 层，通常太薄；可用 2.0 / 3.0 个周期")

            elif step == "na":
                val = ask_step("面内扩胞 a 方向倍数", state["na"], "int", lo=1, hi=20)
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["na"] = val

            elif step == "nb":
                val = ask_step("面内扩胞 b 方向倍数", state["nb"], "int", lo=1, hi=20)
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["nb"] = val
                print(f"      -> {state['na']}x{state['nb']} 扩胞")

            elif step == "term":
                P = geo["P"]
                cur = min(max(1, state["term"] or P), P)
                val = ask_step(f"暴露面用周期内第几层当最上层 (1-{P})", cur,
                               "int", lo=1, hi=P)
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["term"] = val
                atoms = geo["layers"][val - 1]["atoms"]
                print(f"      -> 暴露面 = 第 {val} 层"
                      f"（{composition_str([a[2] for a in atoms])}）")

            elif step == "vacuum":
                nl = max(1, int(round(geo["P"] * state["periods"])))
                thick = nl * geo["gap"]
                val = ask_step("真空层厚度", state["vacuum"], "float", lo=1.0)
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["vacuum"] = val
                print(f"      -> 切面 {thick:.4f} Å + 真空 {val:.4f} Å "
                      f"= 总厚度 c {thick + val:.4f} Å")

            elif step == "shift":
                val = ask_step("整体原子沿 z 平移量（Å，可为负）", state["shift"], "float")
                if val is BACK:
                    i = max(0, i - 1)
                    continue
                state["shift"] = val

            i += 1

        # ---------- 汇总计算 ----------
        hkl = geo["hkl"]
        P, gap = geo["P"], geo["gap"]
        n_layers_total = max(1, int(round(P * state["periods"])))
        slab_thick = n_layers_total * gap
        vacuum = state["vacuum"]
        total_c = slab_thick + vacuum
        term = min(max(1, state["term"] or P), P)
        na, nb = state["na"], state["nb"]

        block = geo["layers"][:P]
        need = n_layers_total
        ext, k = [], 0
        while len(ext) < need + P * 2:
            for li in range(P - 1, -1, -1):
                ext.append((block[li]["z"] - k * (gap * P), li, k))
            k += 1
        top_pos = next((n for n, (_z, li, kk) in enumerate(ext)
                        if li == term - 1 and kk == 0), None)
        if top_pos is None:
            print("[-] 定位暴露层失败")
            return 1
        window = ext[top_pos: top_pos + need]
        z_bot = window[-1][0]

        xs, ys, zs, atom_el = [], [], [], []
        for z0, li, _kk in window:
            for (uu, vv, el) in block[li]["atoms"]:
                xs.append(float(uu))
                ys.append(float(vv))
                zs.append(float(z0 - z_bot))
                atom_el.append(el)

        span = max(zs) - min(zs)
        if span + 0.5 * gap > slab_thick:
            slab_thick = span + gap
            total_c = slab_thick + vacuum

        if na > 1 or nb > 1:
            nx, ny, nz, ne = [], [], [], []
            for a_i in range(na):
                for b_j in range(nb):
                    for x, y, z, el in zip(xs, ys, zs, atom_el):
                        nx.append((x + a_i) / na)
                        ny.append((y + b_j) / nb)
                        nz.append(z)
                        ne.append(el)
            xs, ys, zs, atom_el = nx, ny, nz, ne

        shift = state["shift"]
        if abs(shift) > 1e-9:
            zs = [z + shift for z in zs]

        a_cell = np.array([geo["a2d"][0] * na, geo["a2d"][1] * na, 0.0])
        b_cell = np.array([geo["b2d"][0] * nb, geo["b2d"][1] * nb, 0.0])
        new_cell = np.array([a_cell, b_cell, [0.0, 0.0, total_c]])
        if abs(float(np.linalg.det(new_cell))) < 1e-9:
            print("[-] 新晶胞退化（面内矢量共线），放弃")
            return 1

        # xs/ys 是面内**分数**坐标（相对扩胞后的面内晶格），必须先换成笛卡尔再求分数
        Ax = geo["a2d"][0] * na
        Ay = geo["a2d"][1] * na
        Bx = geo["b2d"][0] * nb
        By = geo["b2d"][1] * nb
        xs_a = np.array(xs, dtype=float)
        ys_a = np.array(ys, dtype=float)
        cart_new = np.column_stack([xs_a * Ax + ys_a * Bx,
                                    xs_a * Ay + ys_a * By,
                                    np.array(zs, dtype=float)])
        frac = np.linalg.solve(new_cell.T, cart_new.T).T

        order, cnts = [], {}
        for el in atom_el:
            if el not in cnts:
                order.append(el)
                cnts[el] = 0
            cnts[el] += 1
        rows, row_el = [], []
        for el in order:
            for f, e2 in zip(frac, atom_el):
                if e2 == el:
                    rows.append(f)
                    row_el.append(el)
        frac = np.array(rows, dtype=float)
        comp = composition_str(row_el)

        _bulk_counts = {}
        for _el in per_atom:
            _bulk_counts[_el] = _bulk_counts.get(_el, 0) + 1
        _slab_counts = {}
        for _el in row_el:
            _slab_counts[_el] = _slab_counts.get(_el, 0) + 1
        _print_report(state, geo, slab_thick, n_layers_total,
                      total_c, vacuum, len(row_el), comp,
                      bulk_counts=_bulk_counts, slab_counts=_slab_counts)

        ans = input("\n  [?] 回车生成 / q 返回上一步修改: ").strip().lower()
        if ans in ("q", "back"):
            i = len(steps) - 1        # 只重问最后一步（平移），其余答案保留
            continue

        break

    # ---------- 写文件 ----------
    hkl_str = f"{hkl[0]}{hkl[1]}{hkl[2]}"
    dir_name = f"{hkl_str}_{n_layers_total}L"
    if na > 1 or nb > 1:
        dir_name += f"_{na}x{nb}"
    if out_name:
        dir_name = out_name
    out_dir = Path(dir_name)
    if out_dir.exists() and not out_dir.is_dir():
        print(f"[-] 已存在同名文件 {out_dir}，换个 --out= 名字")
        return 1
    out_dir.mkdir(parents=True, exist_ok=True)

    pos = out_dir / "POSCAR"
    if pos.exists() and pos.stat().st_size > 0:
        (out_dir / "POSCAR.before_model").write_text(
            pos.read_text(encoding="utf-8", errors="ignore"), encoding="utf-8")
    lines = [f"surface ({hkl_str}) {na}x{nb} {n_layers_total}L c={total_c:g}", "1.0"]
    for row in new_cell:
        lines.append("  " + "  ".join(f"{v:.10f}" for v in row))
    lines.append("  " + "  ".join(order))
    lines.append("  " + "  ".join(str(cnts[e]) for e in order))
    lines.append("Direct")
    for f in frac:
        lines.append("  " + "  ".join(f"{v:.10f}" for v in np.mod(f, 1.0)))
    pos.write_text("\n".join(lines) + "\n", encoding="utf-8")

    info = [
        f"source       = {src.resolve()}",
        f"miller       = ({hkl_str})",
        f"d_reproc     = {geo['d0']:.4f} A",
        f"layer_gap    = {gap:.4f} A",
        f"period_layers= {P}",
        f"thickness    = {state['periods']:g} period = {n_layers_total} layers = {slab_thick:.4f} A",
        f"supercell    = {na}x{nb}",
        f"termination  = layer {term}/{P}  "
        f"({composition_str([a[2] for a in geo['layers'][term - 1]['atoms']])})",
        f"vacuum       = {vacuum:.4f} A",
        f"c_total      = {total_c:.4f} A",
        f"z_shift      = {shift:+.4f} A",
        f"n_atoms      = {len(row_el)}",
        f"composition  = {comp}",
    ]
    (out_dir / "SURF_INFO.txt").write_text("\n".join(info) + "\n", encoding="utf-8")

    print(f"\n[√] 已写出 {out_dir}/POSCAR（{len(row_el)} 个原子，{comp}）")
    print(f"    切面 ({hkl_str}) 已转到 xy 面，c 轴沿法向")
    print(f"    当前目录未被修改（只新增了 {out_dir}/）")
    print("=" * 92)
    return 0
