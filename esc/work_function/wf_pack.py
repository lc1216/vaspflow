# -*- coding: utf-8 -*-
"""wf pack —— 在体系根目录（如 CIF）下按层级扫描"每个目录都存在的文件"，可选打包。

两种层级

    depth 1：  <体系>/<子目录>/<分子名>/            —— 例如 Al/001/H2O/
    depth 2：  <体系>/<子目录>/<分子名>/d*/wf/      —— 例如 Al/001/H2O/d2.00/wf/

其中 <子目录> 不限定叫 001（可以是 001 / 001_v2 / 任意名字）。
工具取**所有命中目录里文件名交集**（每个名字只列一次），让你选一个打包到根目录。
"""
import tarfile
from pathlib import Path


def _safe_stat(p: Path):
    try:
        return p.stat()
    except OSError:
        return None


def collect_dirs(root: Path, depth: int):
    """按层级收集目录（递归查找，不限定恰好几层）。

    depth 1 -> 含结构文件的"分子"目录：<体系>/<子目录>/<分子名>/
               （排除 d*/ 这类距离目录）
    depth 2 -> 各距离目录里的 wf/：<体系>/<子目录>/<分子名>/d*/wf/
    """
    if depth == 2:
        return sorted({p for p in root.rglob("wf")
                       if p.is_dir() and p.parent.name.lower().startswith("d")})
    dirs = set()
    for poscar in root.rglob("POSCAR"):
        d = poscar.parent
        if d == root:
            continue
        if d.name.lower().startswith("d"):     # d2.00/ 这类距离目录不算
            continue
        if d.name.lower() in ("wf", "dos", "elf", "bader", "parchg", "cohp"):
            continue
        dirs.add(d)
    return sorted(dirs)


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



def _fmt(n):
    if n < 1024:
        return f"{n} B"
    if n < 1024 ** 2:
        return f"{n/1024:.1f} KB"
    if n < 1024 ** 3:
        return f"{n/1024**2:.1f} MB"
    return f"{n/1024**3:.2f} GB"


def run_wf_pack_workflow(args=None):
    """wf pack [根目录] [--depth=1|2] [--name=LOCPOT] [--list] [--out=名字]"""
    args = list(args or [])
    root = Path(".")
    depth = None
    name = None
    list_only = False
    out_name = None
    for a in args:
        if a.startswith("--depth="):
            depth = int(a.split("=", 1)[1])
        elif a.startswith("--name="):
            name = a.split("=", 1)[1]
        elif a.startswith("--out="):
            out_name = a.split("=", 1)[1]
        elif a in ("--list", "--dry-run", "-l"):
            list_only = True
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 📦 VASPFLOW WF PACK: 层级扫描与打包  ➡️  {root.resolve()}")
    print("=" * 92)

    if not root.is_dir():
        print(f"[-] 目录不存在: {root}")
        return 1

    # 自动判断层级：有 d*/wf 就用 depth 2
    if depth is None:
        d2 = collect_dirs(root, 2)
        depth = 2 if d2 else 1
        print(f"[*] 自动识别层级: depth {depth}"
              f"（{'<体系>/<001>/<分子>/d*/wf' if depth == 2 else '<体系>/<001>/<分子>'}）")

    dirs = collect_dirs(root, depth)
    if not dirs:
        print("[-] 没有匹配到任何目录")
        print("    depth 1 期望: <体系>/<子目录>/<分子名>/")
        print("    depth 2 期望: <体系>/<子目录>/<分子名>/d*/wf/")
        return 1

    # 分组显示
    groups = {}
    for d in dirs:
        rel = d.relative_to(root)
        parts = rel.parts
        key = parts[0] if parts else "."
        groups.setdefault(key, []).append(d)
    print(f"[*] 命中 {len(dirs)} 个目录，分布在 {len(groups)} 个体系：")
    for k in sorted(groups):
        print(f"      {k:<10s} {len(groups[k])} 个")

    common = common_files(dirs)
    if not common:
        print("\n[-] 这些目录没有共同的文件")
        return 1

    # 统计每个共同文件的大小与覆盖情况
    rows = []
    for fn in sorted(common):
        sizes, missing = 0, []
        for d in dirs:
            p = d / fn
            st = _safe_stat(p) if p.exists() else None
            if st is None:
                missing.append(d)
            else:
                sizes += st.st_size
        rows.append((fn, sizes, missing))
    rows.sort(key=lambda r: -r[1])

    print(f"\n[*] 所有目录都存在的文件（共 {len(rows)} 个，每个名字只列一次）：")
    print(f"  {'#':>3}  {'文件名':<28} {'合计大小':>12}  覆盖")
    print(f"  {'-'*3}  {'-'*28} {'-'*12}  {'-'*10}")
    for i, (fn, sizes, missing) in enumerate(rows, 1):
        cov = f"{len(dirs)}/{len(dirs)}" if not missing else f"{len(dirs)-len(missing)}/{len(dirs)}"
        print(f"  {i:>3}  {fn:<28} {_fmt(sizes):>12}  {cov}")

    if list_only:
        print("\n[i] --list：只列出，未打包")
        print("=" * 92)
        return 0

    # 选择
    if name:
        if name not in common:
            print(f"\n[-] {name} 不是所有目录都有的文件")
            return 1
        chosen = [name]
    else:
        raw = input(f"\n  [?] 输入要打包的文件名（序号或名字，多个用空格分隔，'all' 打包全部）: ").strip()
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

    # 打包
    if out_name is None:
        base = "_".join(chosen) if len(chosen) <= 2 else f"{len(chosen)}files"
        out_name = f"{base}_depth{depth}.tar.gz"
    out = root / out_name

    total, packed, missing_all = 0, 0, []
    with tarfile.open(out, "w:gz") as tf:
        for d in dirs:
            for fn in chosen:
                p = d / fn
                if not p.exists():
                    missing_all.append(str(p.relative_to(root)))
                    continue
                tf.add(p, arcname=str(p.relative_to(root)))
                total += p.stat().st_size
                packed += 1

    print(f"\n[√] 已打包: {out}")
    print(f"      {packed} 个文件，原始 {_fmt(total)} → 压缩后 {_fmt(out.stat().st_size)}")
    if missing_all:
        print(f"      [!] {len(missing_all)} 个路径缺少所选文件（已跳过）：")
        for m in missing_all[:5]:
            print(f"          {m}")
    print("  原文件保留未删除。")
    print("=" * 92)
    return 0
