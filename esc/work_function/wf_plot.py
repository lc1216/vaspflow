# -*- coding: utf-8 -*-
"""wf plot —— 画平面平均静电势曲线（功函数图）。

    V_avg(z) − E_Fermi  versus  z

数据来自 wf/LOCPOT（需要 LVHAR=.TRUE.）与 wf/OUTCAR 的 E-fermi。
产物：
  - wf_potential.csv   z(Å), V(eV), V_minus_Ef(eV)   —— 可拿去自己画
  - wf_potential.png   功函数示意图（需要 matplotlib；没有则只出 csv 并给提示）
"""
import csv
import tarfile
from pathlib import Path

import numpy as np

from .wf_report import _read_fermi, planar_profile, vacuum_level, vacuum_levels
from tools.pack import unique_labels
from .wf import detect_vacuum_axis, read_poscar_geometry


def plot_one(tdir: Path, out_name="wf_potential", shift="fermi", dpi=300,
              both=False, log=print):
    """在一个 wf/ 目录里画图，返回 (状态字符串, 生成的文���列表)。已有文件会被覆盖。"""
    if not (tdir / "LOCPOT").exists():
        return "缺少 LOCPOT", []
    if not (tdir / "OUTCAR").exists():
        return "缺少 OUTCAR", []
    if not (tdir / "POSCAR").exists():
        return "缺少 POSCAR", []

    cell, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
    axis_idx, axis_name = 2, "Z"
    if cell is not None and cart is not None:
        axis_idx, axis_name, _gap = detect_vacuum_axis(cell, cart)

    got = planar_profile(tdir, axis_idx)
    if got is None:
        return "LOCPOT/POSCAR 解析失败", []
    z, prof, zmax, L, zatom = got

    e_fermi = _read_fermi(tdir / "OUTCAR")
    if e_fermi is None:
        return "OUTCAR 无 E-fermi（未算完）", []
    _levels, _note = vacuum_levels(tdir, axis_idx)
    if _levels:
        e_vac = _levels[-1][1] if SIDE["value"] == "far" else _levels[0][1]
        note = _note
    else:
        e_vac, note = None, _note
    if e_vac is None:
        return f"真空能级提取失败: {note}", []

    v = prof - e_fermi if shift == "fermi" else prof.copy()
    made = []
    csv_path = tdir / f"{out_name}.csv"
    # csv 两列数据始终都写：第二列是绝对势，第三列是减去费米能级后的势。
    # --shift 只影响图里画哪一条，不影响 csv 内容。
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["z_Angstrom", "V_avg_eV", "V_minus_Ef_eV"])
        for zi, vi in zip(z, prof):
            w.writerow([f"{zi:.6f}", f"{vi:.6f}", f"{vi - e_fermi:.6f}"])
    made.append(csv_path)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        log(f"      {tdir}  功函数 = {e_vac - e_fermi:.4f} eV（无 matplotlib，只出 csv）")
        return "ok（仅 csv）", made

    fig, ax = plt.subplots(figsize=(6.4, 4.8), dpi=dpi)
    if both:
        # 两条都画：绝对势（灰）与减掉费米能级后的势（黑）
        ax.plot(z, prof, color="0.45", lw=1.2, label="V_avg")
        ax.plot(z, v, "k-", lw=1.6, label=r"V_avg $-$ $E_f$")
    else:
        ax.plot(z, v, "k-", lw=1.6)
    ef_line = 0.0 if shift == "fermi" else e_fermi
    ax.axhline(ef_line, color="red", ls="--", lw=1.2, label=r"$E_f$")
    plate = e_vac - (e_fermi if shift == "fermi" else 0.0)
    ax.axhline(plate, color="gray", ls=":", lw=1.0)
    groups = []
    for zz in np.sort(zatom):
        if groups and abs(zz - groups[-1][0]) < 0.6:
            groups[-1].append(zz)
        else:
            groups.append([zz])
    for g in groups:
        ax.axvline(float(np.mean(g)), color="k", ls="--", lw=0.6, alpha=0.35)
    xa = L * 0.82
    ax.annotate("", xy=(xa, plate), xytext=(xa, ef_line),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(xa - L * 0.02, (plate + ef_line) / 2,
            f"$\\Phi$ = {e_vac - e_fermi:.3f} eV", ha="right", va="center", fontsize=10)
    ax.text(L * 0.55, plate + (plate - ef_line) * 0.10, "Vacuum",
            ha="center", va="bottom", fontsize=10, style="italic")
    ax.set_xlabel(f"{axis_name.upper()} (Å)", fontsize=11)
    ax.set_ylabel("Planar averaged potential (eV)", fontsize=11)
    ax.set_xlim(0, L)
    ax.tick_params(direction="in", top=True, right=True)
    ax.legend(loc="lower right", frameon=False, fontsize=9)
    fig.tight_layout()
    png = tdir / f"{out_name}.png"
    fig.savefig(png, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    made.append(png)

    log(f"      {tdir}  功函数 = {e_vac - e_fermi:.4f} eV")
    return "ok", made




SIDE = {"value": "near"}     # near=近表平台 / far=对侧平台，由 _ask_side 设定


def _ask_side(wf_dirs) -> str:
    """若有构型在真空里出现多个平台，问一次取哪一侧；否则用近表。"""
    from .wf_report import detect_vacuum_axis  # noqa: F401  (保持依赖显式)

    for tdir in wf_dirs:
        cfg = tdir.parent
        poscar = (tdir / "POSCAR") if (tdir / "POSCAR").exists() else (cfg / "CONTCAR")
        cell, _el, _ct, cart = read_poscar_geometry(poscar)
        axis_idx = 2
        if cell is not None and cart is not None:
            axis_idx, _n, _g = detect_vacuum_axis(cell, cart)
        levels, _note = vacuum_levels(tdir, axis_idx)
        if not levels or len(levels) < 2:
            continue
        print("\n[*] 检测到真空里有 %d 个平台（非对称 slab 的偶极阶跃）：" % len(levels))
        for index, (zc, value) in enumerate(levels, start=1):
            if index == 1:
                tag = "近表（吸附物这一侧）"
            elif index == len(levels):
                tag = "对侧（远离吸附物的那一面）"
            else:
                tag = "中间平台"
            print(f"      [{index}] {tag}：z ≈ {zc:5.1f} Å，V = {value:.3f} eV")
        _dv = levels[-1][1] - levels[0][1]
        print(f"      两侧差 ΔΦ = {_dv:+.3f} eV（= 两侧功函数之差，也就是极板矩）")
        raw = input("  [?] 功函数取哪一侧 (1=近表 / 2=对侧, 回车默认 1): ").strip() or "1"
        side = "far" if raw in ("2", "far", "对侧") else "near"
        print(f"  [√] 取{'对侧' if side == 'far' else '近表'}平台")
        return side
    return "near"


def _find_wf_dirs(root: Path, max_depth=6):
    """在 root 下找所有含 LOCPOT 的 wf/ 目录（限制深度，避免扫全盘）。"""
    out = []
    base = len(root.parts)
    for pth in list(root.rglob("wf")) + list(root.rglob("wf_*")):
        if not pth.is_dir():
            continue
        if len(pth.parts) - base > max_depth:
            continue
        if (pth / "LOCPOT").exists():
            out.append(pth)
    return sorted(out)


def run_wf_plot_workflow(args=None):
    """wf plot [目录] [--out=名字] [--shift=fermi|none] [--dpi=300]

    - 目录里有 LOCPOT/OUTCAR/POSCAR -> 直接画这一份
    - 目录下有一系列 */wf（或 */*/wf） -> 逐个画，然后把生成的结果打包到当前目录
    """
    args = list(args or [])
    root = Path(".")
    out_name = "wf_potential"
    shift = "fermi"
    dpi = 300
    both = False
    dir_sel = None
    for a in args:
        if a.startswith("--out="):
            out_name = a.split("=", 1)[1]
        elif a.startswith("--dpi="):
            dpi = int(a.split("=", 1)[1])
        elif a.startswith("--shift="):
            shift = a.split("=", 1)[1].lower()
        elif a in ("--both", "--two"):
            both = True
        elif a.startswith("--dir="):
            dir_sel = a.split("=", 1)[1].strip().rstrip("/")
        elif a == "--all":
            dir_sel = "all"
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 📈 VASPFLOW WF PLOT: 平面平均静电势  ➡️  {root.resolve()}")
    print("=" * 92)

    # ---- 单目录模式 ----
    if (root / "LOCPOT").exists():
        status, made = plot_one(root, out_name, shift, dpi, both)
        if status != "ok" and not status.startswith("ok"):
            print(f"[-] {status}")
            return 1
        for m in made:
            print(f"[√] {m}")
        if not any(m.suffix == ".png" for m in made):
            print("[i] 只生成了 csv（缺 matplotlib）")
        print("=" * 92)
        return 0

    # ---- 批量模式 ----
    wf_dirs = _find_wf_dirs(root)
    if not wf_dirs:
        print("[-] 当前目录既没有 LOCPOT，也没找到任何含 LOCPOT 的 wf/ 子目录")
        print("    单目录模式需要: LOCPOT + OUTCAR + POSCAR")
        return 1

    # 按目录名分组（wf / wf_sol / wf_xxx …）
    by_kind = {}
    for d in wf_dirs:
        by_kind.setdefault(d.name, []).append(d)

    if len(by_kind) > 1:
        print(f"[*] 找到 {len(wf_dirs)} 个功函数目录，分 {len(by_kind)} 类：")
        kinds = sorted(by_kind, key=lambda k: (-len(by_kind[k]), k))
        for i, k in enumerate(kinds, 1):
            members = by_kind[k]
            sample = ", ".join(str(x.parent.relative_to(root)) for x in members[:2])
            if len(members) > 2:
                sample += f", … 共 {len(members)} 个"
            print(f"      [{i}] {k:<10s} {len(members):>3d} 个   {sample}")
        if dir_sel is None:
            raw = input(f"  [?] 画哪一类（序号或目录名，回车默认 {kinds[0]}，输入 all 绘制全部）: ").strip() or kinds[0]
            if raw.lower() == "all":
                dir_sel = "all"
            elif raw.isdigit() and 1 <= int(raw) <= len(kinds):
                dir_sel = kinds[int(raw) - 1]
            else:
                dir_sel = raw
        if dir_sel != "all" and dir_sel not in by_kind:
            print(f"[-] 没有名为 {dir_sel} 的功函数目录。可选: {kinds} 或 all")
            return 1
        wf_dirs = wf_dirs if dir_sel == "all" else by_kind[dir_sel]
        print(f"  [√] 绘制: {dir_sel}"
              f"（{'全部 ' + str(len(wf_dirs)) + ' 个' if dir_sel == 'all' else str(len(wf_dirs)) + ' 个' }）")
        # 输出名带类别后缀，避免和另一类的结果混淆
        if dir_sel != "wf":
            if out_name == "wf_potential":
                out_name = f"wf_potential_{dir_sel}"
    print(f"\n[*] 共 {len(wf_dirs)} 个目录，逐个绘图：")
    # 非对称 slab 可能有两个真空平台，问一次（与 wf report 保持一致）
    SIDE["value"] = _ask_side(wf_dirs)

    labels = unique_labels(root, [d.parent for d in wf_dirs]) if wf_dirs else []

    done, skipped, all_made = [], [], []
    for d, lab in zip(wf_dirs, labels):
        overwrite = (d / f"{out_name}.png").exists() or (d / f"{out_name}.csv").exists()
        status, made = plot_one(d, out_name, shift, dpi, both)
        tag = "（覆盖已有）" if overwrite else ""
        if made:
            print(f"  [√] {lab}{tag}")
            done.append((lab, d))
            all_made.extend((lab, m) for m in made)
        else:
            print(f"  [!] {lab}: {status}")
            skipped.append((lab, status))

    print(f"\n  成功 {len(done)} / {len(wf_dirs)}")
    if skipped:
        for lab, why in skipped[:10]:
            print(f"      ✗ {lab}: {why}")
    if not all_made:
        print("[-] 没有任何结果可打包")
        return 1

    # ---- 叠加数据与叠加图 ----
    merged_files = []
    series = []
    for lab, d in done:
        csv_path = d / f"{out_name}.csv"
        if not csv_path.exists():
            continue
        try:
            arr = np.loadtxt(csv_path, delimiter=",", skiprows=1)
        except Exception:
            continue
        if arr.ndim == 1:
            arr = arr[None, :]
        if arr.shape[1] < 3:
            continue
        series.append((lab, arr[:, 0], arr[:, 1], arr[:, 2]))

    if series:
        # 以最长的 z 网格为基准（各 d* 的晶胞通常相同，此时就是原生网格）
        ref = max(series, key=lambda s: len(s[1]))
        z_ref = ref[1]
        raw_mat = np.column_stack([np.interp(z_ref, s[1], s[2]) for s in series])
        shifted_mat = np.column_stack([np.interp(z_ref, s[1], s[3]) for s in series])
        labels = [s[0] for s in series]

        raw_csv = root / f"{out_name}_merged_raw.csv"
        shf_csv = root / f"{out_name}_merged_shifted.csv"
        with open(raw_csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["z_Angstrom"] + labels)
            for i in range(len(z_ref)):
                w.writerow([f"{z_ref[i]:.6f}"] + [f"{raw_mat[i, j]:.6f}" for j in range(len(labels))])
        with open(shf_csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["z_Angstrom"] + labels)
            for i in range(len(z_ref)):
                w.writerow([f"{z_ref[i]:.6f}"] + [f"{shifted_mat[i, j]:.6f}" for j in range(len(labels))])
        merged_files.extend([raw_csv, shf_csv])
        print(f"\n[√] 叠加数据: {raw_csv.name}（未扣费米能级）")
        print(f"[√] 叠加数据: {shf_csv.name}（已扣费米能级）")
        print(f"      {len(z_ref)} 个 z 点 × {len(labels)} 条曲线")

        # 叠加图
        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            cmap = plt.get_cmap("viridis")
            fig, ax = plt.subplots(figsize=(7.2, 5.0), dpi=dpi)
            for j, lab in enumerate(labels):
                ax.plot(z_ref, shifted_mat[:, j], lw=1.0,
                        color=cmap(j / max(len(labels) - 1, 1)), label=lab)
            ax.axhline(0.0, color="red", ls="--", lw=1.0)
            ax.set_xlabel("Z (Å)", fontsize=11)
            ax.set_ylabel(r"$V_{avg} - E_f$ (eV)", fontsize=11)
            ax.tick_params(direction="in", top=True, right=True)
            if len(labels) <= 20:
                ax.legend(fontsize=6, ncol=2, frameon=False, loc="lower right")
            fig.tight_layout()
            png = root / f"{out_name}_merged.png"
            fig.savefig(png, dpi=dpi, bbox_inches="tight")
            plt.close(fig)
            merged_files.append(png)
            print(f"[√] 叠加图: {png.name}")
        except Exception:
            pass

    # ---- 打包到执行目录 ----
    arc = root / f"{out_name}_all.tar.gz"
    with tarfile.open(arc, "w:gz") as tf:
        for lab, m in all_made:
            tf.add(m, arcname=f"{lab}/{m.name}")
        for m in merged_files:
            if m.exists():
                tf.add(m, arcname=m.name)          # 叠加数据/图放在包内根目录
    print(f"\n[√] 已打包: {arc}")
    print(f"      {len(all_made)} 个文件（每个 wf 的 {out_name}.csv/.png），"
          f"压缩后 {arc.stat().st_size / 1024 ** 2:.1f} MB")
    print("      各 wf 内的结果文件保留未删除。")
    print("=" * 92)
    return 0 if not skipped else 0
