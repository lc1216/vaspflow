# -*- coding: utf-8 -*-
"""cohp 绘图 —— 把 COHP / COOP / COBI 曲线数据画成 PNG。

调用方式：
    from .plot import ensure_curve_plots
    ensure_curve_plots(target_dir)        # 有数据就补画缺的图

设计要点：
    * 已经算完、只是没画图时，**只画图**，不重算任何数据；
    * 68 条键全部画会糊成一团，所以默认用灰色细线打底 + 加粗 Black 平均曲线 +
      按 |峰值| 挑出最强的几条高亮；
    * 没装 matplotlib 时给出明确提示而不是崩溃。
"""

import math
from pathlib import Path

# 与 cohp_report 保持一致的对应关系
CURVE_FILES = (
    ("COHP_PLOT_DATA.dat", "cohp_curves.png", "-COHP (eV)", "COHP"),
    ("COOP_PLOT_DATA.dat", "coop_curves.png", "COOP", "COOP"),
    ("COBI_PLOT_DATA.dat", "cobi_curves.png", "COBI", "COBI"),
)

HIGHLIGHT_COLORS = ("#d62728", "#1f77b4", "#2ca02c", "#9467bd", "#ff7f0e")


def _load_dat(path: Path):
    """-> (header, [[float,...], ...])"""
    lines = [l for l in path.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
    if not lines:
        return [], []
    header = lines[0].split()
    # 表头首列常写成 "# Energy(E-Ef)(eV)"，"#" 会占掉一个 token，导致列错位
    if header and header[0] == "#":
        header = header[1:]
    elif header and header[0].startswith("#"):
        header[0] = header[0].lstrip("#").strip()
    rows = []
    for line in lines[1:]:
        try:
            vals = [float(x) for x in line.split()]
        except ValueError:
            continue
        if vals:
            rows.append(vals)
    return header, rows


def _pick_highlights(header, rows, top=4):
    """按各列的最大绝对偏离挑出最强的几条曲线（跳过 Average）。"""
    if not rows or len(header) < 2:
        return []
    ncol = min(len(header), min(len(r) for r in rows))
    scores = []
    for c in range(1, ncol):
        peak = max(abs(r[c]) for r in rows)
        scores.append((peak, c, header[c]))
    scores.sort(reverse=True)
    picked = []
    for peak, c, name in scores:
        if "average" in name.lower():
            continue
        picked.append((c, name))
        if len(picked) >= top:
            break
    return picked


def plot_curve(dat_path, png_path, ylabel="COHP", title=None,
               erange=None, top=4, dpi=300, flip=False):
    """画一张曲线图。flip=True 时把数值取负（-COHP 的惯例）。"""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False, "未安装 matplotlib（pip install matplotlib 后重试）"

    dat_path, png_path = Path(dat_path), Path(png_path)
    header, rows = _load_dat(dat_path)
    if not rows:
        return False, f"{dat_path.name} 里没有数据"

    ncol = min(len(header), min(len(r) for r in rows))
    energies = [r[0] for r in rows]
    sign = -1.0 if flip else 1.0

    fig, ax = plt.subplots(figsize=(5.2, 6.4))
    # 打底：所有曲线浅灰
    for c in range(1, ncol):
        ys = [sign * r[c] for r in rows]
        ax.plot(ys, energies, color="0.72", lw=0.5, alpha=0.55, zorder=1)

    # 平均曲线 + 高亮
    avg_idx = None
    for c in range(1, ncol):
        if "average" in header[c].lower():
            avg_idx = c
            break
    if avg_idx is not None:
        ax.plot([sign * r[avg_idx] for r in rows], energies,
                color="black", lw=1.8, zorder=3, label="Average")

    picked = _pick_highlights(header, rows, top=top)
    for k, (c, name) in enumerate(picked):
        color = HIGHLIGHT_COLORS[k % len(HIGHLIGHT_COLORS)]
        ax.plot([sign * r[c] for r in rows], energies,
                color=color, lw=1.1, alpha=0.95, zorder=2, label=name)

    ax.axvline(0.0, color="k", lw=0.6, ls="--", alpha=0.8)
    ax.axhline(0.0, color="k", lw=0.6, ls=":", alpha=0.5)
    ax.set_xlabel(ylabel)
    ax.set_ylabel("E - E$_F$ (eV)")
    if erange:
        ax.set_ylim(erange[0], erange[1])
    ax.set_title(title or dat_path.stem.replace("_PLOT_DATA", ""), fontsize=10)
    if avg_idx is not None or picked:
        ax.legend(fontsize=7, loc="best", frameon=False, ncol=1)
    ax.tick_params(labelsize=8)
    fig.tight_layout()
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=dpi)
    plt.close(fig)
    return True, f"{png_path.name}（{ncol - 1} 条曲线，高亮 {len(picked)} 条）"


def _value_col_index(head, body):
    """在 pairs CSV 里挑选积分列：优先名字含 ICOHP（但排除 /atom），否则取最后数值列。"""
    def numeric(i):
        try:
            float(body[0][i])
            return True
        except (ValueError, IndexError):
            return False

    cand = [i for i in range(2, len(head)) if numeric(i)]
    if not cand:
        return None
    for i in cand:
        name = head[i].strip().upper()
        if name == "ICOHP":
            return i
    for i in cand:
        name = head[i].strip().upper()
        if "ICOHP" in name and "ATOM" not in name:
            return i
    return cand[-1]


def _pairs_from_csv(csv_path):
    """读 cohp_pairs.csv -> ([(name, value)], 列名)。"""
    p = Path(csv_path)
    try:
        import csv as _csv
        rows = list(_csv.reader(p.read_text(encoding="utf-8").splitlines()))
    except OSError:
        return [], ""
    if len(rows) < 2:
        return [], ""
    head, body = rows[0], rows[1:]
    idx = _value_col_index(head, body)
    if idx is None:
        return [], ""
    out = []
    for r in body:
        try:
            out.append((f"{r[0]}-{r[1]}", float(r[idx])))
        except (ValueError, IndexError):
            continue
    return out, head[idx].strip()


def _split_bond(name):
    """从任意写法里抠出两个 (元素, 编号)，如 'No.10:Fe18->O70(2.0)' -> ('Fe',18,'O',70)。"""
    import re
    pairs = re.findall(r"([A-Z][a-z]?)\s*(\d+)", str(name))
    if len(pairs) >= 2:
        (e1, n1), (e2, n2) = pairs[-2], pairs[-1]
        return e1, int(n1), e2, int(n2)
    return str(name), 0, "", 0


def _pairs_from_curves(curves_csv):
    """从 cohp_curves.csv（能量 + 各键）积分出 ICOHP，返回 [(name, icohp), ...]。"""
    p = Path(curves_csv)
    if not p.is_file():
        return []
    lines = [l for l in p.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
    if len(lines) < 3:
        return []
    head = [h.strip() for h in lines[0].split(",")]
    rows = []
    for line in lines[1:]:
        try:
            rows.append([float(x) for x in line.split(",")])
        except ValueError:
            continue
    if not rows:
        return []
    energies = [r[0] for r in rows]
    out = []
    for c in range(1, len(head)):
        if c >= len(rows[0]):
            break
        name = head[c].strip()
        if not name or "average" in name.lower():
            continue          # Average 不是一条键
        vals = [r[c] for r in rows]
        out.append((name, _trapz_integral(energies, vals)))
    return out


def plot_integrals(csv_path, png_path, top=None, dpi=300, axis_label=None,
                   curves_csv=None, sort="element"):
    """键积分点线图。

    sort="element"（默认）：按中心原子分组连续排列（Fe1 的所有键在一起，再 Fe2…），
    组内按配体编号排序；
    sort="value"：按 |积分| 从弱到强排列。
    """
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False, "未安装 matplotlib"

    axis_label = axis_label or "ICOHP (eV)"

    # 以 LOBSTER 自报的 ICOHPLIST 为准（与 cohp_pairs.csv 完全一致），
    # 避免"对累积积分再积分"导致数值和表对不上。
    items, col_name = ([], "")
    if csv_path and Path(csv_path).is_file():
        items, col_name = _pairs_from_csv(csv_path)

    if not items and curves_csv and Path(curves_csv).is_file():
        items = _pairs_from_curves(curves_csv)
        col_name = ""

    # 列名有意义就用它，泛化的 I1/I2… 一律显示成 ICOHP (eV)
    import re as _re
    if col_name and not _re.match(r"^(num|I)\d+$", col_name.strip()):
        axis_label = col_name

    if not items:
        try:
            import csv as _csv
            rows = list(_csv.reader(Path(csv_path).read_text(encoding="utf-8").splitlines()))
        except OSError:
            return False, "没有可用的数据（cohp_curves.csv / cohp_pairs.csv）"
        if len(rows) < 2:
            return False, "cohp_pairs.csv 里没有数据"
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
            return False, "cohp_pairs.csv 里没有可画的数值列"
        axis_label = axis_label if axis_label != "ICOHP (eV)" else head[val_idx]
        for r in body:
            try:
                v = float(r[val_idx])
            except (ValueError, IndexError):
                continue
            items.append((f"{r[0]}-{r[1]}", v))

    if not items:
        return False, "没有可画的键"

    if sort == "value":
        items.sort(key=lambda x: abs(x[1]), reverse=True)
        if top:
            items = items[:top]
        items = items[::-1]
    else:
        # 按中心原子分组、组内按配体编号
        items.sort(key=lambda x: (_split_bond(x[0])[0], _split_bond(x[0])[1], _split_bond(x[0])[3]))
        if top:
            # 限制数量时保留 |积分| 最大的 top 条，但仍按元素分组
            keep = {n for n, _v in sorted(items, key=lambda x: abs(x[1]), reverse=True)[:top]}
            items = [it for it in items if it[0] in keep]

    labels = [n for n, _v in items]
    vals = [v for _n, v in items]
    xs = list(range(1, len(vals) + 1))

    fig, ax = plt.subplots(figsize=(7.6, 4.4))
    ax.plot(xs, vals, "-o", color="#d62728", lw=1.1, ms=4.0,
            markerfacecolor="white", markeredgewidth=1.0)
    ax.axhline(0.0, color="k", lw=0.6)

    # 组边界：竖直虚线 + 顶部组名
    groups = []
    for idx, lab in enumerate(labels):
        el, num, _l2, _n2 = _split_bond(lab)
        key = f"{el}{num}" if num else lab
        if not groups or groups[-1][0] != key:
            groups.append([key, idx])

    if sort == "element" and len(groups) > 1:
        for _key, idx in groups[1:]:
            ax.axvline(idx + 0.5, color="0.75", lw=0.6, ls="--", zorder=0)
        for k, (_key, idx) in enumerate(groups):
            end = groups[k + 1][1] if k + 1 < len(groups) else len(labels)
            ax.text((idx + 1 + end) / 2.0, 1.005, _key, transform=ax.get_xaxis_transform(),
                    ha="center", va="bottom", fontsize=6.8, fontweight="bold")
        ax.set_xticks(xs)
        ax.set_xticklabels(labels, rotation=90, fontsize=5.4)
    else:
        n = len(xs)
        step = max(1, int(math.ceil(n / 16.0)))
        ax.set_xticks(xs[::step])
        ax.set_xticklabels(labels[::step], rotation=60, ha="right",
                           fontsize=7 if n <= 24 else 6.2)

    ax.set_xlim(0.4, len(xs) + 0.6)
    ax.set_ylabel(axis_label, fontsize=9, fontweight="bold")
    ax.set_xlabel("Bond (grouped by central atom)" if sort == "element"
                  else "Bond (sorted by |integral|)", fontsize=9, fontweight="bold")
    ax.set_title(f"Bond integrals ({len(items)} bonds)", fontsize=10,
                 pad=24 if sort == "element" and len(groups) > 1 else 6)
    ax.tick_params(axis="y", labelsize=8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    fig.tight_layout()
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=dpi)
    plt.close(fig)
    _mode = "按中心原子分组" if sort == "element" else "按 |积分| 排序"
    return True, f"{png_path.name}（{len(items)} 条键，{_mode}）"


def _trapz_integral(energies, values):
    """对 COHP(E) 做梯形积分到 E=0（E_F），返回 ICOHP。"""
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


def _bond_meta(target_dir):
    """从 cohp_pairs.csv 取 键名 -> (键长, ICOHP)。"""
    import csv as _csv
    meta = {}
    p = Path(target_dir) / "cohp_pairs.csv"
    if not p.is_file():
        return meta
    try:
        rows = list(_csv.reader(p.read_text(encoding="utf-8").splitlines()))
    except OSError:
        return meta
    if len(rows) < 2:
        return meta
    head, body = rows[0], rows[1:]
    dist_i = next((i for i, h in enumerate(head) if "dist" in h.lower()), None)
    val_i = _value_col_index(head, body)
    for r in body:
        if len(r) < 3:
            continue
        name = f"{r[0]}-{r[1]}"
        dist = None
        if dist_i is not None and dist_i < len(r):
            try:
                dist = float(r[dist_i])
            except ValueError:
                pass
        icohp = None
        if val_i is not None and val_i < len(r):
            try:
                icohp = float(r[val_i])
            except ValueError:
                pass
        meta[name] = (dist, icohp)
    return meta


def plot_panels(dat_path, png_path, target_dir=".", n_panels=8, ncols=4,
                erange=None, dpi=300, flip=True, title=None):
    """标准 pCOHP 分面图：每格一条键，标注 键名 / 键长 / ICOHP。"""
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except ImportError:
        return False, "未安装 matplotlib"

    dat_path = Path(dat_path)
    header, rows = _load_dat(dat_path)
    if not rows:
        return False, f"{dat_path.name} 里没有数据"

    ncol = min(len(header), min(len(r) for r in rows))
    energies = [r[0] for r in rows]

    cands = []
    for c in range(1, ncol):
        name = header[c]
        if "average" in name.lower():
            continue
        vals = [r[c] for r in rows]
        ic = _trapz_integral(energies, vals)
        cands.append((abs(ic), c, name, ic, vals))
    if not cands:
        return False, "没有可用的成键列"
    cands.sort(reverse=True)

    meta = _bond_meta(target_dir)
    picked = cands[:max(1, n_panels)]
    nrows = max(1, (len(picked) + ncols - 1) // ncols)

    fig, axes = plt.subplots(nrows, ncols, figsize=(2.55 * ncols, 3.0 * nrows),
                             squeeze=False, sharey=True)
    ymin = erange[0] if erange else max(-14.0, min(energies))
    ymax = erange[1] if erange else min(10.0, max(energies))
    letters = "abcdefghijklmnopqrstuvwxyz"

    for idx, (absic, c, name, ic, vals) in enumerate(picked):
        r_i, c_i = divmod(idx, ncols)
        ax = axes[r_i][c_i]
        ys = [(-1.0 if flip else 1.0) * v for v in vals]
        ax.plot(ys, energies, color="black", lw=1.1)
        ax.axvline(0.0, color="black", lw=1.0)
        ax.axhline(0.0, color="black", lw=1.0, ls=":")
        ax.set_ylim(ymin, ymax)

        xmax = max(0.05, max(abs(v) for v in ys) * 1.25)
        ax.set_xlim(-xmax * 0.55, xmax)

        dist, icohp = meta.get(name, (None, None))
        if icohp is None:
            icohp = ic
        lines = [name]
        if dist is not None:
            lines.append(f"d={dist:.2f} A")
        lines.append(f"ICOHP {icohp:+.2f} eV")
        ax.text(0.97, 0.97, "\n".join(lines), transform=ax.transAxes,
                ha="right", va="top", fontsize=7.2, fontweight="bold", linespacing=1.35)

        ax.text(0.06, 0.92, f"({letters[idx]})", transform=ax.transAxes,
                ha="left", va="top", fontsize=9, fontweight="bold")

        for s in ax.spines.values():
            s.set_linewidth(1.3)
        ax.tick_params(width=1.2, labelsize=7.5)
        if c_i == 0:
            ax.set_ylabel("Energy (eV)", fontsize=9, fontweight="bold")
        if r_i == nrows - 1:
            ax.set_xlabel("-COHP" if flip else "COHP", fontsize=9, fontweight="bold")

    for idx in range(len(picked), nrows * ncols):
        r_i, c_i = divmod(idx, ncols)
        axes[r_i][c_i].axis("off")

    last_r, last_c = divmod(len(picked) - 1, ncols)
    axes[last_r][last_c].text(1.02, 0.5, r"$E_F$", transform=axes[last_r][last_c].transAxes,
                              fontsize=10, fontweight="bold", va="center")

    if title:
        fig.suptitle(title, fontsize=11, fontweight="bold")
    fig.tight_layout(h_pad=0.6, w_pad=0.4)
    png_path = Path(png_path)
    png_path.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(png_path, dpi=dpi)
    plt.close(fig)
    return True, f"{png_path.name}（{len(picked)} 个面板）"


def ensure_curve_plots(target_dir=".", force=False, log=print):
    """有数据就补画缺的图；已存在的图默认不重画。返回生成的图片路径列表。"""
    target = Path(target_dir)
    made = []
    for dat_name, png_name, ylabel, tag in CURVE_FILES:
        dat, png = target / dat_name, target / png_name
        if not dat.is_file() or dat.stat().st_size == 0:
            continue
        if png.exists() and not force and png.stat().st_mtime >= dat.stat().st_mtime:
            log(f"  [i] {png_name} 已存在且不比数据旧，跳过")
            made.append(png)
            continue
        ok, msg = plot_curve(dat, png, ylabel=ylabel,
                             title=f"{'-' if tag == 'COHP' else ''}{tag} vs E - E$_F$",
                             flip=(tag == "COHP"))
        if ok:
            log(f"  [√] {msg}")
            made.append(png)
        else:
            log(f"  [!] {tag} 绘图失败: {msg}")
    return made
