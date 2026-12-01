# -*- coding: utf-8 -*-
"""chg —— 从 CHGCAR 提取沿真空轴的平面平均电荷密度曲线。

    rho(z) = (1/NxNy) * sum_xy rho(x,y,z)

注意 CHGCAR 里存的是 **rho × V_cell**（VASP 的约定），所以要除以晶胞体积才是 e/Å³。
真空能级那套（LOCPOT）的数值是 eV，不需要除体积 —— 两者格式相同但物理量不同。

用法
    chg [目录]              目录里有 CHGCAR -> 画这一份
                            目录下有一系列 */CHGCAR -> 逐个画 + 叠加数据 + 打包
    --integrate             输出每个薄层的积分电荷（e/Å）而不是平均密度
"""
import csv
import re
import tarfile
from pathlib import Path

import numpy as np

from ..work_function.wf_report import read_locpot as read_grid   # 同一套网格文件格式
from ..work_function.wf_pack import unique_labels
from ..work_function.wf import detect_vacuum_axis, read_poscar_geometry


def read_chgcar(path: Path):
    """读 CHGCAR，返回 ((nx,ny,nz), data, cell, V)。data 里是 rho*V。"""
    parsed = read_grid(path)
    if parsed is None:
        return None
    (nx, ny, nz), data, cell = parsed
    vol = float(abs(np.linalg.det(cell)))
    if vol <= 1e-9:
        return None
    return (nx, ny, nz), data, cell, vol


def chg_profile(chgcar: Path, poscar: Path, axis_idx=None):
    """返回 (z Å, rho e/Å³, 原子最高点, 晶胞长度, 各原子坐标)。"""
    got = read_chgcar(chgcar)
    if got is None:
        return None
    (nx, ny, nz), data, cell_c, vol = got
    vol_grid = data.reshape(nz, ny, nx)          # x 最快，最后 z

    if axis_idx is None:
        cell_p, _el, _ct, cart = read_poscar_geometry(poscar)
        if cell_p is None or cart is None:
            return None
        axis_idx, _name, _gap = detect_vacuum_axis(cell_p, cart)
        cell_p = np.asarray(cell_p, dtype=float)
    else:
        cell_p, _el, _ct, cart = read_poscar_geometry(poscar)
        if cell_p is None or cart is None:
            return None
        cell_p = np.asarray(cell_p, dtype=float)

    if axis_idx == 2:
        prof = vol_grid.mean(axis=(1, 2)); length = nz
    elif axis_idx == 1:
        prof = vol_grid.mean(axis=(0, 2)); length = ny
    else:
        prof = vol_grid.mean(axis=(0, 1)); length = nx

    rho = prof / vol                              # e/Å³
    L = float(np.linalg.norm(cell_p[axis_idx]))
    zmax = float(np.asarray(cart)[:, axis_idx].max())
    z = np.linspace(0.0, L, length, endpoint=False)
    return z, rho, zmax, L, np.asarray(cart)[:, axis_idx]


AXIS_NAMES = ("a", "b", "c")
AXIS_LABEL = ("A", "B", "C")


def axis_lengths(cell):
    """三个晶轴的长度（Å）。"""
    cell = np.asarray(cell, dtype=float)
    return [float(np.linalg.norm(cell[i])) for i in range(3)]


def ask_axis(poscar: Path, default_idx=None, interactive=True, log=print):
    """问沿哪个晶轴做平面平均，并列出 a/b/c 各自的长度。

    返回 0/1/2（对应 a/b/c）；命令行已指定或非交互时返回 default_idx。
    """
    cell, _el, _ct, cart = read_poscar_geometry(poscar)
    if cell is None:
        return 2 if default_idx is None else default_idx
    lens = axis_lengths(cell)
    vac_idx = 2
    if cart is not None:
        try:
            vac_idx, _name, _gap = detect_vacuum_axis(cell, cart)
        except Exception:
            vac_idx = 2
    if default_idx is None:
        default_idx = vac_idx
    if not interactive:
        return default_idx

    log("\n[*] 沿哪个晶轴做平面平均？（长度取自 POSCAR 晶胞）")
    for i in range(3):
        tag = "   ← 真空轴（推荐）" if i == vac_idx else ""
        log(f"      [{i + 1}] {AXIS_NAMES[i]} 轴   长度 {lens[i]:>8.3f} Å{tag}")
    raw = input(f"  [?] 选择 (1/2/3 或 a/b/c，回车默认 "
                f"{AXIS_NAMES[default_idx]}={lens[default_idx]:.3f} Å): ").strip().lower()
    if not raw:
        return default_idx
    if raw in ("1", "a"):
        return 0
    if raw in ("2", "b"):
        return 1
    if raw in ("3", "c"):
        return 2
    log(f"  [!] 无法识别 {raw}，用 {AXIS_NAMES[default_idx]}")
    return default_idx


def plot_one(chgcar: Path, poscar: Path, out_name="chg_profile", integrate=False,
             dpi=300, log=print, axis_idx=None):
    """画一个 CHGCAR 的曲线，返回 (状态, 生成文件列表)。已有同名文件会被覆盖。"""
    if not chgcar.exists():
        return "缺少 CHGCAR", []
    if not poscar.exists():
        return "缺少 POSCAR", []
    got = chg_profile(chgcar, poscar, axis_idx=axis_idx)
    if got is None:
        return "CHGCAR/POSCAR 解析失败", []
    z, rho, zmax, L, zatom = got

    cell_p, _el, _ct, cart = read_poscar_geometry(poscar)
    if axis_idx is None:
        axis_idx = 2
        if cell_p is not None and cart is not None:
            axis_idx, _n, _gap = detect_vacuum_axis(cell_p, cart)
    axis_name = AXIS_LABEL[axis_idx]

    # 网格步长（用于把"平均密度"换成"每层积分电荷"）
    dz = L / len(z)
    area = abs(np.linalg.det(np.asarray(cell_p, dtype=float))) / L
    if integrate:
        y = rho * area * dz          # e/Å（每 Å 厚的电荷）
        ylabel = r"Charge per layer (e/Å)"
    else:
        y = rho
        ylabel = r"Density (e/Å$^3$)"

    made = []
    csv_path = chgcar.parent / f"{out_name}.csv"
    with open(csv_path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f)
        w.writerow(["z_Angstrom", "density_e_per_A3", "layer_charge_e_per_A"])
        for zi, ri in zip(z, rho):
            w.writerow([f"{zi:.6f}", f"{ri:.8f}", f"{ri * area * dz:.8f}"])
    made.append(csv_path)

    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
    except Exception:
        log(f"      {chgcar.parent}  峰值密度 {rho.max():.5f} e/Å³（无 matplotlib，只出 csv）")
        return "ok（仅 csv）", made

    fig, ax = plt.subplots(figsize=(4.8, 6.0), dpi=dpi)
    ax.plot(y, z, "k-", lw=1.4)                 # 与文献一致：横轴密度、纵轴 z
    ax.axhline(zmax, color="gray", ls=":", lw=0.8)
    groups = []
    for zz in np.sort(zatom):
        if groups and abs(zz - groups[-1][0]) < 0.6:
            groups[-1].append(zz)
        else:
            groups.append([zz])
    for g in groups:
        ax.axhline(float(np.mean(g)), color="k", ls="--", lw=0.5, alpha=0.30)
    ax.set_ylabel(f"{axis_name.upper()} coordinate (Å)", fontsize=11)
    ax.set_xlabel(ylabel, fontsize=11)
    ax.set_ylim(0, L)
    ax.tick_params(direction="in", top=True, right=True)
    fig.tight_layout()
    png = chgcar.parent / f"{out_name}.png"
    fig.savefig(png, dpi=dpi, bbox_inches="tight")
    plt.close(fig)
    made.append(png)
    log(f"      {chgcar.parent}  峰值密度 {rho.max():.5f} e/Å³")
    return "ok", made


def _find_chgcar(root: Path, max_depth=6):
    """找 root 下的 CHGCAR（不含 wf/ 之类子目录里的）。"""
    out = []
    base = len(root.parts)
    for pth in root.rglob("CHGCAR"):
        if not pth.is_file():
            continue
        if len(pth.parts) - base > max_depth:
            continue
        out.append(pth.parent)
    return sorted(out)


def scan_depth_levels(root: Path, max_depth=6):
    """把含 CHGCAR 的目录按相对深度分组，返回 [(depth, [dirs], [样例路径])]。"""
    levels = {}
    base = len(root.parts)
    for pth in root.rglob("CHGCAR"):
        if not pth.is_file():
            continue
        d = pth.parent
        depth = len(d.parts) - base
        if depth > max_depth:
            continue
        levels.setdefault(depth, set()).add(d)
    out = []
    for depth in sorted(levels):
        dirs = sorted(levels[depth])
        out.append((depth, dirs))
    return out


def run_chg_plot_workflow(args=None):
    """chg [目录] [--out=名字] [--integrate] [--dpi=300]"""
    args = list(args or [])
    root = Path(".")
    out_name = "chg_profile"
    integrate = False
    dpi = 300
    depth_sel = None
    axis_sel = None         # 0/1/2 = a/b/c；None 表示交互选择
    name_sel = None
    list_only = False
    for a in args:
        if a.startswith("--out="):
            out_name = a.split("=", 1)[1]
        elif a.startswith("--dpi="):
            dpi = int(a.split("=", 1)[1])
        elif a in ("--integrate", "--sum"):
            integrate = True
        elif a.startswith("--depth="):
            depth_sel = int(a.split("=", 1)[1])
        elif a in ("--list", "-l"):
            list_only = True
        elif a.startswith("--axis="):
            _raw = a.split("=", 1)[1].strip().lower()
            _map = {"a": 0, "b": 1, "c": 2, "1": 0, "2": 1, "3": 2,
                    "x": 0, "y": 1, "z": 2}
            if _raw in _map:
                axis_sel = _map[_raw]
            else:
                print(f"  [!] --axis 只支持 a/b/c（或 1/2/3），收到 {_raw}，将改为交互选择")
        elif a.startswith("--name="):
            name_sel = a.split("=", 1)[1]
        elif not a.startswith("-"):
            root = Path(a)

    print("\n" + "=" * 92)
    print(f" 🧪 VASPFLOW CHG: 平面平均电荷密度剖面  ➡️  {root.resolve()}")
    print("=" * 92)

    # ---- 单目录 ----
    if (root / "CHGCAR").exists():
        _ax = axis_sel if axis_sel is not None else ask_axis(root / "POSCAR")
        status, made = plot_one(root / "CHGCAR", root / "POSCAR", out_name, integrate,
                                dpi, axis_idx=_ax)
        if status not in ("ok", "ok（仅 csv）"):
            print(f"[-] {status}")
            return 1
        for m in made:
            print(f"[√] {m}")
        print("=" * 92)
        return 0

    # ---- 批量：先看层级，再选 ----
    levels = scan_depth_levels(root)
    if not levels:
        print("[-] 当前目录没有 CHGCAR，也没找到含 CHGCAR 的子目录")
        return 1

    print(f"[*] 发现 {len(levels)} 个含 CHGCAR 的层级：")
    for depth, ds in levels:
        sample = ", ".join(str(x.relative_to(root)) for x in ds[:2])
        if len(ds) > 2:
            sample += f", … 共 {len(ds)} 个"
        print(f"      depth {depth:<2d}  {len(ds):>3d} 个目录   {sample}")

    if list_only:
        print("\n[i] --list 只列出层级，未处理。指定 --depth=N 即可跳过选择。")
        print("=" * 92)
        return 0

    if depth_sel is None:
        raw = input(f"\n  [?] 处理哪一层（输入 depth 值，回车默认最浅层 {levels[0][0]}）: ").strip() or str(levels[0][0])
        if not raw.isdigit():
            print("    需要输入数字")
            return 1
        depth_sel = int(raw)
    chosen = next((l for l in levels if l[0] == depth_sel), None)
    if chosen is None:
        print(f"[-] depth {depth_sel} 没有 CHGCAR。可选的: {[l[0] for l in levels]}")
        return 1
    dirs_all = chosen[1]

    # 同一层里可能有多种"文件夹类型"（d*/wf 与 d*/cdd 之类），再让你选一次。
    # 注意 d2.00 / d2.10 只是数字不同，属于同一类 —— 把数字归一化成 # 再分组。
    def _kind(name: str) -> str:
        return re.sub(r"\d+", "#", name)

    by_kind = {}
    for d in dirs_all:
        by_kind.setdefault(_kind(d.name), []).append(d)
    kinds = sorted(by_kind, key=lambda k: (-len(by_kind[k]), k))

    if len(kinds) > 1:
        print(f"\n[*] depth {depth_sel} 里有 {len(kinds)} 类文件夹：")
        for i, k in enumerate(kinds, 1):
            members = by_kind[k]
            sample = ", ".join(str(x.relative_to(root)) for x in members[:2])
            if len(members) > 2:
                sample += f", … 共 {len(members)} 个"
            print(f"      [{i}] {k:<14s} {len(members):>3d} 个   {sample}")
        if name_sel is None:
            raw = input(f"  [?] 处理哪一类（序号或类型名，回车默认 {kinds[0]}，输入 all 处理全部）: ").strip() or kinds[0]
            if raw.lower() == "all":
                name_sel = "all"
            elif raw.isdigit() and 1 <= int(raw) <= len(kinds):
                name_sel = kinds[int(raw) - 1]
            else:
                name_sel = _kind(raw)
        else:
            name_sel = _kind(name_sel)
        if name_sel != "all" and name_sel not in by_kind:
            print(f"[-] depth {depth_sel} 下没有这类文件夹。可选: {kinds} 或 all")
            return 1
        dirs = dirs_all if name_sel == "all" else by_kind[name_sel]
        print(f"  [√] 处理: {name_sel}"
              f"（{'全部 ' + str(len(dirs)) + ' 个' if name_sel == 'all' else str(len(dirs)) + ' 个目录'}）")
    else:
        dirs = dirs_all
        if name_sel not in (None, "all") and _kind(name_sel) != kinds[0]:
            print(f"[-] depth {depth_sel} 下只有 {kinds[0]} 这一类，没有 {name_sel}")
            return 1

    labels = unique_labels(root, dirs)
    if axis_sel is None:
        _first_poscar = next((d / "POSCAR" for d in dirs if (d / "POSCAR").exists()), None)
        axis_sel = ask_axis(_first_poscar) if _first_poscar is not None else 2
        print(f"  [√] 全部目录统一沿 {AXIS_NAMES[axis_sel]} 轴（长度以各自晶胞为准）")
    print(f"[*] 找到 {len(dirs)} 个 CHGCAR，逐个处理：")
    done, skipped, all_made = [], [], []
    for d, lab in zip(dirs, labels):
        overwrite = (d / f"{out_name}.csv").exists() or (d / f"{out_name}.png").exists()
        status, made = plot_one(d / "CHGCAR", d / "POSCAR", out_name, integrate, dpi,
                                axis_idx=axis_sel)
        tag = "（覆盖已有）" if overwrite else ""
        if made:
            print(f"  [√] {lab}{tag}")
            done.append((lab, d))
            all_made.extend((lab, m) for m in made)
        else:
            print(f"  [!] {lab}: {status}")
            skipped.append((lab, status))

    print(f"\n  成功 {len(done)} / {len(dirs)}")
    for lab, why in skipped[:10]:
        print(f"      ✗ {lab}: {why}")

    # ---- 叠加数据 ----
    merged = []
    series = []
    for lab, d in done:
        p = d / f"{out_name}.csv"
        if not p.exists():
            continue
        try:
            arr = np.loadtxt(p, delimiter=",", skiprows=1)
        except Exception:
            continue
        if arr.ndim == 1:
            arr = arr[None, :]
        if arr.shape[1] < 2:
            continue
        series.append((lab, arr[:, 0], arr[:, 1]))
    if series:
        ref = max(series, key=lambda s: len(s[1]))
        z_ref = ref[1]
        mat = np.column_stack([np.interp(z_ref, s[1], s[2]) for s in series])
        labels2 = [s[0] for s in series]
        out_csv = root / f"{out_name}_merged.csv"
        with open(out_csv, "w", encoding="utf-8", newline="") as f:
            w = csv.writer(f)
            w.writerow(["z_Angstrom"] + labels2)
            for i in range(len(z_ref)):
                w.writerow([f"{z_ref[i]:.6f}"] + [f"{mat[i, j]:.8f}" for j in range(len(labels2))])
        merged.append(out_csv)
        print(f"\n[√] 叠加数据: {out_csv.name}（{len(z_ref)} 个 z 点 × {len(labels2)} 条曲线）")

        try:
            import matplotlib
            matplotlib.use("Agg")
            import matplotlib.pyplot as plt
            cmap = plt.get_cmap("viridis")
            fig, ax = plt.subplots(figsize=(5.2, 6.4), dpi=dpi)
            for j, lab in enumerate(labels2):
                ax.plot(mat[:, j], z_ref, lw=0.9,
                        color=cmap(j / max(len(labels2) - 1, 1)), label=lab)
            ax.set_xlabel("Density (e/Å$^3$)", fontsize=11)
            ax.set_ylabel("Z coordinate (Å)", fontsize=11)
            ax.tick_params(direction="in", top=True, right=True)
            if len(labels2) <= 20:
                ax.legend(fontsize=6, ncol=2, frameon=False, loc="lower right")
            fig.tight_layout()
            png = root / f"{out_name}_merged.png"
            fig.savefig(png, dpi=dpi, bbox_inches="tight")
            plt.close(fig)
            merged.append(png)
            print(f"[√] 叠加图: {png.name}")
        except Exception:
            pass

    if not all_made:
        print("[-] 没有任何结果可打包")
        return 1

    # ---- 打包 ----
    arc = root / f"{out_name}_all.tar.gz"
    with tarfile.open(arc, "w:gz") as tf:
        for lab, m in all_made:
            # 用文件所在的相对路径作前缀：d2.00/ 与 d2.00/wf/ 不会撞名
            try:
                rel_dir = m.parent.relative_to(root)
            except ValueError:
                rel_dir = Path(m.parent.name)
            tf.add(m, arcname=str(rel_dir / m.name))
        for m in merged:
            if m.exists():
                tf.add(m, arcname=m.name)
    print(f"\n[√] 已打包: {arc}")
    print(f"      {len(all_made)} 个文件（每份的 csv/png）+ {len(merged)} 个叠加文件")
    print("      各目录内的结果保留未删除。")
    print("=" * 92)
    return 0
