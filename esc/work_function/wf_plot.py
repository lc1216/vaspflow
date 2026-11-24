# -*- coding: utf-8 -*-
"""wf plot —— 画平面平均静电势曲线（功函数图）。

    V_avg(z) − E_Fermi  versus  z

数据来自 wf/LOCPOT（需要 LVHAR=.TRUE.）与 wf/OUTCAR 的 E-fermi。
产物：
  - wf_potential.csv   z(Å), V(eV), V_minus_Ef(eV)   —— 可拿去自己画
  - wf_potential.png   功函数示意图（需要 matplotlib；没有则只出 csv 并给提示）
"""
import csv
from pathlib import Path

import numpy as np

from .wf_report import _read_fermi, planar_profile, vacuum_level
from .wf import detect_vacuum_axis, read_poscar_geometry


def run_wf_plot_workflow(args=None):
    """wf plot [目录] [--out=名字] [--shift=fermi|none] [--dpi=300]"""
    args = list(args or [])
    tdir = Path(".")
    out_name = "wf_potential"
    shift = "fermi"
    dpi = 300
    for a in args:
        if a.startswith("--out="):
            out_name = a.split("=", 1)[1]
        elif a.startswith("--dpi="):
            dpi = int(a.split("=", 1)[1])
        elif a.startswith("--shift="):
            shift = a.split("=", 1)[1].lower()
        elif not a.startswith("-"):
            tdir = Path(a)

    print("\n" + "=" * 92)
    print(f" 📈 VASPFLOW WF PLOT: 平面平均静电势  ➡️  {tdir.resolve()}")
    print("=" * 92)

    # 允许传上层目录（自动进 wf/）
    if not (tdir / "LOCPOT").exists() and (tdir / "wf" / "LOCPOT").exists():
        tdir = tdir / "wf"
        print(f"[*] 自动进入 {tdir.name}/")

    if not (tdir / "LOCPOT").exists():
        print("[-] 找不到 LOCPOT（需要 LVHAR=.TRUE. 且作业已算完）")
        return 1

    cell, _el, _ct, cart = read_poscar_geometry(tdir / "POSCAR")
    axis_idx = 2
    if cell is not None and cart is not None:
        axis_idx, axis_name, _gap = detect_vacuum_axis(cell, cart)
    else:
        axis_name = "Z"

    got = planar_profile(tdir, axis_idx)
    if got is None:
        print("[-] LOCPOT / POSCAR 解析失败")
        return 1
    z, prof, zmax, L, zatom = got

    e_fermi = _read_fermi(tdir / "OUTCAR")
    if e_fermi is None:
        print("[-] OUTCAR 里没有 E-fermi，作业可能没算完")
        return 1

    e_vac, note = vacuum_level(tdir, axis_idx)
    if e_vac is None:
        print(f"[-] 真空能级提取失败: {note}")
        return 1

    print(f"[*] 真空轴 {axis_name.upper()}   晶胞 {L:.3f} Å   原子 z 上限 {zmax:.3f} Å")
    print(f"[*] E_Fermi = {e_fermi:.4f} eV")
    print(f"[*] E_vac   = {e_vac:.4f} eV   （{note}）")
    print(f"[*] 功函数  = {e_vac - e_fermi:.4f} eV")

    # 输出曲线数据
    v = prof - e_fermi if shift == "fermi" else prof.copy()
    csv_path = tdir / f"{out_name}.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["z_Angstrom", "V_avg_eV", "V_minus_Ef_eV"])
        for zi, vi, si in zip(z, prof, v):
            w.writerow([f"{zi:.6f}", f"{vi:.6f}", f"{si:.6f}"])
    print(f"\n[√] 曲线数据: {csv_path}")

    # 画图
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception as exc:
        print(f"[!] 没有 matplotlib（{exc.__class__.__name__}），跳过出图。")
        print("    可以直接用 csv 画：x=z_Angstrom, y=V_minus_Ef_eV")
        print("=" * 92)
        return 0

    fig, ax = plt.subplots(figsize=(6.4, 4.8), dpi=dpi)
    ax.plot(z, v, "k-", lw=1.6)

    # 费米能级参考线（shift=fermi 时就是 y=0）
    ef_line = 0.0 if shift == "fermi" else e_fermi
    ax.axhline(ef_line, color="red", ls="--", lw=1.2, label=r"$E_f$")

    # 真空能级平台
    ax.axhline(e_vac - (e_fermi if shift == "fermi" else 0.0),
               color="gray", ls=":", lw=1.0)

    # 原子层位置（竖直虚线）
    zs = np.sort(zatom)
    groups = []
    for zz in zs:
        if groups and abs(zz - groups[-1][0]) < 0.6:
            groups[-1].append(zz)
        else:
            groups.append([zz])
    for g in groups:
        ax.axvline(float(np.mean(g)), color="k", ls="--", lw=0.6, alpha=0.35)

    # 功函数箭头 + 标注
    plate = e_vac - (e_fermi if shift == "fermi" else 0.0)
    xa = L * 0.82
    ax.annotate("", xy=(xa, plate), xytext=(xa, ef_line),
                arrowprops=dict(arrowstyle="<->", color="k", lw=1.2))
    ax.text(xa - L * 0.02, (plate + ef_line) / 2,
            f"$\\Phi$ = {e_vac - e_fermi:.3f} eV",
            ha="right", va="center", fontsize=10)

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
    print(f"[√] 图像: {png}")
    print("=" * 92)
    return 0
