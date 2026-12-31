# -*- coding: utf-8 -*-
"""sym 报告生成与已有目录检查（SYM_REPORT.txt / STABLE_CONTCAR）。"""

import contextlib
import io
import os
import pathlib
import tempfile
import unittest

from opt import sym_report


POSCAR = (
    "test\n1.0\n10 0 0\n0 10 0\n0 0 10\nNa Fe Lu O\n1 1 1 1\nDirect\n"
    "0 0 0\n0.1 0 0\n0.2 0 0\n0.3 0 0\n"
)


def _outcar(energy, converged=True, static=False):
    s = (
        f" free  energy   TOTEN  = {energy:18.8f} eV\n"
        f" energy  without entropy= 0  energy(sigma->0) = {energy:18.8f}\n"
        " ENCUT  =  520.0\n"
        " General timing and accounting informations for this job:\n"
    )
    if converged:
        s += " reached required accuracy - stopping structural energy minimisation\n"
    return s


def _make_subdir(master, name, energy=None, converged=True, static=False, contcar=None):
    d = master / name
    d.mkdir(parents=True, exist_ok=True)
    (d / "POSCAR").write_text(POSCAR, encoding="utf-8")
    (d / "INCAR").write_text("IBRION = -1\nISPIN = 2\nLMAXMIX = 6\nLASPH = .TRUE.\n" if static else "IBRION = 2\nISPIN = 2\nLMAXMIX = 6\nLASPH = .TRUE.\n",
                             encoding="utf-8")
    if energy is not None:
        (d / "OUTCAR").write_text(_outcar(energy, converged=converged, static=static), encoding="utf-8")
        (d / "OSZICAR").write_text(f"  1 F= {energy:.6E}\n", encoding="utf-8")
        (d / "CONTCAR").write_text(contcar or POSCAR, encoding="utf-8")
    return d


class TestSymReport(unittest.TestCase):
    def _master(self):
        root = pathlib.Path(tempfile.mkdtemp())
        return root, root / "sym_Lu"

    def test_initial_report_incomplete(self):
        _root, master = self._master()
        _make_subdir(master, "Fe1")
        _make_subdir(master, "Fe2")
        self.assertTrue(sym_report.has_calc_subdirs(master))
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            path = sym_report.announce_after_creation(master)
        self.assertEqual(path.name, sym_report.REPORT_NAME)
        txt = path.read_text(encoding="utf-8")
        self.assertIn("[REPORT_STATUS] INCOMPLETE", txt)
        self.assertIn("计算尚未全部完成", txt)
        self.assertIn("Fe1", txt)
        self.assertIn("Fe2", txt)
        self.assertFalse((master / sym_report.STABLE_NAME).exists())
        self.assertIn("报告已生成", buf.getvalue())

    def test_existing_complete_generates_report_then_reports_both_done(self):
        _root, master = self._master()
        _make_subdir(master, "Fe1", energy=-100.5, contcar="Fe1 best\n")
        _make_subdir(master, "Fe2", energy=-100.0)
        # 手动删掉可能存在的旧报告，确保是“计算完成但没有报告”的场景
        (master / sym_report.REPORT_NAME).unlink(missing_ok=True)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        out = buf.getvalue()
        self.assertIn("计算任务已完成", out)
        self.assertIn("已生成报告", out)
        report = master / sym_report.REPORT_NAME
        txt = report.read_text(encoding="utf-8")
        self.assertIn("[REPORT_STATUS] COMPLETE", txt)
        self.assertIn("最稳定结构", txt)
        self.assertIn("Fe1", txt)
        self.assertIn("-100.500000", txt)
        self.assertIn("完成(收敛)", txt)
        stable = master / sym_report.STABLE_NAME
        self.assertTrue(stable.exists())
        self.assertEqual(stable.read_text(encoding="utf-8"), "Fe1 best\n")

        # 再次运行：应识别“计算与报告均已完成”，不重写报告
        mtime = report.stat().st_mtime
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        out2 = buf.getvalue()
        self.assertIn("计算任务与报告都已完成", out2)
        self.assertIn("Fe1", out2)
        self.assertEqual(report.stat().st_mtime, mtime)

    def test_incomplete_folder_generates_progress_report(self):
        _root, master = self._master()
        _make_subdir(master, "Fe1", energy=-100.5)
        _make_subdir(master, "Fe2")  # 未开始
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        out = buf.getvalue()
        self.assertIn("尚未全部完成", out)
        txt = (master / sym_report.REPORT_NAME).read_text(encoding="utf-8")
        self.assertIn("[REPORT_STATUS] INCOMPLETE", txt)
        self.assertFalse((master / sym_report.STABLE_NAME).exists())

    def test_stale_report_regenerated(self):
        _root, master = self._master()
        _make_subdir(master, "Fe1", energy=-100.5)
        _make_subdir(master, "Fe2", energy=-100.0)
        with contextlib.redirect_stdout(io.StringIO()):
            sym_report.check_existing_sym_folder(master)
        report = master / sym_report.REPORT_NAME
        self.assertIn("Fe1", report.read_text(encoding="utf-8"))

        # 重算 Fe2 变成能量更低；设置较新的 mtime，模拟报告过旧
        d2 = _make_subdir(master, "Fe2", energy=-200.0, contcar="Fe2 new best\n")
        future = report.stat().st_mtime + 10
        for f in d2.iterdir():
            os.utime(f, (future, future))
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        txt = report.read_text(encoding="utf-8")
        self.assertIn("Fe2", txt)
        self.assertIn("-200.000000", txt)
        self.assertIn("[REPORT_STATUS] COMPLETE", txt)
        self.assertIn("最稳定结构（TOTEN 最低）: Fe2", txt)
        self.assertEqual((master / sym_report.STABLE_NAME).read_text(encoding="utf-8"),
                         "Fe2 new best\n")

    def test_static_single_point_counts_complete(self):
        _root, master = self._master()
        _make_subdir(master, "Fe1", energy=-50.0, converged=False, static=True)
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        txt = (master / sym_report.REPORT_NAME).read_text(encoding="utf-8")
        self.assertIn("[REPORT_STATUS] COMPLETE", txt)
        self.assertIn("完成(静态)", txt)

    def test_calc_subdir_filter(self):
        _root, master = self._master()
        (master / ".hidden").mkdir(parents=True)
        (master / "notcalc").mkdir()
        (master / "empty").mkdir()
        _make_subdir(master, "Fe1")
        names = [d.name for d in sym_report.calc_subdirs(master)]
        self.assertEqual(names, ["Fe1"])

    def test_run_sym_workflow_existing_folder_no_poscar(self):
        from opt.sym import run_sym_workflow
        root, master = self._master()
        _make_subdir(master, "Fe1", energy=-100.5)
        _make_subdir(master, "Fe2", energy=-100.0)
        old = os.getcwd()
        os.chdir(root)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                run_sym_workflow(["sym_Lu"])
            out = buf.getvalue()
            self.assertIn("已生成报告", out)
            self.assertTrue((master / sym_report.REPORT_NAME).exists())
            self.assertEqual(
                [l for l in (master / sym_report.REPORT_NAME).read_text(encoding="utf-8").splitlines()
                 if "REPORT_STATUS" in l],
                ["[REPORT_STATUS] COMPLETE"])
            buf2 = io.StringIO()
            with contextlib.redirect_stdout(buf2):
                run_sym_workflow(["sym_Lu"])
            self.assertIn("计算任务与报告都已完成", buf2.getvalue())
        finally:
            os.chdir(old)

    def test_old_incar_missing_lmaxmix_warning(self):
        _root, master = self._master()
        d = _make_subdir(master, "Fe1", energy=-100.5)
        (d / "INCAR").write_text("IBRION = 2\nISPIN = 2\n", encoding="utf-8")
        with contextlib.redirect_stdout(io.StringIO()) as buf:
            sym_report.check_existing_sym_folder(master)
        out = buf.getvalue()
        self.assertIn("LMAXMIX 缺失或 < 6", out)
        self.assertIn("EDDDAV/ZHEGV", out)
        self.assertIn("Fe1", out)


if __name__ == "__main__":
    unittest.main()
