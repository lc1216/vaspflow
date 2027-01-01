# -*- coding: utf-8 -*-
"""pack —— 辅助工具：在任意根目录下按层级扫描文件，提取打包。

两种层级

    depth 1：  <体系>/<子目录>/<分子名>/            —— 例如 Al/001/H2O/
    depth 2：  <体系>/<子目录>/<分子名>/d*/wf/      —— 例如 Al/001/H2O/d2.00/wf/

其中 <子目录> 不限定叫 001（可以是 001 / 001_v2 / 任意名字）。
工具取**所有命中目录里文件名交集**（每个名字只列一次），让你选一个打包到根目录。
"""
import csv
import re
from core import unique_labels
import tarfile
from pathlib import Path


def _safe_stat(p: Path):
    try:
        return p.stat()
    except OSError:
        return None


def scan_levels(root: Path, max_depth=5, min_dirs=1, include_empty=True):
    """扫描出所有"可打包的层级"。

    对 depth = 1..max_depth，取该层的所有目录，若它们有共同文件（且目录数 >= min_dirs），
    就认为这一层是可打包的。例如 CIF 下：
        depth 1  CIF/Al                 （8 个）
        depth 2  CIF/Al/001             （体系/子目录）
        depth 3  CIF/Al/001/H2O         （分子目录）
        depth 4  CIF/Al/001/H2O/d2.00   （距离目录）← 常常就是你想打包的中间层
        depth 5  .../d2.00/wf           （功函数目录）

    返回 [(depth, dirs, common_files), ...]，按 depth 升序。
    """
    out = []
    # depth 0：根目录自身（如 CeO3_v2/CHGCAR 这类直接放在体系目录下的文件）
    root_cand = candidate_files([root])
    if root_cand or include_empty:
        out.append((0, [root], root_cand))
    for d in range(1, max_depth + 1):
        pattern = "*/" * (d - 1) + "*"
        try:
            dirs = sorted(p for p in root.glob(pattern) if p.is_dir())
        except OSError:
            continue
        if len(dirs) < min_dirs:
            continue
        cand = candidate_files(dirs)
        # 至少要有 2 个目录共享同一个文件，才算"可打包的层级"
        need = 1 if min_dirs <= 1 else 2
        if cand and max(cand.values()) >= need:
            out.append((d, dirs, cand))
        elif include_empty:
            out.append((d, dirs, cand))
    return out


def _rel(root: Path, d: Path) -> str:
    try:
        return str(d.relative_to(root)) or "."
    except ValueError:
        return str(d)


def common_files(dirs):
    """所有目录都有的文件名（只保留非空普通文件）。"""
    common = None
    for d in dirs:
        names = set()
        try:
            for p in d.iterdir():
                if p.is_file():
                    st = _safe_stat(p)
                    if st is not None and st.st_size > 0:
                        names.add(p.name)
        except OSError:
            pass
        common = names if common is None else (common & names)
        if not common:
            return set()
    return common or set()



def candidate_files(dirs):
    """每个文件名在各目录里的出现次数 {name: count}（非空普通文件）。

    比"所有目录都有"的严格交集实用：像 wf_report.csv 这种只在部分构型里
    生成过的文件，也应该能被选中打包。
    """
    counts = {}
    for d in dirs:
        try:
            for p in d.iterdir():
                if not p.is_file():
                    continue
                st = _safe_stat(p)
                if st is None or st.st_size <= 0:
                    continue
                counts[p.name] = counts.get(p.name, 0) + 1
        except OSError:
            continue
    return counts




def arcnames(root: Path, dirs, filename, sys_levels=1):
    """生成包内路径：只保留"CIF 下的一级文件夹名" + 距离层（d2.00 这类），其余层级压平。

    例如 153 个目录
        Al/001/H2O/d2.00/wf, Al/001/H2O/d2.10/wf, Mo/001_v2/H2O/d2.00/wf, ...
    打包 LOCPOT 后得到
        Al/d2.00/LOCPOT, Al/d2.10/LOCPOT, Mo/d2.00/LOCPOT, ...
    —— `001` / `001_v2` / `H2O` / `wf` 这些中间层都丢掉；同一体系同一距离不会重名。
    若仍重名（例如同一体系下有多个分子目录且都没有 d* 层），自动补充更多层级并加 _2、_3 后缀。
    """
    rels = [d.relative_to(root).parts for d in dirs]
    if not rels:
        return []
    labels = unique_labels(root, dirs)

    def build(levels_keep, keep_dstar):
        res = []
        for r, lab in zip(rels, labels):
            parts = Path(lab).parts if lab else ()
            rest = r[len(parts):]
            if keep_dstar:
                parts = tuple(parts) + tuple(x for x in rest if re.match(r"^[dD]\d", x))
            else:
                parts = tuple(parts) + tuple(r[i] for i in levels_keep if i >= len(parts))
            res.append(Path(*parts) / filename if parts else Path(filename))
        return res

    # 先试：一级体系名 + d*
    out = build([], True)
    if len(set(out)) == len(out):
        return out

    # 重名 -> 保留所有取值不同的列
    depth = min(len(r) for r in rels)
    varying = [i for i in range(depth) if len({r[i] for r in rels}) > 1]
    out = build([i for i in varying if i >= sys_levels], False)

    seen, final = {}, []
    for pth in out:
        n = seen.get(pth, 0) + 1
        seen[pth] = n
        final.append(pth if n == 1 else pth.with_name(f"{pth.stem}_{n}{pth.suffix}"))
    return final


WF_CSV_MAP = {
    "E_fermi_eV": ("wf_E_fermi.csv", "E_fermi_eV"),
    "E_vac_eV": ("wf_E_vac.csv", "E_vac_eV"),
    "work_function_eV": ("wf_work_function.csv", "work_function_eV"),
}


def _strip_d(cfg: str) -> str:
    """d2.00 -> 2.00（只去掉紧跟在 d 后面的数字前缀）。"""
    s = str(cfg).strip()
    if len(s) > 1 and s[0] in "dD" and (s[1].isdigit() or s[1] == "."):
        return s[1:]
    return s


def _config_key(cfg: str):
    """把 d2.00 / d2.10 / d3.60 这类名字按数值排序。"""
    m = re.match(r"^[dD]\s*([0-9]*\.?[0-9]+)", str(cfg).strip())
    if m:
        try:
            return (0, float(m.group(1)), str(cfg))
        except ValueError:
            pass
    return (1, 0.0, str(cfg))


def merge_wf_csv(root: Path, dirs, filename="wf_report.csv", log=print):
    """把各体系的 wf_report.csv 合并成三张**宽表**：第一列是构型（d2.00…），
    之后每个体系占一列。

        config,Al,Mo,Nb,Ta,Ti_c,Ti_h,TiO2,V
        d2.00,-0.4919,-0.4106,...
        d2.10,-0.5033,-0.3996,...

    返回写出的文件列表。
    """
    systems = []                 # 按目录顺序（已排序）收集体系名
    values = {k: {} for k in WF_CSV_MAP}     # key -> {(system, config): value}
    configs = set()
    found = 0

    labels = unique_labels(root, dirs)
    for d, system in zip(dirs, labels):
        src = d / filename
        if not src.exists():
            continue
        if system not in systems:
            systems.append(system)
        try:
            with open(src, "r", encoding="utf-8", errors="ignore", newline="") as f:
                reader = csv.DictReader(f)
                if not reader.fieldnames:
                    continue
                for row in reader:
                    cfg = (row.get("config") or "").strip()
                    if not cfg:
                        continue
                    configs.add(cfg)
                    for key in WF_CSV_MAP:
                        val = (row.get(key) or "").strip()
                        if val:
                            values[key][(system, cfg)] = val
            found += 1
        except OSError:
            continue

    if not found:
        log(f"  [!] 没有找到可合并的 {filename}")
        return []

    cols = list(systems)
    rows_cfg = sorted(configs, key=_config_key)

    out_paths = []
    for key, (out_name, col) in WF_CSV_MAP.items():
        data = values[key]
        if not data:
            continue
        out = root / out_name
        with open(out, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["距离"] + cols)
            for cfg in rows_cfg:
                w.writerow([_strip_d(cfg)] + [data.get((s, cfg), "") for s in cols])
        out_paths.append(out)
        log(f"  [√] {out.name}  ({len(rows_cfg)} 行 × {len(cols)} 个体系)")
    return out_paths


def _fmt(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n/1024:.1f} KB"
    if n < 1024 ** 3:
        return f"{n/1024**2:.1f} MB"
    return f"{n/1024**3:.2f} GB"


def _raw_split(raw: str):
    """把 "CHGCAR POSCAR,INCAR" 拆成文件名列表。"""
    return [x for x in raw.replace(",", " ").replace("，", " ").split() if x]


def _fmt_bytes(n):
    for unit in ("B", "KB", "MB", "GB", "TB"):
        if n < 1024 or unit == "TB":
            return f"{n:.1f} {unit}"
        n /= 1024.0


def _make_progress(total_bytes, log=print):
    """返回 update(nbytes, label)：终端下画一条单行进度条，重定向时按文件打点。"""
    import sys
    import time

    stream = sys.stdout
    is_tty = bool(getattr(stream, "isatty", lambda: False)())
    state = {"done": 0, "t": 0.0, "label": "", "pct": -10.0}

    def update(nbytes, label=""):
        state["done"] += nbytes
        now = time.time()
        frac = (state["done"] / total_bytes) if total_bytes else 1.0
        frac = min(max(frac, 0.0), 1.0)
        if is_tty:
            if (now - state["t"]) < 0.12 and nbytes:
                return
            state["t"] = now
            width = 28
            filled = int(frac * width)
            bar = "█" * filled + "░" * (width - filled)
            line = (f"\r      [{bar}] {frac * 100:5.1f}%  "
                    f"{_fmt_bytes(state['done'])} / {_fmt_bytes(total_bytes)}  {label[:44]}")
            stream.write(line + "   ")
            stream.flush()
        else:
            # 重定向到日志时：换文件或每涨 10% 打一行，避免刷屏
            pct = frac * 100.0
            if label != state["label"] or pct - state["pct"] >= 10.0:
                state["label"] = label
                state["pct"] = pct
                log(f"      ... {label}  {pct:5.1f}%  "
                    f"{_fmt_bytes(state['done'])} / {_fmt_bytes(total_bytes)}")

    def finish():
        if is_tty:
            stream.write("\r" + " " * 78 + "\r")
            stream.flush()

    return update, finish


def _open_tar(out: Path, choice: str, level: int = 6):
    """按选择的压缩方式打开 tar，返回 (tf, finalize)。

    choice:
        none  -> 纯 tar（不压缩，最快，体积大）
        fast  -> gzip 1 级
        gzip  -> gzip 指定 level（默认 6）
        pigz  -> 系统的 pigz（多线程 gzip，需要已安装）
        zstd  -> 系统的 zstd（比 gzip 快很多，需要已安装）
    """
    import shutil
    import subprocess as sp

    if choice == "pigz" and shutil.which("pigz"):
        proc = sp.Popen(["pigz", f"-{max(1, min(level, 9))}", "-c", "-p", "0"],
                        stdin=sp.PIPE, stdout=open(out, "wb"))
        tf = tarfile.open(fileobj=proc.stdin, mode="w|")

        def finalize():
            tf.close()
            proc.stdin.close()
            proc.wait()

        return tf, finalize

    if choice == "zstd" and shutil.which("zstd"):
        proc = sp.Popen(["zstd", "-3", "-T0", "-o", str(out), "-f"],
                        stdin=sp.PIPE)
        tf = tarfile.open(fileobj=proc.stdin, mode="w|")

        def finalize():
            tf.close()
            proc.stdin.close()
            proc.wait()

        return tf, finalize

    if choice == "none":
        tf = tarfile.open(out, "w")
        return tf, tf.close

    tf = tarfile.open(out, "w:gz", compresslevel=level)
    return tf, tf.close


class _CountingReader:
    """包一层文件对象，读多少就推进多少进度。"""

    def __init__(self, fh, update, label):
        self.fh = fh
        self.update = update
        self.label = label

    def read(self, size=-1):
        data = self.fh.read(size if (size and size > 0) else 8 * 1024 * 1024)
        if data:
            self.update(len(data), self.label)
        return data


def _add_with_progress(tf, path, arcname, update):
    """把文件写进 tar，边写边推进进度条。"""
    info = tf.gettarinfo(str(path), arcname=arcname)
    with open(path, "rb") as fh:
        tf.addfile(info, _CountingReader(fh, update, arcname))


def ask_compression(planned_bytes, log=print, interactive=True):
    """在打包前询问压缩方式（位于流程末尾的选择项，而非命令行参数）。

    返回 none / fast / gzip / pigz / zstd。
    """
    size = _fmt_bytes(planned_bytes)
    big = planned_bytes > 200 * 1024 * 1024
    default = "fast" if big else "gzip"
    if not interactive:
        return default
    log("")
    log(f"[*] 压缩方式（原始合计 {size}）——")
    log("      [1] gzip 6 级   体积最小，较慢")
    log("      [2] gzip 1 级   快 2–3 倍，体积略大" + ("   ← 默认（数据量大）" if big else ""))
    log("      [3] 不压缩      仅 tar，最快，体积最大")
    log("      [4] pigz        多线程 gzip（需已安装 pigz）")
    log("      [5] zstd        压缩比更高（需已安装 zstd）" + ("   ← 默认" if not big else ""))
    pick = input(f"  [?] 选择压缩方式 (1-5, 回车默认 "
                 f"{'2' if big else '1'}): ").strip() or ("2" if big else "1")
    return {"1": "gzip", "2": "fast", "3": "none", "4": "pigz", "5": "zstd"}.get(pick, default)


def pack_multi(root: Path, levels_map: dict, filenames, out_name=None, log=print,
               compress=None, out_dir=None, out_tag=None):
    """跨多个层级打包指定文件名（mode 2）。

    levels_map: {depth: [dirs...]}
    filenames : ["CHGCAR", "POSCAR", ...]

    包内路径保留相对 root 的完整层级，避免不同深度的同名文件互相覆盖。
    """
    import tarfile

    targets = []
    for depth in sorted(levels_map):
        for d in levels_map[depth]:
            for fn in filenames:
                p = Path(d) / fn
                if p.is_file() and p.stat().st_size > 0:
                    targets.append((p, str(p.relative_to(root))))
    if not targets:
        log("  [!] 选中的层级里没有这些文件")
        return 1

    sizes = [(p.stat().st_size, p, arc) for p, arc in targets]
    planned = sum(s for s, _p, _a in sizes)
    level = 1 if planned > 200 * 1024 * 1024 else 6
    mode_name = compress or ask_compression(planned, log=log)
    if mode_name == "fast":
        level, mode_name = 1, "gzip"

    if out_name is None:
        base = "_".join(filenames) if len(filenames) <= 2 else f"{len(filenames)}files"
        depths = "-".join(str(d) for d in sorted(levels_map))
        _ext = ".tar" if mode_name == "none" else (
            ".tar.zst" if mode_name == "zstd" else ".tar.gz")
        prefix = f"{out_tag}_" if out_tag else ""
        out_name = f"{prefix}{base}_depth{depths}{_ext}"
    out = (Path(out_dir) if out_dir else root) / out_name
    log("")
    log(f"[*] 计划打包 {len(targets)} 个文件，原始合计 {_fmt(planned)}：")
    for i, (s, p, arc) in enumerate(sizes, 1):
        log(f"      [{i}/{len(targets)}] {arc:<52s} {_fmt(s):>10s}")
    if planned > 200 * 1024 * 1024 and compress is None:
        log("[i] 总量 >200 MB，压缩方式已在上一步选择（默认 gzip 1 级）")
    _hint = {"none": "不压缩（最快）", "gzip": f"gzip {level} 级",
             "pigz": "pigz 多线程", "zstd": "zstd 多线程"}
    log(f"[*] 开始打包（{_hint.get(mode_name, mode_name)}）…")

    import time as _time

    t0 = _time.time()
    total = 0
    update, finish = _make_progress(planned, log=log)
    tf, finalize = _open_tar(out, mode_name, level)
    for _s, p, arc in sizes:
        _add_with_progress(tf, p, arc, update)
        total += _s
    finalize()
    finish()

    _dt = _time.time() - t0
    log(f"      用时 {_dt:.1f}s（{planned / max(_dt, 1e-6) / 1e6:.1f} MB/s）")
    log(f"[√] 已打包: {out}")
    log(f"      {len(targets)} 个文件，原始 {_fmt(total)} → 压缩后 {_fmt(out.stat().st_size)}")
    by_depth = {}
    for p, _arc in targets:
        depth = len(p.relative_to(root).parts) - 1
        by_depth[depth] = by_depth.get(depth, 0) + 1
    log("      按层级: " + ", ".join(f"depth {k}: {v} 个" for k, v in sorted(by_depth.items())))
    log("      包内保留相对路径（如 nfpp/cdd/CHGCAR），不会重名。")
    log("=" * 92)
    return 0


def _pack_main(args=None):
    """wf pack [根目录] [--depth=N] [--name=LOCPOT] [--list] [--out=名字]"""
    args = list(args or [])
    root = Path(".")
    depth = None
    name = None
    list_only = False
    merge_csv = None
    out_name = None
    mode_sel = None          # single / multi
    names_sel = None         # multi 模式的文件名列表
    compress_sel = None      # none / fast / gzip / pigz / zstd
    levels_sel = None        # multi 模式的层级列表
    roots = []               # 可指定多个文件夹：逐个独立打包
    min_dirs = 1             # 默认每一层都列出（--min-dirs=N 可收紧）
    out_tag_arg = None        # --tag= 显式指定压缩包名前缀（多根目录同名时自动去重）
    for a in args:
        if a.startswith("--depth="):
            _raw = a.split("=", 1)[1]
            if "," in _raw or " " in _raw:
                levels_sel = [int(x) for x in _raw.replace(",", " ").split() if x.isdigit()]
            else:
                depth = int(_raw)
        elif a.startswith("--name="):
            _nm = a.split("=", 1)[1]
            name = _nm
            names_sel = [x.strip() for x in _nm.replace("，", ",").split(",") if x.strip()]
        elif a.startswith("--out="):
            out_name = a.split("=", 1)[1]
        elif a.startswith("--compress="):
            compress_sel = a.split("=", 1)[1].strip().lower()
        elif a in ("--no-compress", "--plain"):
            compress_sel = "none"
        elif a in ("--fast", "--quick"):
            compress_sel = "fast"
        elif a.startswith("--mode="):
            mode_sel = a.split("=", 1)[1].strip().lower()
        elif a.startswith("--levels="):
            levels_sel = [int(x) for x in a.split("=", 1)[1].replace(",", " ").split()
                          if x.isdigit()]
        elif a in ("--multi",):
            mode_sel = "multi"
        elif a in ("--single",):
            mode_sel = "single"
        elif a.startswith("--tag="):
            out_tag_arg = a.split("=", 1)[1].strip() or None
        elif a.startswith("--min-dirs="):
            try:
                min_dirs = max(1, int(a.split("=", 1)[1]))
            except ValueError:
                pass
        elif a in ("--list", "--dry-run", "-l"):
            list_only = True
        elif a == "--merge-csv":
            merge_csv = True
        elif a == "--no-merge-csv":
            merge_csv = False
        elif not a.startswith("-"):
            roots.append(Path(a))

    # ---- 多个文件夹：逐个独立处理，不触碰未指定的目录 ----
    if len(roots) > 1:
        # 排除 --tag=，由这里为每个根目录生成唯一标签
        flag_args = [x for x in args if x.startswith("-") and not x.startswith("--tag=")]
        name_counts = {}
        for r in roots:
            name_counts[r.name] = name_counts.get(r.name, 0) + 1
        print(f"\n[*] 指定了 {len(roots)} 个文件夹，将逐个独立打包（其余目录不受影响）：")
        for r in roots:
            tag_show = r.name if name_counts[r.name] == 1 else f"{r.parent.name}_{r.name}"
            print(f"      · {r}   （压缩包前缀: {tag_show}_）")
        rc_all = 0
        for idx, r in enumerate(roots, 1):
            tag = r.name if name_counts[r.name] == 1 else f"{r.parent.name}_{r.name}"
            print(f"\n{'#' * 92}")
            print(f"# [{idx}/{len(roots)}] {r}")
            print(f"{'#' * 92}")
            rc_all = _pack_main([str(r), f"--tag={tag}"] + flag_args) or rc_all
        return rc_all
    root = roots[0] if roots else Path(".")

    print("\n" + "=" * 92)
    print(f" 📦 VASPFLOW PACK: 层级扫描与打包  ➡️  {root.resolve()}")
    print("=" * 92)
    print("[i] 提示：不需要交互时可一次性给全参数，例如")
    print("      python vaspflow.py pack --depth=3 --name=wf_report.csv --merge-csv")


    if not root.is_dir():
        print(f"[-] 目录不存在: {root}")
        return 1

    out_dir = Path(".").resolve()      # 压缩包统一放在「执行命令的当前目录」
    # 指定了某个子文件夹时，压缩包名带上该文件夹名（如 CeO3_v2_CHGCAR_depth0.tar.gz）
    _root_abs, _cwd_abs = root.resolve(), Path(".").resolve()
    tag = out_tag_arg if out_tag_arg else (_root_abs.name if _root_abs != _cwd_abs else "")
    levels = scan_levels(root, max_depth=5, min_dirs=min_dirs)
    if not levels:
        print("[-] 没有任何一层的目录拥有共同文件")
        return 1

    # 列出所有可用层级，并把每层的共同文件名直接展示出来
    print(f"[*] 发现 {len(levels)} 个可打包的层级：")
    for d, dirs, cand in levels:
        sample = ", ".join(_rel(root, x) for x in dirs[:2])
        if len(dirs) > 2:
            sample += f", … 共 {len(dirs)} 个"
        full = sum(1 for c in cand.values() if c == len(dirs))
        print(f"\n    depth {d}  —  {len(dirs)} 个目录，可选文件 {len(cand)} 个"
              f"（其中 {full} 个是每个目录都有）")
        print(f"      路径示例: {sample}")
        ordered = sorted(cand.items(), key=lambda kv: (-kv[1], kv[0]))
        body = ", ".join(f"{n}({c}/{len(dirs)})" for n, c in ordered)
        if len(body) > 240:
            body = body[:240] + " …"
        print(f"      文件: {body}")

    if list_only:
        print("\n[i] --list 只列出，未打包。指定层级与文件即可打包，例如：")
        for d, _dirs, cand in levels:
            ordered = sorted(cand.items(), key=lambda kv: (-kv[1], kv[0]))
            if not ordered:
                continue
            first = ordered[0][0]
            print(f"      python vaspflow.py pack --depth={d} --name={first}")
        print("=" * 92)
        return 0

    # ---------- 模式选择：单一层级 / 跨多个层级 ----------
    if mode_sel is None and levels_sel is None:
        print("\n[*] 打包模式 ——")
        print("      [1] 单一层级：选一层，再从这一层的文件里挑几个打包")
        print("      [2] 多层级：选几层（如 1 和 3），把每层里指定文件名的文件都打进去")
        _mraw = input("  [?] 选择模式 (1/2, 回车默认 1): ").strip() or "1"
        mode_sel = "multi" if _mraw == "2" else "single"
    elif mode_sel is None:
        mode_sel = "multi"

    if mode_sel == "multi":
        avail = [l[0] for l in levels]
        if levels_sel is None:
            print(f"\n[*] 可选的层级: {avail}")
            _lraw = input("  [?] 要打包哪几层（空格或逗号分隔，如 1 3，回车默认全部）: ").strip()
            levels_sel = ([int(x) for x in _lraw.replace(",", " ").split() if x.isdigit()]
                          if _lraw else list(avail))
        levels_sel = [d for d in levels_sel if d in avail]
        if not levels_sel:
            print(f"[-] 指定的层级都不存在。可选: {avail}")
            return 1
        levels_map = {l[0]: l[1] for l in levels if l[0] in levels_sel}
        print(f"[*] 多层级模式：depth {', '.join(str(d) for d in sorted(levels_map))}"
              f"（共 {sum(len(v) for v in levels_map.values())} 个目录）")

        if not names_sel:
            pool = set()
            for d in levels_map.values():
                for x in d:
                    pool |= set(candidate_files([x]))
            # ---- 表格展示：每层一列，缺该文件显示 "-"，首列是序号 ----
            col_depths = sorted(levels_map)
            col_counts = {}
            for _d in col_depths:
                cnt = {}
                for _dir in levels_map[_d]:
                    for _fn, _c in candidate_files([_dir]).items():
                        cnt[_fn] = cnt.get(_fn, 0) + _c
                col_counts[_d] = cnt
            ordered = sorted(set().union(*[set(c) for c in col_counts.values()]))
            if not ordered:
                print("\n[-] 所选层级里都没有文件可打包。")
                return 1
            name_w = max([len(x) for x in ordered] + [8]) + 2
            hdr = f"  {'#':>4}  {'文件':<{name_w}}"
            for _d in col_depths:
                hdr += f" {('depth ' + str(_d)):>10}"
            print(f"\n[*] 可选文件（每层一列，数字=该层有几个目录含此文件，- 表示没有）：")
            print(hdr)
            print("  " + "-" * (len(hdr) - 2))
            for i, fn in enumerate(ordered, 1):
                line = f"  {i:>4}  {fn:<{name_w}}"
                for _d in col_depths:
                    c = col_counts[_d].get(fn, 0)
                    total = len(levels_map[_d])
                    line += f" {((str(c) + '/' + str(total)) if c else '-'):>10}"
                print(line)
            print("      提示：可输入序号（如 2 5、2-5）、文件名，或 all 全选")
            _nraw = input("\n  [?] 要打包的文件（序号或名字，空格/逗号分隔，all 全选）: ").strip()
            if _nraw.lower() == "all":
                names_sel = ordered
            else:
                by_idx = {str(i): fn for i, fn in enumerate(ordered, 1)}
                picked = []
                for tok in _raw_split(_nraw):
                    if "-" in tok:
                        a, _sep, b = tok.partition("-")
                        if a.isdigit() and b.isdigit():
                            for k in range(int(a), int(b) + 1):
                                if str(k) in by_idx:
                                    picked.append(by_idx[str(k)])
                            continue
                    picked.append(by_idx.get(tok, tok))
                seen = set()
                names_sel = []
                for fn in picked:
                    if fn in pool and fn not in seen:
                        seen.add(fn)
                        names_sel.append(fn)
                unknown = [x for x in picked if x not in pool]
                if unknown:
                    print(f"      [!] 忽略无效项: {' '.join(unknown)}")
            if not names_sel:
                print("    未选择文件，退出")
                return 0
        return pack_multi(root, levels_map, names_sel, out_name, log=print,
                          compress=compress_sel, out_dir=out_dir, out_tag=tag)

    # 选层级
    if depth is None:
        pick = [l for l in levels if l[0] == depth]
        raw = input(f"\n  [?] 选哪一层打包（输入 depth 值，回车默认最深层 {levels[-1][0]}）: ").strip() or str(levels[-1][0])
        if not raw.isdigit():
            print("    需要输入数字")
            return 1
        depth = int(raw)
    chosen_level = next((l for l in levels if l[0] == depth), None)
    if chosen_level is None:
        print(f"[-] depth {depth} 这一层没有共同文件。可选的: {[l[0] for l in levels]}")
        return 1
    _d, dirs, cand = chosen_level
    print(f"\n[*] 使用 depth {depth}：{len(dirs)} 个目录，可选文件 {len(cand)} 个")
    if not cand:
        print(f"    该层（depth {depth}）的目录里没有可打包文件（可能只是容器目录）。")
        return 1

    # 统计每个文件的大小与覆盖（覆盖不到的目录会被跳过，不影响打包）
    rows = []
    for fn in cand:
        sizes, missing = 0, []
        for d in dirs:
            pth = d / fn
            st = _safe_stat(pth) if pth.exists() else None
            if st is None:
                missing.append(d)
            else:
                sizes += st.st_size
        rows.append((fn, sizes, missing))
    rows.sort(key=lambda r: (-len(dirs) + len(r[2]), -r[1]))

    print(f"\n  {'#':>3}  {'文件名':<28} {'合计大小':>12}  覆盖")
    print(f"  {'-'*3}  {'-'*28} {'-'*12}  {'-'*10}")
    for i, (fn, sizes, missing) in enumerate(rows, 1):
        cov = f"{len(dirs)}/{len(dirs)}" if not missing else f"{len(dirs)-len(missing)}/{len(dirs)}"
        print(f"  {i:>3}  {fn:<28} {_fmt(sizes):>12}  {cov}")

    # 选文件
    if name:
        if name not in cand:
            print(f"\n[-] 这一层没有名为 {name} 的文件。可选: {', '.join(sorted(cand))}")
            return 1
        chosen = [name]
    else:
        raw = input(f"\n  [?] 要打包的文件（序号或名字，多个空格分隔，'all' 全部）: ").strip()
        if not raw:
            print("    未选择，退出")
            return 0
        if raw.lower() == "all":
            chosen = [fn for fn, _s, _m in rows]
        else:
            chosen = []
            by_idx = {str(i): fn for i, (fn, _s, _m) in enumerate(rows, 1)}
            by_name = {fn: fn for fn, _s, _m in rows}
            for tok in raw.replace(",", " ").split():
                if tok in by_idx:
                    chosen.append(by_idx[tok])
                elif tok in by_name:
                    chosen.append(tok)
                else:
                    print(f"  [!] 无法识别: {tok}")
            if not chosen:
                print("    没有有效选择，退出")
                return 1

    # 选的是 csv 报表 -> 先合并出三张总表（放在根目录），随后一起打进压缩包
    _WF_CSV_HINT = ("wf_", "workfunction", "dipole", "")
    csv_like = [fn for fn in chosen
                if fn.lower().endswith(".csv")
                and not any(k in fn.lower() for k in ("curves", "pairs", "chg_profile"))]
    do_merge = merge_csv
    if csv_like and do_merge is None:
        ans = input(f"\n  [?] 选中的 {', '.join(csv_like)} 是报表，是否同时整理成"
                    f"费米能级/真空能级/功函数三张合并表（并一起打包）？"
                    f"(y/n, 回车默认 y): ").strip().lower() or "y"
        do_merge = (ans == "y")

    extra_files = []
    if csv_like and do_merge:
        print("\n[*] 合并报表：")
        for fn in csv_like:
            extra_files.extend(merge_wf_csv(root, dirs, fn))
    elif csv_like:
        print("  [i] 按要求跳过合并")

    # 先估算总大小并决定压缩方式（文件名要用到 _mode）
    _planned = 0
    for _d in dirs:
        for _fn in chosen:
            _p = _d / _fn
            if _p.exists():
                try:
                    _planned += _p.stat().st_size
                except OSError:
                    pass
    _level = 1 if _planned > 200 * 1024 * 1024 else 6
    _mode = compress_sel or ask_compression(_planned)
    if _mode == "fast":
        _level, _mode = 1, "gzip"

    if out_name is None:
        base = "_".join(chosen) if len(chosen) <= 2 else f"{len(chosen)}files"
        if extra_files:
            base += "_merged"
        _ext = ".tar" if _mode == "none" else (
            ".tar.zst" if _mode == "zstd" else ".tar.gz")
        prefix = f"{tag}_" if tag else ""
        out_name = f"{prefix}{base}_depth{depth}{_ext}"
    out = (Path(out_dir) if out_dir else root) / out_name

    total, packed, missing_all = 0, 0, []
    plan = {}
    for fn in chosen:
        for idx, arc in enumerate(arcnames(root, dirs, fn)):
            plan[(idx, fn)] = arc

    import time as _time

    print(f"\n[*] 开始打包 {len(dirs)} 个目录 × {len(chosen)} 个文件"
          f"（原始合计 {_fmt(_planned)}）")
    _t0 = _time.time()
    _update, _finish = _make_progress(_planned, log=print)
    tf, finalize = _open_tar(out, _mode, _level)
    try:
        for idx, d in enumerate(dirs):
            for fn in chosen:
                pth = d / fn
                if not pth.exists():
                    missing_all.append(str(pth.relative_to(root)))
                    continue
                _add_with_progress(tf, pth, str(plan[(idx, fn)]), _update)
                total += pth.stat().st_size
                packed += 1
        for e in extra_files:
            if e.exists():
                _add_with_progress(tf, e, e.name, _update)
    finally:
        finalize()
    _finish()
    print(f"      用时 {_time.time() - _t0:.1f}s")

    print(f"\n[√] 已打包: {out}")
    print(f"      {packed} 个文件，原始 {_fmt(total)} → 压缩后 {_fmt(out.stat().st_size)}")
    if extra_files:
        print(f"      含 {len(extra_files)} 张合并表（{', '.join(e.name for e in extra_files)}），放在包内根目录")
    if missing_all:
        print(f"      [!] {len(missing_all)} 个路径缺少所选文件（已跳过）")
    print("  包内已去掉各目录相同的层级，只保留取值不同的部分（如 <体系>/d2.00/LOCPOT）。")
    print("  原文件保留未删除。")
    print("=" * 92)
    return 0


def run_pack_workflow(args=None):
    """pack 入口：Ctrl-C 时干净退出，不打印 traceback。"""
    try:
        return _pack_main(args)
    except KeyboardInterrupt:
        print("\n[!] 已取消（Ctrl-C）")
        return 130
