# -*- coding: utf-8 -*-
"""LOBSTER 输出的稳健读取器。

旧的解析器假设了固定列宽/固定布局，遇到 LOBSTER 6 的
`*CAR.lobster` 会因各行字段数不一致而崩（numpy inhomogeneous shape）。
这里改成"数一遍每行几个字段、取众数、只保留同构行"，再按
`(ncols-1) / nbonds` 推断每条键占几列，并用
「积分列 ≈ COHP 列的累积积分」来自检配对是否正确。

对外接口：
    read_car(path, nbonds=None)  -> CarData(energies, bonds, icohp, layout)
    read_icohplist(path)         -> [(atom1, atom2, numbers...), ...]
"""

from collections import Counter
from pathlib import Path


class CarData:
    def __init__(self, energies, bonds, icohp, layout, ncols, nrows):
        self.energies = energies      # list[float]
        self.bonds = bonds            # dict[name] -> list[float]（自旋求和的 COHP）
        self.icohp = icohp            # dict[name] -> float（积分到 E=0）
        self.layout = layout          # 说明字符串
        self.ncols = ncols
        self.nrows = nrows

    def names(self):
        return list(self.bonds)


def _floats(line):
    out = []
    for tok in line.split():
        try:
            out.append(float(tok))
        except ValueError:
            return None
    return out


def _trapz_to_ef(energies, values):
    """梯形积分到 E=0（E_F）。"""
    tot = 0.0
    for k in range(1, len(energies)):
        e0, e1 = energies[k - 1], energies[k]
        if e0 >= 0:
            break
        e1c = min(e1, 0.0)
        if e1c <= e0:
            continue
        tot += 0.5 * (values[k - 1] + values[k]) * (e1c - e0)
    return tot


def _norm_atom(chunk):
    """从 'No.10:Fe18' / 'Fe18' / 'Fe18(*)' 里取出 'Fe18'。"""
    import re
    chunk = chunk.split("(")[0]
    chunk = chunk.split(":")[-1].strip()
    m = re.search(r"([A-Z][a-z]?)\s*(\d+)", chunk)
    return f"{m.group(1)}{m.group(2)}" if m else chunk


def _bond_labels(path: Path):
    """从 *CAR.lobster 的标签行取键名，统一成 'Fe18-O70'。"""
    import re
    names = []
    try:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = raw.strip()
            if "->" not in s:
                continue
            left, right = s.split("->", 1)
            a, b = _norm_atom(left), _norm_atom(right)
            if a and b and re.match(r"^[A-Z][a-z]?\d+$", a) and re.match(r"^[A-Z][a-z]?\d+$", b):
                names.append(f"{a}-{b}")
    except OSError:
        pass
    seen, out = set(), []
    for n in names:
        if n not in seen:
            seen.add(n)
            out.append(n)
    return out


def _infer_layout(ncols, nbonds):
    """返回 (per, layout_desc)；per = 每条键占的列数。"""
    body = ncols - 1
    if nbonds and body % nbonds == 0:
        per = body // nbonds
        if per == 2:
            return 2, "非自旋：COHP, ICOHP"
        if per == 4:
            return 4, "自旋：COHP↑, ICOHP↑, COHP↓, ICOHP↓"
        if per == 3:
            return 3, "自旋：COHP↑, COHP↓, ICOHP"
        return per, f"每条键 {per} 列"
    return None, "无法推断布局"


def read_car(path, nbonds=None):
    """读 *CAR.lobster，返回 CarData 或 None。"""
    path = Path(path)
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return None

    # 1) 收集"整行都能转成 float"的行
    rows = []
    for line in lines:
        vals = _floats(line)
        if vals:
            rows.append(vals)
    if not rows:
        return None

    # 2) 取字段数的众数，只留同构行
    counts = Counter(len(r) for r in rows)
    ncols = counts.most_common(1)[0][0]
    rows = [r for r in rows if len(r) == ncols]
    if len(rows) < 3:
        return None

    # 表头里偶尔会有"整行都是数字"的行（能量 0.0 之类），会破坏积分。
    # 这里只保留能量单调递增的片段。
    rows.sort(key=lambda r: r[0])
    clean, last = [], None
    for r in rows:
        if last is None or r[0] > last:
            clean.append(r)
            last = r[0]
    rows = clean if len(clean) >= 3 else rows

    energies = [r[0] for r in rows]
    body = ncols - 1

    labels = _bond_labels(path)
    if nbonds is None:
        nbonds = len(labels) if labels else None
    per, layout = _infer_layout(ncols, nbonds)
    if per is None:
        # 退一步：把剩下的列两两分组（COHP, ICOHP）
        nbonds = body // 2
        per = 2
        layout = "未知布局，按 (COHP, ICOHP) 两两分组"
    if not nbonds:
        return None

    # 3) 按 per 拆列，并对每个候选配对做积分自检
    def build(pair_mode):
        bonds, icohp = {}, {}
        for i in range(nbonds):
            base = 1 + i * per
            if base + per - 1 >= ncols:
                break
            if per == 2:
                cohp_col, icohp_col = base, base + 1
                cohp = [r[cohp_col] for r in rows]
            elif per == 4:
                if pair_mode == 0:
                    cohp = [r[base] + r[base + 2] for r in rows]      # ↑ + ↓
                    icohp_col = base + 1
                else:
                    cohp = [r[base] + r[base + 1] for r in rows]
                    icohp_col = base + 2
            elif per == 3:
                cohp = [r[base] + r[base + 1] for r in rows]
                icohp_col = base + 2
            else:
                cohp = [r[base] for r in rows]
                icohp_col = None
            name = labels[i] if i < len(labels) else f"Bond{i + 1}"
            bonds[name] = cohp
            icohp[name] = (_trapz_to_ef(energies, cohp)
                           if icohp_col is None else None)
        return bonds, icohp

    bonds, _ = build(0)

    # 用"积分列的最后一行"与"自己算的积分"比对，选更吻合的配对
    def score(pair_mode):
        s = 0.0
        for i in range(min(nbonds, 4)):
            base = 1 + i * per
            if per == 4:
                ic_col = base + 1 if pair_mode == 0 else base + 2
            elif per in (2, 3):
                ic_col = base + per - 1
            else:
                return 9e9
            if ic_col >= ncols:
                return 9e9
            ref = rows[-1][ic_col]
            name = labels[i] if i < len(labels) else f"Bond{i + 1}"
            mine = _trapz_to_ef(energies, bonds[name])
            s += abs(ref - mine)
        return s

    if per == 4 and nbonds and len(labels or []) >= 1:
        if score(1) < score(0):
            bonds, _ = build(1)
            layout = "自旋：COHP↑, COHP↓, ICOHP↑, ICOHP↓"

    icohp = {name: _trapz_to_ef(energies, vals) for name, vals in bonds.items()}
    return CarData(energies, bonds, icohp, layout, ncols, len(rows))


def read_list(path, main_name="ICOHP"):
    """解析 ICOHPLIST / ICOPLIST / ICOBILIST（格式不完全一致，这里都兼容）。

    数据行的判定很宽松：一行里同时有 **≥2 个"元素+编号"标记** 和 **≥1 个数字**，
    就算一条键。序号列可有可无（有的版本没有）。

    返回 (header, rows)：header = ['atom1','atom2','distance', ...积分列]，
    最后一列命名为 main_name（ICOHP / ICOP / ICOBI），其余为 I1..In。
    """
    import re

    path = Path(path)
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return [], []

    el_pat = re.compile(r"^[A-Z][a-z]?\d*$")
    rows, names = [], []
    for raw in lines:
        s = raw.strip()
        if not s or s.startswith("#"):
            continue
        toks = s.split()
        # 两个"元素+编号"标记的位置
        lab_idx = [i for i, x in enumerate(toks) if el_pat.match(x)]
        if len(lab_idx) < 2:
            if not rows and len(names) < 12:
                names.append(s)          # 表头行
            continue
        i1, i2 = lab_idx[0], lab_idx[1]
        # 数值只取第二个原子名之后的（这样前导序号不会被当成键长）
        nums = []
        for x in toks[i2 + 1:]:
            try:
                nums.append(float(x))
            except ValueError:
                continue
        if len(nums) < 1:
            continue
        rows.append([toks[i1], toks[i2]] + nums)

    if not rows:
        return [], []
    cols = max(len(r) - 2 for r in rows)
    head = ["atom1", "atom2", "distance"]
    if cols <= 1:
        head.append(main_name)
    else:
        head += [f"I{i}" for i in range(1, cols)]
        head[-1] = main_name
    for r in rows:
        r += [""] * (2 + cols - len(r))
    return head, rows


def read_icohplist(path, main_name="ICOHP"):
    """兼容旧调用：读 ICOHPLIST.lobster。"""
    return read_list(path, main_name)
