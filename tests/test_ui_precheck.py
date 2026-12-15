# -*- coding: utf-8 -*-
"""提交前自检（TaskSubmitter._precheck）的缓存与非交互行为。"""

import os
import pathlib
import tempfile
import unittest

from ui import TaskSubmitter


def _make_case(root: pathlib.Path, nions=1, bad_magmom=False):
    (root / "POSCAR").write_text(
        "Si\n1.0\n 5 0 0\n 0 5 0\n 0 0 5\n"
        "Si\n1\nDirect\n0 0 0\n",
        encoding="utf-8")
    (root / "POTCAR").write_text("   TITEL  = PAW_PBE Si\n   ZVAL = 4.0\n", encoding="utf-8")
    mag = "2*0" if bad_magmom else f"{nions}*0"
    (root / "INCAR").write_text(f"ISPIN = 2\nMAGMOM = {mag}\n", encoding="utf-8")


class TestPrecheck(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.dir = pathlib.Path(self.tmp)
        TaskSubmitter._CHECK_CACHE.clear()
        TaskSubmitter.set_submit_enabled(True)

    def tearDown(self):
        TaskSubmitter.set_submit_enabled(True)

    def test_non_interactive_refuses_fatal(self):
        _make_case(self.dir, nions=1, bad_magmom=True)
        ok = TaskSubmitter._precheck(self.dir, verbose=False, interactive=False)
        self.assertFalse(ok)
        self.assertIn("致命", TaskSubmitter.LAST_CHECK_ERROR)

    def test_cache_invalidated_after_fix(self):
        _make_case(self.dir, nions=1, bad_magmom=True)
        self.assertFalse(TaskSubmitter._precheck(self.dir, verbose=False, interactive=False))
        # 修正 INCAR：指纹改变 -> 必须重新检查
        (self.dir / "INCAR").write_text("ISPIN = 2\nMAGMOM = 1*0\n", encoding="utf-8")
        self.assertTrue(TaskSubmitter._precheck(self.dir, verbose=False, interactive=False))

    def test_no_submit_blocks_sbatch(self):
        _make_case(self.dir, nions=1, bad_magmom=False)
        (self.dir / "vasp_slurm.sh").write_text("#!/bin/bash\n", encoding="utf-8")
        TaskSubmitter.set_submit_enabled(False)
        self.assertIsNone(TaskSubmitter.submit_job(self.dir, "vasp_slurm.sh", verbose=False))


if __name__ == "__main__":
    unittest.main()
