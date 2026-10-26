# -*- coding: utf-8 -*-
"""CONV: sym/ 下掺杂·缺陷结构的相对能量对比（寻找能量最低构型）

用途
----
在 `sym/` 这类"一个子目录 = 一种掺杂/缺陷构型"的母容器里执行，逐个读取子目录
`OUTCAR` **最后一段** `FREE ENERGIE OF THE ION-ELECTRON SYSTEM (eV)` 的自由能，
汇总成**一张总表**（与子目录名一一对应，不分组），并指出能量最低的构型：

    ===================================================
     free  energy   TOTEN  =      -694.14926544 eV
     energy  without entropy=  ...  energy(sigma->0) =  -694.14926544
    ===================================================

同时把各子目录的 `CONTCAR` 收集到 `<目录>/CONTCARs/<子目录名>_CONTCAR`（与子目录同级，
供 VESTA 直接逐个打开对比；**复制**，不动原始文件）。

判定口径（写进报告，避免误读）
------------------------------
* 只有正常收尾（OUTCAR 含 `General timing and accounting`）的结果参与排名；被杀的作业
  最后一次 SCF 能量是半成品，会被单独列出，**不会被当成"能量很低"而当选**。
* 状态列区分 `完成` / `未正常收尾` / `达步数上限未收敛`（离子步数由 `free energy TOTEN`
  出现次数统计，静态单点计算本来就没有 `reached required accuracy`）。
* 报告里保留"组分"列并抽查 `ENCUT` 一致性，仅作提示：总能量不含化学势基准，
  不同组分 / 不同截断能的能量严格来说不可直接相减。
"""

import contextlib
import io
import re
import shutil
import subprocess
from pathlib import Path

from core import parse_poscar

TOTEN_RE = re.compile(
    r'free\s+energy\s+TOTEN\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
SIGMA0_RE = re.compile(
    r'energy\s*\(\s*sigma\s*->\s*0\s*\)\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
ENTROPY_RE = re.compile(
    r'energy\s+without\s+entropy\s*=\s*([-+]?\d+(?:\.\d*)?(?:[eE][-+]?\d+)?)')
ENCUT_RE = re.compile(r'ENCUT\s*=\s*([-+]?\d+(?:\.\d*)?)')

REPORT_TXT = "SYM_ENERGY_REPORT.txt"
REPORT_DAT = "SYM_ENERGY_REPORT.dat"
CONTCAR_DIR = "CONTCARs"


def _has_content(p: Path) -> bool:
    return p.is_file() and p.stat().st_size > 0


def parse_energy_file(path: Path):
    """流式读取一个 VASP 输出文件，取**最后一次** FREE ENERGIE 块的三个能量值。

    OUTCAR 可能几十上百 MB，所以边读边覆盖，只保留最后一份匹配；
    每出现一次 `free energy TOTEN` 记一个离子步。
    """
    info = {
        'toten': None, 'sigma0': None, 'entropy': None, 'encut': None,
        'n_steps': 0, 'finished': False, 'ionic_ok': False,
    }
    try:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                m = TOTEN_RE.search(line)
                if m:
                    try:
                        info['toten'] = float(m.group(1))
                        info['n_steps'] += 1
                    except ValueError:
                        pass
                    continue
                m = SIGMA0_RE.search(line)
                if m:
                    try:
                        info['sigma0'] = float(m.group(1))
                    except ValueError:
                        pass
                # 同一行还带着 `energy without entropy= X`，所以这里不能 continue
                m = ENTROPY_RE.search(line)
                if m:
                    try:
                        info['entropy'] = float(m.group(1))
                    except ValueError:
                        pass
                if "General timing and accounting" in line:
                    info['finished'] = True
                elif "reached required accuracy" in line:
                    info['ionic_ok'] = True
                elif info['encut'] is None:
                    m = ENCUT_RE.search(line)
                    if m:
                        try:
                            info['encut'] = float(m.group(1))
                        except ValueError:
                            pass
    except Exception:
        pass
    return info


def find_energy_source(d: Path):
    """优先 OUTCAR；没有则回退 vasp.log / vasp_*.out / *.log（都是 VASP 标准输出）"""
    cands = [d / "OUTCAR"]
    if not _has_content(d / "OUTCAR"):
        cands = [d / "OUTCAR", d / "vasp.log"]
        cands.extend(sorted(d.glob("vasp_*.out")))
        cands.extend(sorted(d.glob("*.log")))
    for p in cands:
        if not _has_content(p):
            continue
        info = parse_energy_file(p)
        if info['toten'] is not None:
            return p, info
    return None, None


def read_composition(d: Path):
    """从 CONTCAR（优先）或 POSCAR 读组分，形如 Na16V8P8O48；读不到返回空串

    `core.parse_poscar` 在文件异常时会打印错误并 `sys.exit(1)`，这里既兜异常也静音，
    避免一个坏文件污染整张表。
    """
    for name in ("CONTCAR", "POSCAR"):
        p = d / name
        if not _has_content(p):
            continue
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                elements, counts, *_ = parse_poscar(p)
        except (Exception, SystemExit):
            continue
        if elements and counts:
            return "".join(f"{el}{int(c)}" for el, c in zip(elements, counts))
    return ""


def _status_text(r):
    if r['toten'] is None:
        return "无能量输出"
    if not r['finished']:
        return "未正常收尾"
    if r['n_steps'] > 1 and not r['ionic_ok']:
        return "达步数上限未收敛"
    return "完成"


def scan_subdirs(base: Path):
    """一级子目录（跳过隐藏目录与 CONTCARs 收集目录本身）"""
    return [d for d in sorted(base.iterdir(), key=lambda p: p.name.lower())
            if d.is_dir() and not d.name.startswith('.') and d.name != CONTCAR_DIR]


def collect_structures(subdirs):
    """扫描每个子目录的能量，返回 (rows, skipped)"""
    rows, skipped = [], []
    for d in subdirs:
        src, info = find_energy_source(d)
        if src is None:
            skipped.append({'name': d.name, 'dir': d, 'comp': read_composition(d),
                            'reason': "未找到含 FREE ENERGIE 的输出文件"})
            continue
        rows.append({
            'name': d.name,
            'dir': d,
            'comp': read_composition(d),
            'toten': info['toten'],
            'sigma0': info['sigma0'],
            'encut': info['encut'],
            'n_steps': info['n_steps'],
            'finished': info['finished'],
            'ionic_ok': info['ionic_ok'],
            'source': src.name,
        })
    for r in rows:
        r['status'] = _status_text(r)
    return rows, skipped


def rank_structures(rows):
    """只保留正常收尾的结果，按 TOTEN 升序排成一张总表（不分组）"""
    ranked = [r for r in rows if r['toten'] is not None and r['finished']]
    ranked.sort(key=lambda x: x['toten'])
    for i, r in enumerate(ranked, 1):
        r['rank'] = i
    return ranked


def collect_contcars(subdirs, dest: Path):
    """把各子目录的 CONTCAR **复制**到 dest/<子目录名>_CONTCAR（原始文件不动）。

    内容完全相同时不重写（保持幂等，重复执行也不会改动文件时间戳）。
    返回 (新增, 更新, 未变, 缺失) 四个名字列表。
    """
    copied, updated, unchanged, missing = [], [], [], []
    for d in subdirs:
        src = d / "CONTCAR"
        if not _has_content(src):
            missing.append(d.name)
            continue
        dest.mkdir(parents=True, exist_ok=True)
        dst = dest / f"{d.name}_CONTCAR"
        try:
            if dst.exists() and dst.stat().st_size == src.stat().st_size \
                    and dst.read_bytes() == src.read_bytes():
                unchanged.append(d.name)
                continue
            new = not dst.exists()
            shutil.copy2(src, dst)
            (copied if new else updated).append(d.name)
        except Exception:
            missing.append(d.name)
    return copied, updated, unchanged, missing


def _tb_header(widths, names):
    return " | ".join(f"{n:^{w}}" for n, w in zip(names, widths))


def _tb_rule(widths):
    return "-+-".join("-" * w for w in widths)


def archive_and_cleanup(base: Path, dest: Path):
    """把收集目录打成 `<base>/<目录名>_results.tar.gz`，成功后删除该目录。

    与 `esc/batch.py` 的归档语义保持一致：
    * 有 `pigz` 就用并行压缩；
    * **tar 失败/异常则保留目录**并如实说明，绝不谎报"已删除"；
    * rmtree 后若目录仍在（只读文件等），也如实提示。
    返回 (tar_path, 是否删除成功, 说明文字)。
    """
    tar_name = f"{dest.name}_results.tar.gz"
    tar_path = base / tar_name
    has_pigz = shutil.which("pigz") is not None
    cmd = (["tar", "-I", "pigz", "-cf", tar_name, dest.name] if has_pigz
           else ["tar", "-czf", tar_name, dest.name])
    try:
        res = subprocess.run(cmd, cwd=base, capture_output=True, text=True)
    except Exception as e:                                   # noqa: BLE001
        return tar_path, False, f"归档异常 ({e!r})，保留 {dest.name}/"
    if res.returncode != 0:
        err = (res.stderr or '').strip().splitlines()
        return tar_path, False, (f"打包失败: {err[-1] if err else '未知错误'}，保留 {dest.name}/")
    shutil.rmtree(dest, ignore_errors=True)
    if dest.exists():
        return tar_path, True, f"打包成功，但 {dest.name}/ 未能完全删除（可能含只读文件），请手动清理"
    return tar_path, True, f"打包成功，已删除临时目录 {dest.name}/"


def write_reports(scan_dir: Path, out_dir: Path, ranked, skipped, contcar_info):
    """把报告写进 out_dir（收集目录，随后与 CONTCAR 副本一起打包）

    写人类可读的 .txt 与机器可读的 .dat；返回 (txt, dat)。
    """
    txt = out_dir / REPORT_TXT
    dat = out_dir / REPORT_DAT
    widths = [6, 28, 26, 18, 8, 16]
    header = _tb_header(widths, ["Rank", "子目录", "组分", "TOTEN (eV)", "离子步", "状态"])
    rule = _tb_rule(widths)

    lines = []
    lines.append("=" * 118)
    lines.append("        sym/ 掺杂·缺陷构型相对能量对比报告（FREE ENERGIE / TOTEN）")
    lines.append("=" * 118)
    lines.append(f" 扫描目录     : {scan_dir.resolve()}")
    lines.append(f" 参与排名结构 : {len(ranked)} 个    未参与 : {len(skipped)} 个")
    contcar_out, contcar_n = contcar_info
    lines.append(f" CONTCAR 收集 : {contcar_out.name}/  （{contcar_n} 个）")
    lines.append(f" 打包归档     : 本报告与 CONTCAR 副本一起收进 "
                 f"{contcar_out.name}_results.tar.gz（{contcar_out.name}/ 打包后即删除）")
    lines.append("-" * 118)
    lines.append(" ⚠ 比较口径: 总能量不含化学势基准；不同组分 / 不同 ENCUT 的能量严格来说不可直接相减，")
    lines.append("    组分与 ENCUT 仅作提示列。只有正常收尾的结果才参与排名。")
    encuts = sorted({r['encut'] for r in ranked if r['encut'] is not None})
    comps = sorted({r['comp'] for r in ranked if r['comp']})
    if len(encuts) > 1:
        lines.append(f" ⚠ 检出不同 ENCUT: {encuts} —— 这些结构的能量差不可直接比较！")
    if len(comps) > 1:
        lines.append(f" ⚠ 检出 {len(comps)} 种组分: {'；'.join(comps)}")
    lines.append("=" * 118)
    lines.append("")
    lines.append(header)
    lines.append(rule)
    for r in ranked:
        mark = "  ← 能量最低" if r['rank'] == 1 else ""
        lines.append(
            f"{r['rank']:^{widths[0]}} | {r['name']:^{widths[1]}} | {r['comp']:^{widths[2]}} | "
            f"{r['toten']:^{widths[3]}.6f} | {r['n_steps']:^{widths[4]}} | "
            f"{r['status']:^{widths[5]}}{mark}")
    lines.append(rule)

    if ranked:
        best = ranked[0]
        lines.append("")
        lines.append(f" 🏆 能量最低构型: {best['name']}")
        lines.append(f"    TOTEN        = {best['toten']:.6f} eV")
        if best['sigma0'] is not None:
            lines.append(f"    E(sigma->0)  = {best['sigma0']:.6f} eV")
        lines.append(f"    组分         = {best['comp'] or '--'}")
        lines.append(f"    来源         = {best['dir'] / best['source']}")

    if skipped:
        lines.append("")
        lines.append("### 未能读取能量 / 不参与排名的目录")
        lines.append(f"{'子目录':^28} | {'组分':^26} | 原因")
        lines.append("-" * 118)
        for s in skipped:
            lines.append(f"{s['name']:^28} | {(s['comp'] or '--'):^26} | {s['reason']}")
    lines.append("=" * 118)
    txt.write_text("\n".join(lines) + "\n", encoding="utf-8")

    # 机器可读：空格分隔（列名见首行注释）
    dat_lines = ["# name composition toten_eV esigma0_eV n_ionic_steps status"]
    for r in ranked:
        sig = 'nan' if r['sigma0'] is None else f"{r['sigma0']:.6f}"
        dat_lines.append(f"{r['name']}  {r['comp'] or '--'}  {r['toten']:.6f}  {sig}  "
                         f"{r['n_steps']}  {r['status']}")
    for s in skipped:
        dat_lines.append(f"{s['name']}  {s['comp'] or '--'}  nan  nan  0  {s['reason']}")
    dat.write_text("\n".join(dat_lines) + "\n", encoding="utf-8")
    return txt, dat


def run_sym_energy_workflow(args=None):
    """🚀 汇总 sym/ 下各掺杂·缺陷构型的自由能，指出能量最低的构型"""
    args = list(args or [])
    pos = [a for a in args if not str(a).startswith('-')]
    base = Path(pos[0]) if pos else Path('.')

    print("\n" + "=" * 96)
    print(" 🧭 VASPFLOW CONV: 构型相对能量对比（FREE ENERGIE → 能量最低结构）")
    print("=" * 96)
    if not base.is_dir():
        print(f"[-] 错误: 目录不存在 -> {base}")
        return
    print(f" 扫描目录: {base.resolve()}")

    subdirs = scan_subdirs(base)
    if not subdirs:
        print(f"[-] 提示: {base} 下没有子目录。请在 sym/ 这类母容器目录执行，或给出目录名。")
        return

    rows, skipped = collect_structures(subdirs)

    # 未正常收尾的作业：最后一次 SCF 能量是半成品，移出排名并单独列出
    for r in rows:
        if r['toten'] is not None and not r['finished']:
            skipped.append({'name': r['name'], 'dir': r['dir'], 'comp': r['comp'],
                            'reason': f"未正常收尾（无 General timing，{r['n_steps']} 个离子步）"})
    skipped.sort(key=lambda s: s['name'].lower())

    ranked = rank_structures(rows)

    # ---------- 总表（不分组）----------
    widths = [6, 28, 26, 18, 8, 16]
    w = len(_tb_rule(widths))
    print("\n" + "-" * w)
    print(_tb_header(widths, ["Rank", "子目录", "组分", "TOTEN (eV)", "离子步", "状态"]))
    print(_tb_rule(widths))
    for r in ranked:
        print(f"{r['rank']:^{widths[0]}} | {r['name']:^{widths[1]}} | {r['comp']:^{widths[2]}} | "
              f"{r['toten']:^{widths[3]}.6f} | {r['n_steps']:^{widths[4]}} | {r['status']:^{widths[5]}}"
              + ("  ← 能量最低" if r['rank'] == 1 else ""))
    print(_tb_rule(widths))

    if ranked:
        best = ranked[0]
        print(f"\n 🏆 能量最低: {best['name']}   TOTEN = {best['toten']:.6f} eV")
        if best['sigma0'] is not None:
            print(f"    E(sigma->0) = {best['sigma0']:.6f} eV")
        if len(ranked) > 1:
            nxt = ranked[1]['toten'] - best['toten']
            print(f"    次低 {ranked[1]['name']}: 高出 {nxt * 1000:.2f} meV")
        print(f"    来源: {best['dir'] / best['source']}")
        encuts = sorted({r['encut'] for r in ranked if r['encut'] is not None})
        comps = sorted({r['comp'] for r in ranked if r['comp']})
        if len(encuts) > 1:
            print(f" ⚠ 检出不同 ENCUT {encuts} —— 这些结构的能量差不可直接比较！")
        if len(comps) > 1:
            print(f" ⚠ 检出 {len(comps)} 种组分，总能量不含化学势基准，跨组分比较仅作参考。")
    else:
        print("\n [-] 提示: 没有正常收尾且可读的结构，无法排名。")

    if skipped:
        print("\n [-] 未能读取能量 / 不参与排名的目录:")
        for s in skipped:
            print(f"     • {s['name']}: {s['reason']}")

    # ---------- CONTCAR 收集 ----------
    dest = base / CONTCAR_DIR
    copied, updated, unchanged, missing = collect_contcars(subdirs, dest)
    total = len(copied) + len(updated) + len(unchanged)
    print("\n" + "=" * 96)
    print(f" [*] CONTCAR 收集 -> {dest.name}/")
    print(f"     新增 {len(copied)} / 更新 {len(updated)} / 未变 {len(unchanged)}"
          f" / 缺 {len(missing)}    共 {total} 个")
    if missing:
        print(f"     • 缺 CONTCAR: {', '.join(missing[:8])}"
              + (" 等" if len(missing) > 8 else "") + "（未算完或尚未写出）")

    # 报告也写进收集目录：打包后与 CONTCAR 副本放在一起，目录本身随即删除
    dest.mkdir(parents=True, exist_ok=True)
    txt, dat = write_reports(base, dest, ranked, skipped, (dest, total))

    tar_path, removed, note = archive_and_cleanup(base, dest)
    size_mb = tar_path.stat().st_size / 1024 / 1024 if tar_path.exists() else 0.0
    print(f" [√] 归档: {tar_path.name}  ({size_mb:.2f} MB)")
    print(f"     {note}")
    if removed:
        print(f"     包内含: {dest.name}/{'<子目录名>_CONTCAR'} ×{total}"
              f" + {REPORT_TXT} + {REPORT_DAT}")
        print(f"     查看报告: tar -xzOf {tar_path.name} {dest.name}/{REPORT_TXT} | less")
    else:
        print(f"     报告仍在: {base.name}/{dest.name}/{REPORT_TXT}")
    print("=" * 96 + "\n")
