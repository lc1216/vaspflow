# -*- coding: utf-8 -*-
"""cohp report —— 把 LOBSTER 的输出整理成可直接作图的 CSV 与一份数值报表。

输入（同目录）：
    COHPCAR.lobster / COOPCAR.lobster / COBICAR.lobster    曲线原始数据
    ICOHPLIST.lobster                                     每条键的积分值（ICOBI/ICOOP…）

产出：
    COHP_PLOT_DATA.dat / COOP_PLOT_DATA.dat / COBI_PLOT_DATA.dat   （已存在则复用）
    cohp_curves.csv         一行一个能量点，每列一条键（Average + 各键）
    cohp_pairs.csv          每条键一行：键名、键长、ICOBI/ICOOP/ICOMP 积分
    cohp_report.md          上面两部分的汇总说明
"""

import csv
from pathlib import Path

CURVES = (
    ("COHPCAR.lobster", "COHP_PLOT_DATA.dat", "COHP"),
    ("COOPCAR.lobster", "COOP_PLOT_DATA.dat", "COOP"),
    ("COBICAR.lobster", "COBI_PLOT_DATA.dat", "COBI"),
)


def _diagnose_lobster_out(path: Path):
    """从 lobsterout 里挑出解释"为什么没出曲线"的关键行。"""
    try:
        text = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return []
    keys = ("pcoHP analyses will be disabled".lower(), "bands", "skipping writing",
            "not enough memory", "memory", "not supported")
    out = []
    for line in text:
        s = line.strip()
        if not s or len(out) >= 4:
            continue
        low = s.lower()
        if any(k in low for k in keys):
            out.append(s[:110])
    return out


def _bands_need_from_out(path: Path):
    """从 lobsterout 里取 LOBSTER 要求的能带数（'you need to use at least N bands'）。"""
    import re
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    m = re.search(r"You are employing too few bands[\s\S]{0,300}?at least\s+(\d+)\s+bands",
                  text, re.IGNORECASE)
    if m:
        return int(m.group(1))
    m = re.search(r"at least\s+(\d+)\s+bands", text, re.IGNORECASE)
    return int(m.group(1)) if m else None


def _nbands_from_outcar(path: Path):
    """从 OUTCAR 取实际 NBANDS。"""
    import re
    try:
        text = path.read_text(encoding="utf-8", errors="ignore")
    except OSError:
        return None
    m = re.search(r"NBANDS\s*=\s*(\d+)", text)
    return int(m.group(1)) if m else None


def _icohp_value_index(target):
    """挑出真正要画的积分列：优先 ICOHP，其次最后一个数值列。"""
    from pathlib import Path as _P
    try:
        first = (_P(target) / "cohp_pairs.csv").read_text(encoding="utf-8").splitlines()[0]
        cols = [c.strip() for c in first.split(",")]
    except (OSError, IndexError):
        return None, "integral"
    for i, name in enumerate(cols):
        if name.upper() == "ICOHP":
            return i, name
    for i, name in enumerate(cols):
        if name.upper().startswith("ICOHP") and "ATOM" not in name.upper():
            return i, name
    return None, (cols[-1] if cols else "integral")


def _icohp_axis_label(target):
    import re
    _i, name = _icohp_value_index(target)
    name = (name or "").strip()
    # 泛化的 num1 / I4 之类的列名对读者没意义，统一显示成 ICOHP (eV)
    if not name or re.match(r"^(num|I)\d+$", name):
        return "ICOHP (eV)"
    return name


def _dat_names_look_stale(dat_path):
    """dat 表头里的键名是否没归一（含 No. 前缀 / BondNN 之类）。"""
    import re
    try:
        first = Path(dat_path).read_text(encoding="utf-8", errors="ignore").splitlines()[0]
    except (OSError, IndexError):
        return False
    pat = re.compile(r"^[A-Z][a-z]?\d+-[A-Z][a-z]?\d+$")
    names = [n for n in first.split() if "-" in n]
    if not names:
        return False
    return any(not pat.match(n) for n in names)


def build_plot_dat(car_path, dat_path, nbonds=None):
    """用稳健解析器把 *CAR.lobster 转成 *_PLOT_DATA.dat（宽表）。"""
    from .lobster_io import read_car

    car_path, dat_path = Path(car_path), Path(dat_path)
    if nbonds is None:
        # 用 ICOHPLIST 的行数估计键数
        try:
            from .lobster_io import read_icohplist
            _h, rows = read_icohplist(car_path.parent / "ICOHPLIST.lobster")
            nbonds = len(rows) or None
        except Exception:
            nbonds = None
    data = read_car(car_path, nbonds=nbonds)
    if data is None:
        raise ValueError("无法识别的文件格式")
    names = data.names()
    with open(dat_path, "w", encoding="utf-8") as f:
        f.write("# Energy(E-Ef)(eV)  " + "  ".join(f"{n:<16s}" for n in ["Average"] + names) + "\n")
        n_el = len(data.energies)
        for k in range(n_el):
            avg = sum(data.bonds[n][k] for n in names) / max(1, len(names))
            vals = [avg] + [data.bonds[n][k] for n in names]
            f.write(f"{data.energies[k]:16.6f}  " + "  ".join(f"{v:16.6f}" for v in vals) + "\n")
    # 顺带把 ICOHP 表写出来（分面图要用）
    pairs = Path(dat_path).parent / "cohp_pairs.csv"
    try:
        with open(pairs, "w", encoding="utf-8", newline="") as f:
            import csv as _csv
            w = _csv.writer(f)
            w.writerow(["atom1", "atom2", "distance", "ICOHP"])
            for n in names:
                a, _, b = n.partition("-")
                w.writerow([a, b, "", f"{data.icohp[n]:.6f}"])
    except OSError:
        pass
    return dat_path, len(names)


def _read_dat(path: Path):
    """读 *_PLOT_DATA.dat -> (表头列表, 行列表)。列以空白分隔。"""
    lines = [l for l in path.read_text(encoding="utf-8", errors="ignore").splitlines() if l.strip()]
    if not lines:
        return [], []
    header = lines[0].split()
    rows = []
    for line in lines[1:]:
        try:
            rows.append([float(x) for x in line.split()])
        except ValueError:
            continue
    return header, rows


def _num(tok):
    try:
        return float(tok)
    except (TypeError, ValueError):
        return None


def _read_icohplist(path: Path):
    """宽松解析 ICOHPLIST.lobster。

    LOBSTER 各版本列顺序略有差异，这里只抓"能认出来的部分"：
    以整数开头的行才算数据行，先取前两个原子标签，再把其余数字都收进来
    （第一个带小数的通常是键长，其后是积分值）。
    """
    out = []
    try:
        lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    except OSError:
        return out
    # 表头：第一个以数字开头的行之前的行，尝试取出列名
    global _ICOHP_HEADER
    _ICOHP_HEADER = []
    for raw in lines:
        s0 = raw.strip()
        if not s0:
            continue
        if s0.split()[0].lstrip("+-").isdigit():
            break
        _ICOHP_HEADER = [w for w in s0.replace("#", " ").split() if not w.replace(".", "").isdigit()]
    for raw in lines:
        s = raw.strip()
        if not s:
            continue
        toks = s.split()
        if not toks[0].lstrip("+-").isdigit():
            continue
        # 第一列通常是序号，不算进数值列
        body = toks[1:] if toks[0].lstrip("+-").isdigit() else toks
        nums = [(_num(t)) for t in body]
        floats = [v for v in nums if v is not None and abs(v) < 1e6]
        labels = [t for t, v in zip(body, nums) if v is None]
        # 去掉可能的纯符号列（如 '->'）
        labels = [t for t in labels if any(ch.isalpha() for ch in t)]
        row = {
            "raw": s,
            "atom1": labels[0] if labels else "",
            "atom2": labels[1] if len(labels) > 1 else "",
            "numbers": floats,
        }
        out.append(row)
    return out


def _write_curves(header, rows, stem: str, tag: str, out_dir: Path):
    """把一条曲线的数据写成宽表 CSV：一行一个能量点，每列一条键。"""
    out = out_dir / f"{stem}.csv"
    # 表头首列常是 "# Energy(E-Ef)(eV)"，去掉 "#" 以免 CSV 多出一列空白
    cols = list(header)
    if cols and cols[0] == "#":
        cols = cols[1:]
    elif cols and cols[0].startswith("#"):
        cols[0] = cols[0].lstrip("#").strip()
    with open(out, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(cols)
        for r in rows:
            w.writerow([f"{v:.8f}" if i else f"{v:.6f}" for i, v in enumerate(r)])
    return out


def run_cohp_report_workflow(args=None):
    """cohp report [目录] —— 生成 CSV 曲线数据 + 数值报表。"""
    args = list(args or [])
    force_plot = "--replot" in args or "-f" in args
    plot_only = "--plot-only" in args
    no_plot = "--no-plot" in args
    n_panels = 8
    for a in args:
        if a.startswith("--panels="):
            try:
                n_panels = max(1, int(a.split("=", 1)[1]))
            except ValueError:
                pass
    no_panels = "--no-panels" in args
    top_n = None
    sort_mode = "element"
    for a in args:
        if a.startswith("--sort="):
            sort_mode = a.split("=", 1)[1].strip().lower()
    for a in args:
        if a.startswith("--top="):
            try:
                top_n = max(1, int(a.split("=", 1)[1]))
            except ValueError:
                pass
    args = [a for a in args
            if not a.startswith("--panels=") and not a.startswith("--top=")
            and not a.startswith("--sort=") and a != "--no-panels"]
    args = [a for a in args if a not in ("--replot", "-f", "--plot-only", "--no-plot")]
    target = Path(".")
    for a in args:
        if not a.startswith("-"):
            target = Path(a)
    target = target.resolve()

    print("\n" + "=" * 88)
    print(f" 📊 VASPFLOW COHP REPORT  ➡️  {target}")
    print("=" * 88)

    cars = {name: target / name for name, _dat, _tag in CURVES}
    present = {k: v for k, v in cars.items() if v.is_file() and v.stat().st_size > 0}
    # 已经解析过（只有 *_PLOT_DATA.dat）也算能用
    have_dat = {dat for _car, dat, _tag in CURVES
                if (target / dat).is_file() and (target / dat).stat().st_size > 0}

    if (target / "cohp_curves.csv").is_file():
        have_dat = set(have_dat) | {"COHP_PLOT_DATA.dat"}
    if (target / "cohp_pairs.csv").is_file():
        have_dat = set(have_dat) | {"COHP_PLOT_DATA.dat"}

    if plot_only:
        if not present and not have_dat:
            print("[-] --plot-only 需要已有 COHPCAR.lobster / *_PLOT_DATA.dat / cohp_curves.csv")
            print("=" * 88)
            return 1
        print("[i] --plot-only：只补生成图片，不重做数据")
        try:
            from .plot import ensure_curve_plots, plot_integrals
            ensure_curve_plots(target, force=force_plot)
            if not no_panels:
                from .plot import plot_panels
                dat = target / "COHP_PLOT_DATA.dat"
                if dat.is_file():
                    ok, msg = plot_panels(dat, target / "cohp_panels.png",
                                          target_dir=target, n_panels=n_panels, flip=True)
                    if ok:
                        print(f"  [√] {msg}")
            if (target / "cohp_pairs.csv").is_file() or (target / "cohp_curves.csv").is_file():
                ok, msg = plot_integrals(target / "cohp_pairs.csv",
                                         target / "cohp_integrals.png",
                                         axis_label=_icohp_axis_label(target),
                                         top=top_n,
                                         curves_csv=target / "cohp_curves.csv",
                                         sort=sort_mode)
                if ok:
                    print(f"  [√] {msg}")
        except Exception as exc:
            print(f"  [!] 绘图模块出错: {exc}")
        print("=" * 88)
        return 0

    # 清掉旧版本留下的 _wide/_long 文件，避免混淆
    for stale_pat in ("*_curves_wide.csv", "*_curves_long.csv"):
        for stale in target.glob(stale_pat):
            try:
                stale.unlink()
                print(f"  [i] 已删除旧格式文件 {stale.name}")
            except OSError:
                pass

    if not present and not have_dat:
        print("[-] 没有找到 COHPCAR.lobster / COOPCAR.lobster / COBICAR.lobster")
        _need = _bands_need_from_out(target / "lobsterout")
        _have = _nbands_from_outcar(target / "OUTCAR")
        _why = _diagnose_lobster_out(target / "lobsterout")
        if _need:
            _fix = _need + 20
            print(f"    LOBSTER 的硬性要求: NBANDS ≥ {_need} 条（基函数总数）")
            if _have:
                print(f"    你当前 OUTCAR: NBANDS = {_have}"
                      + ("  ← 太少，pCOHP 被禁用" if _have < _need else ""))
            print(f"    → 把 INCAR 里 NBANDS 设成 {_fix} 左右，重算单点后重跑 LOBSTER")
        if _why:
            print("    LOBSTER 自己给出的原因：")
            for line in _why:
                print(f"      {line}")
            print("    处理办法（按顺序试）：")
            print("      1) 把 INCAR 的 NBANDS 设成**正好等于**基函数总数（少了禁用 pCOHP，多了忽略高能带同样跳过 COHPCAR）")
            print("      2) 收窄 lobsterin 里的 COHPstartEnergy / COHPendEnergy 或减少成键对")
            print("      3) 减小体系（原子数越少，投影矩阵越小）")
        else:
            print("    常见原因：lobsterin 里写了 skipCOHP/skipCOOP/skipCOBI，")
            print("    或者运行 LOBSTER 时选的曲线模式是『不输出曲线』。")
            print("    处理办法：")
            print("      1) grep -n 'skip' lobsterin          # 看有没有 skip*")
            print("      2) 删掉对应那行（或重新跑 cohp 选模式 1/2/3）")
            print("      3) sbatch lobster_slurm.sh           # WAVECAR 在，不用重算 VASP")
        print("=" * 88)
        return 1

    made = []
    # ---------------- 1. 曲线 -> .dat -> CSV ----------------
    for name, dat_name, tag in CURVES:
        car = target / name
        if name not in present and dat_name not in have_dat:
            continue
        dat = target / dat_name
        # 有原始 CAR 就重建 dat：旧版本写出的键名可能没归一（No.10-Fe18-O70），
        # 重建后分组才能按中心原子对齐。
        need_build = car.is_file() and (
            not dat.exists() or dat.stat().st_size == 0
            or dat.stat().st_mtime < car.stat().st_mtime
            or _dat_names_look_stale(dat))
        if need_build:
            try:
                build_plot_dat(car, dat)
            except Exception as exc:
                print(f"  [!] {name} 解析失败: {exc}")
                continue
        if not dat.is_file():
            continue          # 只有 cohp_pairs.csv、没有曲线数据
        header, rows = _read_dat(dat)
        if not rows:
            print(f"  [!] {dat.name} 里没有数据行")
            continue
        out_csv = _write_curves(header, rows, f"{tag.lower()}_curves", tag, target)
        made.append(out_csv)
        print(f"  [√] {name}: {len(rows)} 个能量点 × {len(header) - 1} 条键 -> {out_csv.name}")

    # ---------------- 2. ICOHPLIST -> 报表 ----------------
    icohp = target / "ICOHPLIST.lobster"
    pairs = _read_icohplist(icohp) if icohp.is_file() else []
    if pairs:
        cols = max((len(p["numbers"]) for p in pairs), default=0)
        pairs_csv = target / "cohp_pairs.csv"
        with open(pairs_csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            names = [n for n in (globals().get("_ICOHP_HEADER") or []) if len(n) > 1]
            # 表头通常形如 No. atom1 atom2 distance ICOHP ...；去掉原子列，剩下的当数值列名
            names = [n for n in names if n.lower() not in ("no.", "no", "atom1", "atom2", "index")]
            if len(names) >= cols:
                colnames = names[:cols]
            elif cols == 2:
                colnames = ["distance", "ICOHP"]
            elif cols == 3:
                colnames = ["distance", "ICOBI", "ICOHP"]
            elif cols == 4:
                colnames = ["distance", "ICOBI", "ICOHP", "ICOHP/atom"]
            elif cols == 5:
                # LOBSTER 6 自旋体系：ICOBI, ICOHP_up, ICOHP_dn, ICOHP_total
                colnames = ["distance", "ICOBI", "ICOHP_up", "ICOHP_dn", "ICOHP"]
            else:
                colnames = ["distance"] + [f"I{i}" for i in range(1, cols)]
            head = ["atom1", "atom2"] + colnames
            w.writerow(head)
            for p in pairs:
                vals = [f"{v:g}" for v in p["numbers"]] + [""] * (cols - len(p["numbers"]))
                w.writerow([p["atom1"], p["atom2"]] + vals)
        made.append(pairs_csv)
        print(f"  [√] ICOHPLIST.lobster: {len(pairs)} 条键 -> {pairs_csv.name}")
    else:
        print("  [i] 没有 ICOHPLIST.lobster（只出曲线数据）")

    # ---------------- 3. Markdown 汇总 ----------------
    md = target / "cohp_report.md"
    with open(md, "w", encoding="utf-8") as f:
        f.write(f"# COHP 报表 — {target.name}\n\n")
        f.write("## 曲线数据\n\n")
        f.write("| 来源 | 能量点 | 曲线数 | CSV |\n|---|---|---|---|\n")
        for tag in ("cohp", "coop", "cobi"):
            dat = target / f"{tag.upper()}_PLOT_DATA.dat"
            if not dat.exists():
                continue
            header, rows = _read_dat(dat)
            f.write(f"| {tag.upper()}CAR.lobster | {len(rows)} | {max(len(header) - 1, 0)} "
                    f"| `{tag}_curves.csv` |\n")
        if pairs:
            f.write("\n## 每条键的积分值\n\n")
            f.write("> 数值列按文件原样保留（不同 LOBSTER 版本列顺序略有差异），"
                    "`num1` 通常是键长(Å)，其后依次是 ICOBI / ICOHP / ICOOP 的积分。\n\n")
            try:
                _hdr = (target / "cohp_pairs.csv").read_text(encoding="utf-8").splitlines()[0].split(",")
                _names = [h.strip() for h in _hdr[2:]]
            except (OSError, IndexError):
                _names = [f"num{i + 1}" for i in range(cols)]
            f.write("| 原子1 | 原子2 | " + " | ".join(_names) + " |\n")
            f.write("|---" * (2 + cols) + "|\n")
            for p in pairs[:200]:
                vals = [f"{v:g}" for v in p["numbers"]] + [""] * (cols - len(p["numbers"]))
                f.write(f"| {p['atom1']} | {p['atom2']} | " + " | ".join(vals) + " |\n")
            if len(pairs) > 200:
                f.write(f"\n（共 {len(pairs)} 条，完整数据见 `cohp_pairs.csv`）\n")
    made.append(md)
    print(f"  [√] {md.name}")

    # ---------------- 4. 曲线图片（缺哪张补哪张） ----------------
    if no_plot:
        print("\n[i] --no-plot：跳过绘图")
    else:
        try:
            from .plot import ensure_curve_plots, plot_integrals
            print("\n[*] 生成曲线图片：")
            ensure_curve_plots(target, force=force_plot)
            if not no_panels:
                from .plot import plot_panels
                dat = target / "COHP_PLOT_DATA.dat"
                if dat.is_file():
                    ok, msg = plot_panels(dat, target / "cohp_panels.png",
                                          target_dir=target, n_panels=n_panels,
                                          flip=True)
                    if ok:
                        print(f"  [√] {msg}")
                        made.append(target / "cohp_panels.png")
                    else:
                        print(f"  [!] 分面图失败: {msg}")
            if (target / "cohp_pairs.csv").is_file() or (target / "cohp_curves.csv").is_file():
                ok, msg = plot_integrals(target / "cohp_pairs.csv",
                                         target / "cohp_integrals.png",
                                         axis_label=_icohp_axis_label(target),
                                         top=top_n,
                                         curves_csv=target / "cohp_curves.csv",
                                         sort=sort_mode)
                if ok:
                    print(f"  [√] {msg}")
                    made.append(target / "cohp_integrals.png")
                else:
                    print(f"  [i] 积分图跳过: {msg}")
        except Exception as exc:
            print(f"  [!] 绘图模块出错: {exc}")

    print("\n[*] 产出文件：")
    for p in made:
        print(f"      {p.name}")
    print("\n    作图：宽表第一列是能量(eV，相对 E_F)，其余每列一条键；")
    print("         长表适合 pandas/matplotlib 直接 groupby 画。")
    print("=" * 88)
    return 0
