# -*- coding: utf-8 -*-
"""ui.wait_jobs 与 core 的 ALGO 继承 / POSCAR 全量读取。"""

import io
import pathlib
import tempfile
import unittest

import core
import ui


class TestWaitJobs(unittest.TestCase):
    def test_wait_jobs_until_gone(self):
        old = ui.job_is_running
        calls = {"n": 0}

        def fake(jid):
            calls["n"] += 1
            return calls["n"] < 2      # 第一次还在，第二次离开

        ui.job_is_running = fake
        try:
            log = io.StringIO()
            ui.wait_jobs([("123", ".", "测试作业")], log, interval=0)
            out = log.getvalue()
            self.assertIn("测试作业", out)
            self.assertIn("123", out)
        finally:
            ui.job_is_running = old

    def test_on_done_callback(self):
        old = ui.job_is_running
        seen = []
        ui.job_is_running = lambda jid: False
        try:
            ui.wait_jobs([("9", ".", "x")], io.StringIO(), interval=0,
                         on_done=lambda jid, folder, name, log: seen.append((jid, name)))
            self.assertEqual(seen, [("9", "x")])
        finally:
            ui.job_is_running = old


class TestCoreHelpers(unittest.TestCase):
    def test_get_inherited_algo(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "INCAR").write_text("ALGO = Fast\n", encoding="utf-8")
        self.assertEqual(core.get_inherited_algo(d), "Fast")
        (d / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        self.assertEqual(core.get_inherited_algo(d), "Normal")
        self.assertEqual(core.get_inherited_algo(d / "不存在"), "Normal")

    def test_read_poscar_full(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(
            "Si\n1.0\n 5 0 0\n 0 5 0\n 0 0 5\nSi\n2\nDirect\n0 0 0\n0.5 0.5 0.5\n",
            encoding="utf-8")
        full = core.read_poscar_full(d / "POSCAR")
        self.assertIsNotNone(full)
        self.assertEqual(full["elements"], ["Si"])
        self.assertEqual(full["counts"], [2])
        self.assertIn("Si1", full["tag_to_global"])
        self.assertEqual(full["tag_to_global"]["Si2"], 2)


if __name__ == "__main__":
    unittest.main()
