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


# ---------------------------------------------------------------- 主流程
def run_model_surf_workflow(args=None):
    """model surf —— 切表面模型。

    产物写进按「切面 + 层数（+ 扩胞）」命名的子目录（如 110_6L / 111_4L_2x2），
    当前目录只新增这一个文件夹，不覆盖已有 POSCAR/INCAR 等文件。
    --out=名字 可以自定义目录名。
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

    # 1) 切面
    hkl = ask_hkl("输入切面 Miller 指数")
    try:
        n_hat, d0, hkl_red = plane_normal(cell, hkl)
        a_vec, b_vec = in_plane_vectors(cell, hkl_red, n_hat)
    except Exception as exc:
        print(f"[-] {exc}")
        return 1

    # 面内两个正交参考方向（用于把面转到 xy 平面）
    e1 = a_vec / np.linalg.norm(a_vec)
    e2 = np.cross(n_hat, e1)
    a2d = np.array([float(a_vec @ e1), float(a_vec @ e2)])
    b2d = np.array([float(b_vec @ e1), float(b_vec @ e2)])

    # 面内分数坐标 (u,v)：用 Gram 矩阵解，a、b 未必正交
    G = np.array([[float(a_vec @ a_vec), float(a_vec @ b_vec)],
                  [float(a_vec @ b_vec), float(b_vec @ b_vec)]])
    rhs = np.stack([cart @ a_vec, cart @ b_vec], axis=1)
    uv = np.linalg.solve(G, rhs.T).T
    w = cart @ n_hat

    layers = group_layers(w)
    if not layers:
        print("[-] 分不出原子层")
        return 1
    sigs = [layer_signature(idx, uv) for _z, idx in layers]
    P = stacking_period(sigs)
    P = max(1, min(P, len(layers)))
    if len(layers) >= 2:
        layer_gap = float(np.mean([layers[i + 1][0] - layers[i][0]
                                   for i in range(len(layers) - 1)]))
    else:
        layer_gap = float(d0)
    period_thick = layer_gap * P

    print(f"[*] ({hkl_red[0]}{hkl_red[1]}{hkl_red[2]}) 面：倒空间面间距 d = {d0:.4f} Å，"
          f"实测层间距 {layer_gap:.4f} Å")
    la, lb = float(np.linalg.norm(a_vec)), float(np.linalg.norm(b_vec))
    cosab = max(-1.0, min(1.0, float(a_vec @ b_vec) / (la * lb)))
    print(f"    面内晶格 |a'|={la:.3f}  |b'|={lb:.3f} Å，夹角 {math.degrees(math.acos(cosab)):.1f}°")
    print(f"    沿法向共 {len(layers)} 层，堆垛周期 P = {P} 层 "
          f"（1 个周期厚 {period_thick:.4f} Å）")

    # 2) 一个周期内的各层
    print(f"\n[+] 一个周期（{P} 层）内的原子层，从下往上：")
    for i in range(P):
        z0, idx = layers[i]
        rel = z0 - layers[0][0]
        print(f"      第 {i + 1} 层  相对高度 {rel:6.3f} Å ({rel / max(layer_gap, 1e-9):4.2f} d)   "
              f"原子 {len(idx):>2d} 个   {composition_str([per_atom[j] for j in idx])}")

    # 3) 厚度（周期数）
    n_periods = ask_float("切面厚度（单位：周期，可给 1.5 / 1.2 这类小数）", 1.0, lo=0.05)
    n_layers_total = max(1, int(round(P * n_periods)))
    slab_thick = n_layers_total * layer_gap
    print(f"      -> 取 {n_layers_total} 层，厚 {slab_thick:.4f} Å")
    if n_layers_total < 3:
        print(f"  [!] 只有 {n_layers_total} 层，通常太薄；可用 2.0 / 3.0 个周期")

    # 4) 面内扩胞
    na = max(1, ask_int("面内扩胞 a 方向倍数", 1))
    nb = max(1, ask_int("面内扩胞 b 方向倍数", 1))
    print(f"      -> {na}x{nb} 扩胞")

    # 5) 暴露层
    term = ask_int(f"暴露面用周期内第几层当最上层 (1-{P}，回车默认 {P})", P)
    term = min(max(1, term), P)
    print(f"      -> 暴露面 = 周期内第 {term} 层 "
          f"（{composition_str([per_atom[j] for j in layers[term - 1][1]])}）")

    # 6) 总厚度 c
    default_c = round(slab_thick + 15.0, 2)
    total_c = ask_float("总厚度 c（= 切面厚度 + 真空，Å）", default_c, lo=slab_thick + 0.5)
    vacuum = total_c - slab_thick
    print(f"      -> 真空 {vacuum:.3f} Å")

    # 7) 整体平移
    shift = ask_float("整体原子沿 z 平移量（Å，可为负，回车 0）", 0.0)

    # ---- 组装：以周期块为单位向下重复，取以第 term 层为顶的窗口 ----
    t = term - 1
    block = layers[:P]
    need = n_layers_total
    # 按 z 从高到低展开（暴露层在最前，往下一层层取），块按周期重复
    ext = []                       # (z, layer_idx_in_block, 块序号)
    k = 0
    while len(ext) < need + P * 2:
        for i in range(P - 1, -1, -1):
            ext.append((block[i][0] - k * period_thick, i, k))
        k += 1
    top_pos = next((n for n, (_z, li, kk) in enumerate(ext) if li == t and kk == 0), None)
    if top_pos is None:
        print("[-] 定位暴露层失败")
        return 1
    window = ext[top_pos: top_pos + need]
    if len(window) < need:
        print("[-] 层数不够，无法构建")
        return 1
    z_bot = window[-1][0]

    xs, ys, zs, atom_el = [], [], [], []
    for z0, li, _kk in window:
        for j in block[li][1]:
            xs.append(float(uv[j][0]))
            ys.append(float(uv[j][1]))
            zs.append(float(z0 - z_bot))
            atom_el.append(per_atom[j])

    # 用实际原子跨度修正切面厚度（顶层还占一个层间距）
    span = max(zs) - min(zs)
    if span + 0.5 * layer_gap > slab_thick:
        slab_thick = span + layer_gap
        vacuum = total_c - slab_thick

    # ---- 扩胞 ----
    if na > 1 or nb > 1:
        nx, ny, nz, ne = [], [], [], []
        for i in range(na):
            for j in range(nb):
                for x, y, z, el in zip(xs, ys, zs, atom_el):
                    nx.append((x + i) / na)
                    ny.append((y + j) / nb)
                    nz.append(z)
                    ne.append(el)
        xs, ys, zs, atom_el = nx, ny, nz, ne

    # ---- 平移 ----
    if abs(shift) > 1e-9:
        zs = [z + shift for z in zs]
        print(f"  [√] 整体沿 z 平移 {shift:+.3f} Å")

    # ---- 新晶胞与笛卡尔坐标 ----
    a_cell = np.array([a2d[0] * na, a2d[1] * na, 0.0])
    b_cell = np.array([b2d[0] * nb, b2d[1] * nb, 0.0])
    new_cell = np.array([a_cell, b_cell, [0.0, 0.0, total_c]])
    if abs(float(np.linalg.det(new_cell))) < 1e-9:
        print("[-] 新晶胞退化（面内矢量共线），放弃")
        return 1

    cart_new = np.array([xs, ys, zs], dtype=float).T
    frac = np.linalg.solve(new_cell.T, cart_new.T).T

    # ---- 按元素分组 ----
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

    # ---- 建子目录：<hkl>_<层数>L[_<na>x<nb>]，所有产物都写进去，不动当前目录 ----
    hkl_str = f"{hkl_red[0]}{hkl_red[1]}{hkl_red[2]}"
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

    # ---- 写 POSCAR ----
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
        f"d_reproc     = {d0:.4f} A",
        f"layer_gap    = {layer_gap:.4f} A",
        f"period_layers= {P}",
        f"thickness    = {n_periods:g} period = {n_layers_total} layers = {slab_thick:.4f} A",
        f"supercell    = {na}x{nb}",
        f"termination  = layer {term}/{P}  "
        f"({composition_str([per_atom[j] for j in layers[term - 1][1]])})",
        f"vacuum       = {vacuum:.4f} A",
        f"c_total      = {total_c:.4f} A",
        f"z_shift      = {shift:+.4f} A",
        f"n_atoms      = {len(row_el)}",
        f"composition  = {composition_str(row_el)}",
    ]
    (out_dir / "SURF_INFO.txt").write_text("\n".join(info) + "\n", encoding="utf-8")

    print(f"\n[√] 已写出 {out_dir}/POSCAR（{len(row_el)} 个原子，{composition_str(row_el)}）")
    print(f"    切面 ({hkl_str}) 已转到 xy 面，c 轴沿法向")
    print(f"    切面厚 {slab_thick:.3f} Å + 真空 {vacuum:.3f} Å = c {total_c:.3f} Å")
    print(f"    明细: {out_dir}/SURF_INFO.txt")
    print(f"    当前目录未被修改（只新增了 {out_dir}/）")
    print("=" * 92)
    return 0
