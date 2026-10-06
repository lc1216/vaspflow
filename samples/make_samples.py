# -*- coding: utf-8 -*-
"""生成 vaspflow 分析命令（pbc / dbc / bca / cfs / rsh）的最小可复现样例数据。

设计原则
--------
1. **零外部依赖**
   pbc / dbc / bca 只在"目标 PDOS 文件不存在"时才调用 vaspkit 115；这里把 vaspkit
   的输出按调用方约定的命名预先放好（`<元素>_pdos/<标签>_pdos.dat`），于是整条工作流
   不需要 vaspkit。cfs / rsh 读的是 LOBSTER 已产出的实空间哈密顿矩阵文本，直接合成。

2. **期望值解析可算**
   每条 PDOS 曲线都是"对称截断高斯"：

       f(E) = A · max(0, exp(-(E-μ)²/2σ²) - exp(-W²/2))          W = 3

   它在 ±Wσ 之外**严格为 0**、关于 μ **严格对称**，因此只要能量窗覆盖整条曲线，
   它的一阶矩（能带中心）就**恰好等于 μ**。报告中给出的能带中心 = μ + shift，
   shift 由能量轴参考系判定给出且可从 fixture 直接算出，所以期望值可以按位断言，
   而不是只能"看着像对"。

3. **同时覆盖两条参考系判定路线**
   case A 是半导体：内部带隙 → 走"内部带隙"路线（判为绝对能量轴 → 自动平移）。
   case B 是金属：没有内部带隙 → 只能走"DOSCAR 总量块 + NELECT"路线。

用法
----
    python samples/make_samples.py            # 生成到 samples/cases/
    python samples/make_samples.py --list     # 只打印各 case 的期望值
"""

import argparse
import shutil
import sys
from pathlib import Path

import numpy as np

# ---------------------------------------------------------------------------
# 试样常量
# ---------------------------------------------------------------------------
W_TAPER = 3.0                                   # 截断半宽（单位 σ），外部严格为 0
# 步长 0.02 eV（1001 点）：与真实 NEDOS 量级一致，且梯形积分的矩误差 ~1e-6 eV，
# 远小于断言精度。PDOS 与 DOSCAR 必须共用同一网格 —— 否则 DOSCAR 路线无法把
# "两个网格是否同一框架"的结论搬到 PDOS 上。
E_GRID = np.round(np.arange(-12.0, 8.0 + 1e-9, 0.02), 6)
CELL = np.array([[10.0, 0.0, 0.0], [0.0, 10.0, 0.0], [0.0, 0.0, 12.0]])

# 结构：V 1 / P 1 / O 6 / Na 1。全局序号即下表顺序（V1=1, P1=2, O1=3 … O6=8, Na1=9）。
# 几何刻意做成：P1 带一个 P–O = 1.55 Å 的 PO4 四面体（供 pbc 基团识别），
# V1 有两个 1.95 Å 的 V–O 接触（供 bca 近邻配对 / rsh 跳跃积分）。
ATOMS = [
    ('V1',  'V',  (2.00, 2.00, 2.00)),
    ('P1',  'P',  (6.00, 6.00, 6.00)),
    ('O1',  'O',  (7.55, 6.00, 6.00)),
    ('O2',  'O',  (4.45, 6.00, 6.00)),
    ('O3',  'O',  (6.00, 7.55, 6.00)),
    ('O4',  'O',  (6.00, 4.45, 6.00)),
    ('O5',  'O',  (3.95, 2.00, 2.00)),
    ('O6',  'O',  (2.00, 3.95, 2.00)),
    ('Na1', 'Na', (8.00, 2.00, 2.00)),
]
ELEMENTS = ['V', 'P', 'O', 'Na']
COUNTS = [1, 1, 6, 1]


def taper_peak(x, mu, sigma, amp):
    """对称截断高斯：±3σ 外严格为 0，关于 μ 对称（故一阶矩恰为 μ）"""
    raw = np.exp(-((x - mu) ** 2) / (2.0 * sigma ** 2))
    return amp * np.maximum(0.0, raw - np.exp(-(W_TAPER ** 2) / 2.0))


def curve(x, peaks):
    """若干截断高斯之和"""
    out = np.zeros_like(x)
    for mu, sigma, amp in peaks:
        out += taper_peak(x, mu, sigma, amp)
    return out


# ---------------------------------------------------------------------------
# 两个试样的 PDOS 定义（绝对能量轴；括号内为 (μ, σ, 振幅)）
# ---------------------------------------------------------------------------
CASE_A = {
    'name': 'semiconductor_phosphate',
    'title': '半导体磷酸盐（V 位点 + PO4 聚阴离子）',
    'efermi_abs': 1.75,          # 绝对能量轴上的费米能；位于内部带隙内
    'ispin': 1,
    'components': {
        # V 的 d 价带顶（在检测容差下）落在 +0.78 eV：这样 0 eV 不在带隙内、而
        # E_F = 1.75 在带隙内，参考系判定才会给出"绝对能量轴 -> 自动平移"。
        'V1': [(-1.1, 0.7, 3.0), (-6.5, 0.7, 2.0), (4.0, 0.7, 1.0)],
        'P1': [(-0.5, 0.7, 1.0)],
        'O1': [(-1.5, 0.7, 1.0)],
        'O2': [(-2.3, 0.7, 1.0)],
        'O3': [(-3.5, 0.7, 1.0)],
        'O4': [(-4.5, 0.7, 1.0)],
        'O5': [(-6.0, 0.7, 1.0)],
        'O6': [(-7.0, 0.7, 1.0)],
        'Na1': [(-3.0, 1.2, 2.0)],
    },
    # 预期：V 的 d 带两峰 (3.0@-2.0, 2.0@-6.5) -> 振幅加权中心 -3.8
    'expect': {
        'ref_mode': 'absolute',
        'ref_route': 'gap',
        'd_center_abs': -3.26,                # V1 d 带中心（绝对轴，(3.0×-1.1 + 2.0×-6.5)/5）
        'cond_center_abs': 4.0,               # 导带中心（绝对轴；窗口关于 4.0 对称）
        'group_p_center_abs': (-0.5 - 1.5 - 2.3 - 3.5 - 4.5) / 5.0,   # PO4 组（P1+O1..O4）
        'singles_abs': {'O1': -1.5, 'O2': -2.3, 'O3': -3.5,
                        'O4': -4.5, 'O5': -6.0, 'O6': -7.0},
        # bca：配体侧 = 该 TM 近邻（O5/O6，V–O = 1.95 Å ≤ 3.0 Å）的平均
        'bca_lig_center_abs': (-6.0 - 7.0) / 2.0,
    },
}

CASE_B = {
    'name': 'metal_oxide',
    'title': '金属性钒氧化物（无内部带隙 -> 只能靠 DOSCAR + NELECT 定费米边）',
    'efermi_abs': -1.00,
    'ispin': 2,                  # 顺带覆盖 DOSCAR 的 up/dn 五列布局
    'components': {
        'V1': [(-2.5, 0.9, 3.0), (0.5, 0.9, 2.0)],
        'P1': [(-5.5, 0.9, 0.5), (-2.0, 0.9, 0.5)],
        'O1': [(-6.0, 0.9, 1.0), (-0.5, 0.9, 1.0)],
        'O2': [(-5.7, 0.9, 1.0), (-0.2, 0.9, 1.0)],
        'O3': [(-6.3, 0.9, 1.0), (-0.8, 0.9, 1.0)],
        'O4': [(-5.9, 0.9, 1.0), (-0.3, 0.9, 1.0)],
        'O5': [(-6.1, 0.9, 1.0), (-0.6, 0.9, 1.0)],
        'O6': [(-5.8, 0.9, 1.0), (-0.1, 0.9, 1.0)],
        'Na1': [(-4.0, 1.2, 2.0)],
    },
    'expect': {
        'ref_mode': 'absolute',
        'ref_route': 'doscar',                # 关键：金属只能靠这条路线
        'no_internal_gap': True,
        # 金属的价带不是单个对称峰，能带中心是**截断矩**，由运行器按报告里的
        # 实际窗口独立积分比对（见 run_samples.py），这里不给闭式值。
    },
}

# ---------------------------------------------------------------------------
# 各类文件写出
# ---------------------------------------------------------------------------


def write_poscar(path):
    lines = ["vaspflow sample: V1 P1 O6 Na1 (Cartesian, Angstrom)", "1.0"]
    for row in CELL:
        lines.append(f"  {row[0]:>12.8f} {row[1]:>12.8f} {row[2]:>12.8f}")
    lines.append("   " + "   ".join(f"{e:>4s}" for e in ELEMENTS))
    lines.append("   " + "   ".join(f"{c:>4d}" for c in COUNTS))
    lines.append("Cartesian")
    for _tag, _el, xyz in ATOMS:
        lines.append(f"  {xyz[0]:>12.8f} {xyz[1]:>12.8f} {xyz[2]:>12.8f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_incar(path, case):
    # LDAUL/LDAUU/LDAUJ 的长度必须等于元素种类数（V, P, O, Na），否则解析器视为未启用
    path.write_text(
        "SYSTEM = vaspflow sample\n"
        "ISPIN  = %d\n"
        "ENCUT  = 520\n"
        "ISMEAR = 0\n"
        "SIGMA  = 0.05\n"
        "LDAU   = .TRUE.\n"
        "LDAUTYPE = 2\n"
        "LDAUL  = 2 -1 -1 -1\n"
        "LDAUU  = 4.0 0.0 0.0 0.0\n"
        "LDAUJ  = 1.0 0.0 0.0 0.0\n" % case['ispin'],
        encoding="utf-8")


MAGS = {'V1': 1.80, 'P1': 0.02, 'O1': 0.05, 'O2': -0.03, 'O3': 0.04,
        'O4': 0.06, 'O5': -0.02, 'O6': 0.03, 'Na1': 0.01}


def write_outcar(path, case):
    """真正被解析的只有最后一个 `magnetization (x)` 块、`E-fermi` 与 `NELECT`"""
    lines = [
        " vaspflow sample OUTCAR (仅保留被解析器读取的关键字段)",
        " ------------------------------",
        f"   ISPIN  = {case['ispin']}",
        "   NELM   = 100",
        "",
    ]
    for spin, tag in ((1, 'x'), (2, 'y')) if case['ispin'] == 2 else ((1, 'x'),):
        lines += [
            f" magnetization ({tag})",
            "",
            "  # of ion       s       p       d       tot",
            " ------------------------------------------",
        ]
        for i, (atom_tag, _el, _xyz) in enumerate(ATOMS, start=1):
            m = MAGS[atom_tag] * (1.0 if spin == 1 else 0.6)
            lines.append(f"   {i:>4d}     0.000   0.000   {m:>7.3f}   {m:>7.3f}")
        lines.append(" ------------------------------------------")
        lines.append("")
    lines += [
        f"   E-fermi :  {case['efermi_abs']:>8.4f}     XC(G=0)  PSCAN(G=0)",
        f"   NELECT = {case['nelect']:>12.4f}",
        " -----------------------------------------------------------------------------",
    ]
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


PDOS_HEADER = ("#Energy           s          py          pz          px         dxy"
               "         dyz         dz2         dxz      dx2-y2       tot")


def write_pdos_dat(path, energy, curve_p, curve_d):
    """写出 vaspkit 115 形态的逐原子 PDOS（真实列序：s py pz px | dxy dyz dz2 dxz dx2-y2 | tot）

    p / d 密度按轨道均分（各 1/3、1/5），因此各列之和仍等于原曲线，
    一阶矩不受拆分影响。
    """
    s_col = np.zeros_like(energy)
    p_each = curve_p / 3.0 if curve_p is not None else np.zeros_like(energy)
    d_each = curve_d / 5.0 if curve_d is not None else np.zeros_like(energy)
    tot = s_col + 3.0 * p_each + 5.0 * d_each
    data = np.column_stack([energy, s_col, p_each, p_each, p_each,
                            d_each, d_each, d_each, d_each, d_each, tot])
    body = "\n".join(" ".join(f"{v:.6f}" for v in row) for row in data)
    path.write_text(PDOS_HEADER + "\n" + body + "\n", encoding="utf-8")


def write_doscar(path, case, energy, total_up, total_dn):
    """写 DOSCAR：表头 `EMAX EMIN NEDOS EFERMI [weight]`，之后是总量块

    ISPIN=2 -> `E up dn int_up int_dn`（五列）；ISPIN=1 -> `E dos int_dos`（三列）。
    """
    lines = [" vaspflow sample DOSCAR", "   1.00000000000000"]
    for row in CELL:
        lines.append(f"  {row[0]:>14.9f} {row[1]:>14.9f} {row[2]:>14.9f}")
    lines.append("   " + "   ".join(f"{e:>4s}" for e in ELEMENTS))
    lines.append("   " + "   ".join(f"{c:>4d}" for c in COUNTS))
    lines.append(f"  {energy[-1]:.7f} {energy[0]:.7f} {len(energy):d}"
                 f" {case['efermi_abs']:.7f}   1.0000000")
    if case['ispin'] == 2:
        cum_up = np.concatenate([[0.0], np.cumsum((total_up[1:] + total_up[:-1]) / 2.0 * np.diff(energy))])
        cum_dn = np.concatenate([[0.0], np.cumsum((total_dn[1:] + total_dn[:-1]) / 2.0 * np.diff(energy))])
        for i, e in enumerate(energy):
            lines.append(f"  {e:.7f} {total_up[i]:.7f} {total_dn[i]:.7f}"
                         f" {cum_up[i]:.7f} {cum_dn[i]:.7f}")
    else:
        cum = np.concatenate([[0.0], np.cumsum((total_up[1:] + total_up[:-1]) / 2.0 * np.diff(energy))])
        for i, e in enumerate(energy):
            lines.append(f"  {e:.7f} {total_up[i]:.7f} {cum[i]:.7f}")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# LOBSTER 实空间哈密顿矩阵（供 cfs / rsh）
# ---------------------------------------------------------------------------
# 基组：V1 的 5 个 d + O5/O6 各 3 个 p = 11
LOBSTER_BASIS = [
    'V1_3d_z2', 'V1_3d_x2-y2', 'V1_3d_xy', 'V1_3d_xz', 'V1_3d_yz',
    'O5_2p_x', 'O5_2p_y', 'O5_2p_z',
    'O6_2p_x', 'O6_2p_y', 'O6_2p_z',
]
# V 在位 d 块：t2g（xy/xz/yz）在 -1.0，eg（z2/x2-y2）在 +1.5 -> 按轨道特征 10Dq = +2.5
V_D_ONSITE = {'V1_3d_z2': 1.5, 'V1_3d_x2-y2': 1.5,
              'V1_3d_xy': -1.0, 'V1_3d_xz': -1.0, 'V1_3d_yz': -1.0}
# V–O 跳跃积分（正值，标注 σ / π 通道），用于 rsh 提取 t_dp 与 σ/π 分裂
V_O_HOP = {
    ('V1_3d_z2', 'O5_2p_x'): 0.60, ('V1_3d_xy', 'O5_2p_x'): 0.20,
    ('V1_3d_xz', 'O5_2p_z'): 0.35, ('V1_3d_yz', 'O5_2p_y'): 0.35,
    ('V1_3d_z2', 'O6_2p_y'): 0.55, ('V1_3d_xy', 'O6_2p_y'): 0.18,
    ('V1_3d_xz', 'O6_2p_x'): 0.30, ('V1_3d_yz', 'O6_2p_z'): 0.30,
}
O_P_ONSITE = -4.0
O_P_SPLIT = 0.4          # O 2p 的晶体场分裂（px/py 与 pz 之差），让 σ/π 通道可分辨
SPIN2_SHIFT = 1.0        # 少数自旋通道整体上移 => cfs 的 Δexch 应判定为 1.0


def _block_matrix(spin):
    n = len(LOBSTER_BASIS)
    shift = 0.0 if spin == 1 else SPIN2_SHIFT
    m = np.zeros((n, n))
    idx = {lab: i for i, lab in enumerate(LOBSTER_BASIS)}
    for lab in LOBSTER_BASIS:
        i = idx[lab]
        if lab in V_D_ONSITE:
            m[i, i] = V_D_ONSITE[lab] + shift
        else:
            m[i, i] = O_P_ONSITE + (0.0 if lab.endswith('_pz') else O_P_SPLIT) + shift
    for (a, b), t in V_O_HOP.items():
        i, j = idx[a], idx[b]
        m[i, j] = m[j, i] = t
    return m


def write_lobster_hamiltonian(path):
    n = len(LOBSTER_BASIS)
    lines = [
        " vaspflow sample: RealSpaceHamiltonians.lobster (synthetic)",
        f" dimensions of   {n} x {n}",
        "",
    ]
    for spin in (1, 2):
        m = _block_matrix(spin)
        lines.append(f" Real-space Hamiltonian for spin   {spin}")
        lines.append(" Real parts")
        lines.append("basisfunction   " + "   ".join(LOBSTER_BASIS))
        for i in range(n):
            rows = "   ".join(f"{v:>12.6f}" for v in m[i])
            lines.append(f" {i + 1:>4d}   {rows}")
        # 虚部块（全零）：真实 LOBSTER 文件里存在，用来覆盖解析器"跳过非实部块"的行为
        lines.append(" Imaginary parts")
        lines.append("basisfunction   " + "   ".join(LOBSTER_BASIS))
        for i in range(n):
            rows = "   ".join(f"{0.0:>12.6f}" for _ in range(n))
            lines.append(f" {i + 1:>4d}   {rows}")
        lines.append("")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


# ---------------------------------------------------------------------------
# 组装
# ---------------------------------------------------------------------------


def build_dos_case(root, case):
    root.mkdir(parents=True, exist_ok=True)
    energy = E_GRID
    curves = {tag: curve(energy, case['components'][tag]) for tag in case['components']}

    write_poscar(root / "POSCAR")
    write_incar(root / "INCAR", case)

    # DOSCAR 总量 = 全胞所有态之和（这里等于各原子曲线之和）
    total = np.sum([c for c in curves.values()], axis=0)
    if case['ispin'] == 2:
        # ISPIN=2：把总量拆成 up/dn 两通道（比例 3:2，仅为了得到五列布局）
        total_up, total_dn = total * 0.6, total * 0.4
    else:
        total_up, total_dn = total, np.zeros_like(total)

    # NELECT = 总量块积分到 E_F（自洽：DOSCAR 路线据此还原出的费米边应≈ E_F）
    grid = total_up + total_dn
    cum = np.concatenate([[0.0], np.cumsum((grid[1:] + grid[:-1]) / 2.0 * np.diff(energy))])
    case['nelect'] = float(np.interp(case['efermi_abs'], energy, cum))
    write_doscar(root / "DOSCAR", case, energy, total_up, total_dn)
    write_outcar(root / "OUTCAR", case)

    # 逐原子 PDOS：文件名与调用方约定一致（<元素>_pdos/<标签>_pdos.dat）
    for tag, el, _xyz in ATOMS:
        if tag not in curves:
            continue
        folder = root / f"{el}_pdos"
        folder.mkdir(exist_ok=True)
        c = curves[tag]
        is_d = tag.startswith('V')
        write_pdos_dat(folder / f"{tag}_pdos.dat", energy,
                       None if is_d else c, c if is_d else None)
    return case


LOBSTER_CASE = {'name': 'lobster_v_oxide',
                'title': 'LOBSTER 在位哈密顿量（V 的 d 块 + V–O 跳跃）',
                'efermi_abs': 0.0, 'ispin': 2, 'nelect': 40.0}


def build_lobster_case(root):
    root.mkdir(parents=True, exist_ok=True)
    case = dict(LOBSTER_CASE)
    write_poscar(root / "POSCAR")
    write_incar(root / "INCAR", case)
    write_outcar(root / "OUTCAR", case)
    write_lobster_hamiltonian(root / "RealSpaceHamiltonians.lobster")
    return case


def make_all(dest_root):
    dest_root = Path(dest_root)
    built = []
    for sub, case in (('semiconductor_phosphate', CASE_A), ('metal_oxide', CASE_B)):
        c = dict(case)
        built.append(build_dos_case(dest_root / sub, c))
    built.append(build_lobster_case(dest_root / 'lobster_v_oxide'))
    return built


def describe():
    out = []
    for case in (CASE_A, CASE_B):
        exp = case['expect']
        shift = -case['efermi_abs'] if exp['ref_mode'] == 'absolute' else 0.0
        out.append(f"{case['name']}  ({case['title']})")
        out.append(f"   能量轴参考系: {exp['ref_mode']} / 路线 {exp['ref_route']}"
                   f"  -> 平移 {shift:+.4f} eV")
        if 'd_center_abs' in exp:
            out.append(f"   V1 d 带中心  = {exp['d_center_abs']:+.4f} + ({shift:+.4f})"
                       f" = {exp['d_center_abs'] + shift:+.4f} eV")
            out.append(f"   导带中心     = {exp['cond_center_abs']:+.4f} + ({shift:+.4f})"
                       f" = {exp['cond_center_abs'] + shift:+.4f} eV")
            out.append(f"   PO4 组 p 中心= {exp['group_p_center_abs']:+.4f} + ({shift:+.4f})"
                       f" = {exp['group_p_center_abs'] + shift:+.4f} eV")
            for tag, mu in exp['singles_abs'].items():
                out.append(f"   {tag} p 中心    = {mu:+.4f} + ({shift:+.4f}) = {mu + shift:+.4f} eV")
        else:
            out.append("   （金属：能带中心为截断矩，由运行器按报告窗口独立积分比对）")
        out.append("")
    out.append("lobster_v_oxide  (cfs / rsh)")
    out.append("   V 在位 d 块: t2g = -1.0 (×3), eg = +1.5 (×2) -> 按轨道特征 10Dq = +2.5 eV")
    out.append("   少数自旋整体上移 1.0 eV -> Δexch = 1.0 eV")
    out.append("   n_d=3 / HS 时 CFSE = 3×(-1.0 - 0.0) = -3.0 eV")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description="生成 vaspflow 分析命令的样例数据")
    ap.add_argument('--dest', default=str(Path(__file__).resolve().parent / 'cases'),
                    help="输出目录（默认 samples/cases）")
    ap.add_argument('--list', action='store_true', help="只打印期望值，不写文件")
    ap.add_argument('--clean', action='store_true', help="先清空输出目录")
    args = ap.parse_args(argv)

    if args.list:
        print(describe())
        return 0

    dest = Path(args.dest)
    if args.clean and dest.exists():
        shutil.rmtree(dest)
    built = make_all(dest)
    print(f"[√] 已生成 {len(built)} 个样例到 {dest.resolve()}")
    for c in built:
        print(f"    • {c['name']}")
    print()
    print(describe())
    return 0


if __name__ == '__main__':
    sys.exit(main())
