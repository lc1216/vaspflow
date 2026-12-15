# -*- coding: utf-8 -*-
"""在样例数据上跑 vaspflow 的分析命令，并逐项比对期望值。

检什么
------
1. **工作流能跑通**：非交互喂入 stdin，不抛异常、产出报告文件。
2. **能量轴参考系判定正确**：半导体走"内部带隙"路线、金属只能走"DOSCAR+NELECT"
   路线；判定结论与自动平移量都打印在控制台。
3. **数值正确**：能带中心 / 10Dq / CFSE 等与"截断高斯 -> 一阶矩恰为 μ"的解析期望值
   逐项比对（容差 2e-3 eV；报告印到小数点后 3~4 位）。
4. **自洽性**：rsh 报告里的 α 必须满足 α = t/√(t²+(Δ/2)²)，且 Regime 分档必须与
   rsh 模块里那套统一阈值一致。

用法
----
    python samples/make_samples.py          # 先生成样例
    python samples/run_samples.py           # 全部
    python samples/run_samples.py dbc pbc   # 只跑指定命令
"""

import contextlib
import importlib.util
import io
import os
import re
import sys
import builtins
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent      # 仓库根
SAMPLES = pathlib.Path(__file__).resolve().parent
CASES = SAMPLES / "cases"
sys.path.insert(0, str(ROOT))

import numpy as np                                          # noqa: E402
import esc.pbc as pbc                                       # noqa: E402
import esc.dbc as dbc                                       # noqa: E402
import esc.bca as bca                                       # noqa: E402
import esc.cfs as cfs                                       # noqa: E402
import esc.rsh as rsh                                       # noqa: E402

TOL = 2e-3
PASS, FAIL = [], []


def trapz(y, x):
    fn = getattr(np, 'trapezoid', None) or getattr(np, 'trapz')
    return fn(y, x)


def check(cond, msg):
    (PASS if cond else FAIL).append(msg)
    print(f"  [{'OK  ' if cond else 'FAIL'}] {msg}")


def row_floats(text, token, extra=None):
    """所有"含 token（整词）"的行上的浮点数；extra 给出行内附加约束"""
    out = []
    for line in text.splitlines():
        if not re.search(r'(?<![A-Za-z0-9_])' + re.escape(token) + r'(?![A-Za-z0-9_])', line):
            continue
        if extra and extra not in line:
            continue
        out += [float(x) for x in re.findall(r'[-+]?\d+\.\d+', line)]
    return out


def has_value(text, token, expected, extra=None, label=None):
    vals = row_floats(text, token, extra)
    hit = any(abs(v - expected) <= TOL for v in vals)
    shown = [f"{v:+.4f}" for v in vals[:6]]
    check(hit, f"{label or token}{'/' + extra if extra else ''} = {expected:+.4f}"
               f"（该行数值 {shown}）")
    return hit


def region_sections(text):
    """把报告按 `[REGION]: <label>` 切成 {label: 该段正文}。

    报告里"窗口标题行"与"原子数据行"是两行，所以按行同时匹配 tag 与 region 关键字
    永远匹配不到 —— 必须按段切分后再在段内找原子行。
    """
    out, cur, buf = {}, None, []
    for line in text.splitlines():
        m = re.search(r'\[REGION\]:\s*(.*)$', line)
        if m:
            if cur is not None:
                out[cur] = "\n".join(buf)
            cur, buf = m.group(1).strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out[cur] = "\n".join(buf)
    return out


def section_with(sections, keyword):
    for label, body in sections.items():
        if keyword.lower() in label.lower():
            return label, body
    return None, ""


def run_workflow(case_dir, fn, inputs):
    """在样例目录里以给定 stdin 跑一个工作流，返回 (异常描述或 None, 控制台输出)"""
    origin, real_input = os.getcwd(), builtins.input
    feed, buf, err = list(inputs), io.StringIO(), None
    os.chdir(case_dir)
    try:
        def fake_input(prompt=""):
            return feed.pop(0) if feed else ""
        builtins.input = fake_input
        with contextlib.redirect_stdout(buf):
            fn()
    except SystemExit as e:
        err = f"SystemExit({e.code})"
    except Exception as e:                                   # noqa: BLE001
        err = f"{type(e).__name__}: {e}"
    finally:
        builtins.input = real_input
        os.chdir(origin)
    return err, buf.getvalue()


def read(case_dir, name):
    p = pathlib.Path(case_dir) / name
    return p.read_text(encoding="utf-8") if p.exists() else ""


# ===========================================================================
def suite_semiconductor(case, wants):
    d, exp, ef = CASES / case['name'], case['expect'], case['efermi_abs']
    sh = -ef                                     # 判定为绝对能量轴 -> 整体平移 -E_F
    print(f"\n### {case['name']} — {case['title']}")

    if 'dbc' in wants:
        print(" [dbc] 过渡金属 d 带中心")
        err, out = run_workflow(d, lambda: dbc.run_dbc_workflow([]), ["V", "", "", "", ""])
        check(err is None, f"dbc 工作流无异常 -> {err or 'OK'}")
        check("绝对能量" in out and "内部带隙" in out, "dbc 判定为绝对能量轴（依据: 内部带隙）")
        check(f"{sh:+.4f}" in out, f"dbc 打印平移量 {sh:+.4f} eV")
        rpt = read(d, "DBC_REPORT_TOTAL.txt")
        check(bool(rpt), "dbc 报告已生成")
        has_value(rpt, "V1", exp['d_center_abs'] + sh, label="V1 d 带中心")
        seg_label, seg = section_with(region_sections(rpt), "Conduction")
        check(bool(seg), f"dbc 报告含前线导带窗口段 -> {seg_label}")
        if seg:
            has_value(seg, "V1", exp['cond_center_abs'] + sh, label="V1 前线导带中心")

    if 'bca' in wants:
        print(" [bca] d–p 带中心差（粒度一致的近邻配对）")
        err, out = run_workflow(d, lambda: bca.run_bca_workflow([]),
                               ["V", "O", "", "", "", "", ""])
        check(err is None, f"bca 工作流无异常 -> {err or 'OK'}")
        rpt = read(d, "BCA_REPORT_TOTAL.txt")
        check(bool(rpt), "bca 报告已生成")
        check("_x2" in rpt, "bca 配体侧标注为近邻平均 _x2（O5/O6 落在 R_cut 内）")
        d_ct = exp['d_center_abs'] - exp['bca_lig_center_abs']
        has_value(rpt, "V1", d_ct, label="Δ_CT(d−p)")

    if 'pbc' in wants:
        print(" [pbc] 聚阴离子 p 带中心")
        err, out = run_workflow(d, lambda: pbc.run_pbc_workflow([]), ["", "", "", "", ""])
        check(err is None, f"pbc 工作流无异常 -> {err or 'OK'}")
        check("PO" in out, "pbc 识别到 PO4 聚阴离子基团")
        rpt = read(d, "PBC_REPORT_TOTAL.txt")
        check(bool(rpt), "pbc 报告已生成")
        has_value(rpt, "PO_4", exp['group_p_center_abs'] + sh, label="PO4 组 p 带中心")
        for tag in ("O1", "O3", "O5", "O6"):
            has_value(rpt, tag, exp['singles_abs'][tag] + sh, label=f"{tag} p 带中心")


def suite_metal(case, wants):
    d, exp, ef = CASES / case['name'], case['expect'], case['efermi_abs']
    print(f"\n### {case['name']} — {case['title']}")

    if 'dbc' in wants:
        err, out = run_workflow(d, lambda: dbc.run_dbc_workflow([]), ["V", "", "", "", ""])
        check(err is None, f"dbc 工作流无异常 -> {err or 'OK'}")
        check("未探测到内部带隙" in out, "dbc 确认没有内部带隙（金属）")
        check("DOSCAR+NELECT" in out and "绝对能量" in out,
              "dbc 改走 DOSCAR+NELECT 路线，并判为绝对能量轴")
        check(f"{-ef:+.4f}" in out, f"dbc 打印平移量 {-ef:+.4f} eV")
        rpt = read(d, "DBC_REPORT_TOTAL.txt")
        check(bool(rpt), "dbc 报告已生成")

        # 金属的能带中心是**截断矩**：按报告里给出的实际窗口独立积分比对
        bounds = re.findall(r'E_min\s*=\s*([-+]?\d+\.\d+)\s*eV\s*-+>\s*E_max\s*=\s*([-+]?\d+\.\d+)', rpt)
        check(bool(bounds), f"从报告解析到积分窗口 -> {bounds[:2]}")
        if bounds:
            import esc.pdos_common as pc
            e, cols, data = pc.parse_pdos_file(d / "V_pdos" / "V1_pdos.dat")
            dcols = [pc.find_orbital_cols(cols, 1, o)[0] for o in
                     ('dz2', 'dx2-y2', 'dxy', 'dxz', 'dyz')]
            dos = sum(np.abs(data[:, c]) for c in dcols if c is not None)
            e_sh = e - ef                               # 绝对轴 -> 平移 -E_F
            lo, hi = (float(bounds[0][0]), float(bounds[0][1]))
            m = (e_sh >= lo) & (e_sh <= hi)
            if m.sum() < 3 or dos[m].sum() <= 0:
                check(False, f"窗口 [{lo}, {hi}] 内没有足够态，无法比对")
            else:
                indep = float(trapz(dos[m] * e_sh[m], e_sh[m]) / trapz(dos[m], e_sh[m]))
                got = row_floats(rpt, "V1")
                check(any(abs(v - indep) <= TOL for v in got),
                      f"V1 d 带中心 = 独立积分 {indep:+.4f}"
                      f"（报告行数值 {[f'{v:+.4f}' for v in got[:6]]}）")


def suite_lobster(case, wants):
    d = CASES / case['name']
    print(f"\n### {case['name']} — {case['title']}")

    if 'cfs' in wants:
        print(" [cfs] 局域 d 流形分裂与一电子 CFSE")
        err, out = run_workflow(d, lambda: cfs.run_cfs_workflow([]), ["V", "3,HS"])
        check(err is None, f"cfs 工作流无异常 -> {err or 'OK'}")
        rpt = read(d, "CFS_LOBSTER_REPORT_TOTAL.txt")
        check(bool(rpt), "cfs 报告已生成")
        check("投影特征" in rpt, "cfs 报告写明流形按轨道特征归属")
        has_value(rpt, "V1", 2.5, label="10Dq")
        has_value(rpt, "V1", 1.0, label="Δexch")
        has_value(rpt, "V1", -3.0, label="CFSE (n_d=3, HS)")
        check("normal(Oh-like)" in rpt, "cfs 判为正常场（eg 高于 t2g）")
        check("1.000" in rpt, "cfs 归属纯度 = 1.000（对角块 -> 纯轨道特征）")

    if 'rsh' in wants:
        print(" [rsh] 跳跃积分、杂化混合系数与统一阈值分档")
        err, out = run_workflow(d, lambda: rsh.run_rsh_workflow([]), ["V-O", "", ""])
        check(err is None, f"rsh 工作流无异常 -> {err or 'OK'}")
        rpt = read(d, "RSH_COMPREHENSIVE_REPORT.txt")
        check(bool(rpt), "rsh 综合报告已生成")
        rows = []
        for line in rpt.splitlines():
            parts = [p.strip() for p in line.split('|')]
            if len(parts) == 13:
                try:
                    rows.append((parts[0], float(parts[2]), float(parts[3]),
                                 float(parts[4]), parts[12]))
                except ValueError:
                    pass
        check(len(rows) >= 2, f"rsh 报告解析出 {len(rows)} 条 V–O 配对行")
        bad_a, bad_r = [], []
        for pair, t, dd, a, regime in rows:
            exp_a = t / np.sqrt(t * t + (dd / 2.0) ** 2) if (t or dd) else 0.0
            if abs(exp_a - a) > 2e-3:
                bad_a.append((pair, t, dd, a, exp_a))
            exp_r = ("Strong Covalent" if exp_a >= rsh.ALPHA_STRONG
                     else ("Intermediate" if exp_a >= rsh.ALPHA_INTERMEDIATE else "Localized"))
            if regime != exp_r:
                bad_r.append((pair, a, regime, exp_r))
        check(not bad_a, f"α 全部满足 α = t/√(t²+(Δ/2)²)（不符 {len(bad_a)} 条）")
        check(not bad_r, f"Regime 分档全部符合统一阈值（不符 {len(bad_r)} 条）")


def suite_routes():
    """路由表 ↔ docs/help.md ↔ `help` 输出的一致性检查。"""
    print(" [routes] 路由表 ↔ 帮助文档一致性")
    vf = (ROOT / "vaspflow.py").read_text(encoding="utf-8")
    cmds = set()
    for m in re.finditer(r"cmd\s+in\s*\[([^\]]+)\]", vf):
        cmds |= set(re.findall(r"'([^']+)'", m.group(1)))
    for m in re.finditer(r"cmd\s*==\s*'([^']+)'", vf):
        cmds.add(m.group(1))
    # 纯别名：主命令已在文档中；这里只允许这些不在 help.md 里
    aliases = {"check_cpu", "check_gpu", "check_slurm", "checkinp", "cpucheck",
               "gpucheck", "slurmcheck", "util", "-h", "--help", "help"}
    help_md = (ROOT / "docs" / "help.md").read_text(encoding="utf-8")
    missing = sorted(c for c in cmds if c not in help_md and c not in aliases)
    check(not missing, f"路由命令都在 docs/help.md 里（缺 {missing}）")
    check("defect_energy" in help_md, "docs/help.md 记录 defect_energy（sym_energy 的别名）")

    import help as help_mod
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        help_mod.show_help()
    out = buf.getvalue()
    primary = ["cpu", "gpu", "opt", "esc", "neb", "cohp", "cdd", "pack",
               "check", "status", "defect", "sym"]
    miss = [c for c in primary if c not in out]
    check(not miss, f"`help` 输出包含一级命令（缺 {miss}）")


# ===========================================================================
def main(argv):
    spec = importlib.util.spec_from_file_location("_ms", SAMPLES / "make_samples.py")
    ms = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(ms)

    if not CASES.exists():
        print(f"[-] 未找到样例目录 {CASES}\n    请先运行: python samples/make_samples.py")
        return 1

    wants = set(argv) if argv else {'pbc', 'dbc', 'bca', 'cfs', 'rsh', 'routes'}
    if 'routes' in wants:
        suite_routes()
    if wants & {'pbc', 'dbc', 'bca'}:
        suite_semiconductor(ms.CASE_A, wants)
    if wants & {'dbc', 'bca'}:
        suite_metal(ms.CASE_B, wants)
    if wants & {'cfs', 'rsh'}:
        suite_lobster(ms.LOBSTER_CASE, wants)

    print("\n" + "=" * 78)
    print(f"通过 {len(PASS)} 项，失败 {len(FAIL)} 项")
    for f in FAIL:
        print(f"  ✗ {f}")
    print("=" * 78)
    return 1 if FAIL else 0


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
