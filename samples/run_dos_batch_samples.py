# -*- coding: utf-8 -*-
"""`dos batch` 的离线回归：不连集群、不需要 vaspkit、不提交任何作业。

覆盖三件事（都是 `esc/dos.py` 的行为契约）：
  1. UP / DW 两个自旋通道融合成**一个** `PDOS_TOTAL_MERGED.dat`；
  2. `dos batch` 幂等：已算完且 vaspkit 已出 PDOS 的子目录**不再提交作业**，只归集；
     未完成的照常提交；`--force` 可强制重算；
  3. vaspkit 的元素级 PDOS（`PDOS_<元素>_UP/DW.dat`）一并复制到
     `<容器>/dos_all_results/<子目录>/`，且归集目录在打包后**保留**。

跑法：``python samples/run_dos_batch_samples.py``
"""
import sys
import types
import shutil
import pathlib
import builtins

SAMPLES = pathlib.Path(__file__).resolve().parent
REPO = SAMPLES.parent
sys.path.insert(0, str(REPO))

# 只加载 esc.dos / esc.batch：esc/__init__.py 会连带 import 依赖 numpy 的模块，
# 而 dos 这条链路本身完全不需要 numpy（样例因此能在裸环境里跑）。
_pkg = types.ModuleType("esc")
_pkg.__path__ = [str(REPO / "esc")]
sys.modules.setdefault("esc", _pkg)

import esc.dos as dos                                          # noqa: E402

WORK = SAMPLES / "cases" / "_dos_batch_case"                  # samples/cases/ 已被 .gitignore 覆盖
PASS, FAIL = [], []


def check(cond, msg):
    (PASS if cond else FAIL).append(msg)
    print(f"  [{'OK  ' if cond else 'FAIL'}] {msg}")


# --------------------------------------------------------------------------- #
# 造样例：一个"母容器 + 若干子计算"，每个子计算的 dos/ 状态不同
# --------------------------------------------------------------------------- #
def write_pdos(path, row_values):
    """造一个 vaspkit 形态的元素 PDOS（能量 + 若干轨道列 + 末列=该元素总量）"""
    with open(path, "w", encoding="utf-8") as f:
        f.write("# Energy(eV-Ef)  s  p  d  elem\n")
        for e, v in row_values:
            f.write(f"{e:14.6f}  0.0  0.0  0.0  {v:12.6f}\n")


ENERGIES = [-2.0 + 0.25 * i for i in range(9)]                 # 9 行，便于逐点核对
SERIES = {("O", "UP"): [0.0, 0.5, 1.5, 2.0, 1.0, 0.0, 0.0, 0.0, 0.0],
          ("O", "DW"): [0.0, 0.1, 0.4, 0.6, 0.3, 0.0, 0.0, 0.0, 0.0],
          ("P", "UP"): [0.0, 0.0, 0.2, 0.9, 0.4, 0.0, 0.0, 0.0, 0.0],
          ("P", "DW"): [0.0, 0.0, 0.1, 0.3, 0.2, 0.0, 0.0, 0.0, 0.0]}


def make_calc(root, name, *, with_pdos, has_doscar):
    d = root / name
    (d / "dos").mkdir(parents=True, exist_ok=True)
    for f in ("CONTCAR", "POTCAR", "CHGCAR", "KPOINTS", "WAVECAR"):
        (d / f).write_text("sample\n", encoding="utf-8")
    (d / "INCAR").write_text("ALGO = Normal\nEDIFF = 1E-05\n", encoding="utf-8")
    (d / "OUTCAR").write_text("  dimension x: NGXF = 8 NGYF = 8 NGZF = 8\n", encoding="utf-8")
    (d / "vasp_slurm.sh").write_text("#!/bin/bash\n# sample\n", encoding="utf-8")
    if has_doscar:
        (d / "dos" / "DOSCAR").write_text("sample doscar\n", encoding="utf-8")
        (d / "dos" / "BAND.dat").write_text("# k  E\n0.0  -1.0\n", encoding="utf-8")
    if with_pdos:
        for (elem, tag), vals in SERIES.items():
            write_pdos(d / "dos" / f"PDOS_{elem}_{tag}.dat", zip(ENERGIES, vals))
    return d


def read_matrix(path):
    header, rows = None, []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("#"):
            header = line
        elif line.strip():
            rows.append([float(x) for x in line.split()])
    return header, rows


class Recorder:
    """截获提交/守护，确认"已完成的不提交"、且不真的等队列"""

    def __init__(self):
        self.submitted, self.daemonized = [], []
        self._submit = dos.TaskSubmitter.__dict__["submit_job"]
        self._daemonize = dos.TaskSubmitter.__dict__["daemonize"]
        self._input = builtins.input

    def __enter__(self):
        dos.TaskSubmitter.submit_job = classmethod(
            lambda cls, work_dir, script_name="vasp_slurm.sh", desc="", verbose=True:
            (self.submitted.append(pathlib.Path(work_dir).parent.name), "SAMPLE-JID")[1])
        dos.TaskSubmitter.daemonize = staticmethod(
            lambda *a, **k: self.daemonized.append(a))
        builtins.input = lambda *a, **k: "y"
        return self

    def __exit__(self, *exc):
        dos.TaskSubmitter.submit_job = self._submit
        dos.TaskSubmitter.daemonize = self._daemonize
        builtins.input = self._input
        return False


def main():
    shutil.rmtree(WORK, ignore_errors=True)
    container = WORK / "defect"
    make_calc(container, "Na15_del0", with_pdos=True, has_doscar=True)      # 已完成
    make_calc(container, "Na15_del1", with_pdos=False, has_doscar=True)     # 只有 DOSCAR
    make_calc(container, "Na15_del2", with_pdos=False, has_doscar=False)    # 尚未算

    print("### 1. 幂等：已完成的跳过提交，未完成的照常提交")
    with Recorder() as rec:
        dos._run_dos_batch(container, "dos", explicit=True, force=False)
    print(f"   提交={rec.submitted} 守护={len(rec.daemonized)}")
    check("Na15_del0" not in rec.submitted, "已完成（DOSCAR+PDOS 齐备）的 Na15_del0 未提交作业")
    check(rec.submitted == ["Na15_del1", "Na15_del2"],
          f"只提交了未完成的两个: {rec.submitted}")
    check(len(rec.daemonized) == 1, "存在待算任务时注入了守护进程")

    out = container / "dos_all_results"
    got = sorted(p.name for p in (out / "Na15_del0").iterdir()) if (out / "Na15_del0").is_dir() else []
    print(f"   归集内容: {got}")
    check("PDOS_TOTAL_MERGED.dat" in got, "已完成子目录被直接归集出总表")
    check({"PDOS_O_UP.dat", "PDOS_O_DW.dat", "PDOS_P_UP.dat", "PDOS_P_DW.dat"} <= set(got),
          "元素级 PDOS（PDOS_<元素>_UP/DW.dat）也复制到了归集子目录")
    check("PDOS_TOTAL_MERGED_UP.dat" not in got and "PDOS_TOTAL_MERGED_DW.dat" not in got,
          "单自旋中间矩阵不参与归集（只保留合并后的单文件）")
    check(not (out / "Na15_del1").exists(), "未完成的子目录没有被归集")

    print("\n### 2. 合并总表的列与数值")
    header, rows = read_matrix(out / "Na15_del0" / "PDOS_TOTAL_MERGED.dat")
    cols = header.lstrip("#").split()[1:]
    print(f"   列: {cols}")
    check(cols == ["O_UP", "P_UP", "O_DW", "P_DW"],
          "列顺序 = 全部 UP 元素列 后接 全部 DW 元素列")
    check(len(rows) == len(ENERGIES), f"行数 {len(rows)} == 能量点数 {len(ENERGIES)}")
    err = 0.0
    for i, e in enumerate(ENERGIES):
        err = max(err, abs(rows[i][0] - e))
        for j, key in enumerate([("O", "UP"), ("P", "UP"), ("O", "DW"), ("P", "DW")]):
            err = max(err, abs(rows[i][j + 1] - SERIES[key][i]))
    check(err < 1e-9, f"与源 PDOS 逐点一致（最大偏差 {err:.2e}）")

    print("\n### 3. 重跑幂等：不重复生列、不重复提交")
    before = (out / "Na15_del0" / "PDOS_TOTAL_MERGED.dat").read_text(encoding="utf-8")
    with Recorder() as rec2:
        dos._run_dos_batch(container, "dos", explicit=True, force=False)
    after = (out / "Na15_del0" / "PDOS_TOTAL_MERGED.dat").read_text(encoding="utf-8")
    check(before == after, "第二次运行输出逐字节一致")
    check("TOTAL" not in before.splitlines()[0],
          "表头没有凭空多出 TOTAL 列（自身融合产物未被当成元素再融一次）")
    check("Na15_del0" not in rec2.submitted, "第二次运行仍然跳过已完成的 Na15_del0")

    print("\n### 4. 全部完成：零提交、打包、但保留归集目录")
    c2 = WORK / "defect_all_done"
    make_calc(c2, "Na15_del0", with_pdos=True, has_doscar=True)
    make_calc(c2, "Na15_del1", with_pdos=True, has_doscar=True)
    with Recorder() as rec3:
        dos._run_dos_batch(c2, "dos", explicit=True, force=False)
    check(rec3.submitted == [], f"零提交: {rec3.submitted}")
    check(rec3.daemonized == [], "无待等待作业 -> 不注入守护进程")
    check((c2 / "dos_all_results.tar.gz").exists(), "已生成 dos_all_results.tar.gz")
    check((c2 / "dos_all_results").is_dir(), "归集目录被打包后仍然保留（可逐个回看）")

    print("\n### 5. --force 强制重算")
    with Recorder() as rec4:
        dos._run_dos_batch(c2, "dos", explicit=True, force=True)
    check(len(rec4.submitted) == 2, f"--force 下两个子目录都重新提交: {rec4.submitted}")

    print("\n### 6. 非自旋（ISPIN=1）仍是一个总表，列名不带 _UP/_DW")
    ns = WORK / "nonspin"
    ns.mkdir(parents=True)
    for elem, vals in (("O", SERIES[("O", "UP")]), ("P", SERIES[("P", "UP")])):
        with open(ns / f"PDOS_{elem}.dat", "w", encoding="utf-8") as f:
            f.write(f"# Energy(eV-Ef)  s  p  d  {elem}\n")
            for e, v in zip(ENERGIES, vals):
                f.write(f"{e:14.6f}  0.0  0.0  0.0  {v:12.6f}\n")
    made = dos._merge_pdos_components(ns)
    hdr, rws = read_matrix(made[0])
    check([p.name for p in made] == ["PDOS_TOTAL_MERGED.dat"], "非自旋也只产出一个总表")
    check(hdr.lstrip("#").split()[1:] == ["O", "P"], f"非自旋列名就是元素名: {hdr.strip()}")
    check(len(rws) == len(ENERGIES), "非自旋行数正确")

    print("\n" + "=" * 78)
    print(f"通过 {len(PASS)} 项，失败 {len(FAIL)} 项")
    for f in FAIL:
        print(f"  ✗ {f}")
    print("=" * 78)
    return 1 if FAIL else 0


if __name__ == "__main__":
    sys.exit(main())
