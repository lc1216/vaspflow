# -*- coding: utf-8 -*-
"""`.neb.common` 的脚本资源改写与 rank 校验规则（实测口径）。"""

import os
import pathlib
import tempfile
import unittest

from neb import common


SCRIPT_TEMPLATE = """#!/bin/bash
#SBATCH -p debug
#SBATCH --ntasks-per-node=2
#SBATCH --cpus-per-task=32
#SBATCH --mem=300G
export OMP_NUM_THREADS=32
VASP_EXE="/x/vasp_std"
mpirun -np 2 $VASP_EXE > vasp.log
"""


class TestRetune(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp()
        self.path = pathlib.Path(self.tmp) / "vasp_slurm.sh"
        self.path.write_text(SCRIPT_TEMPLATE, encoding="utf-8")

    def test_retune_writes_all_resources(self):
        common.retune_slurm_script(self.path, 5, 25, 5, mem_gb=300)
        txt = self.path.read_text(encoding="utf-8")
        self.assertIn("#SBATCH --ntasks-per-node=5", txt)
        self.assertIn("#SBATCH --cpus-per-task=25", txt)
        self.assertIn("#SBATCH --gres=gpu:5", txt)
        self.assertIn("#SBATCH --mem=300G", txt)
        self.assertIn("mpirun -np $SLURM_NTASKS", txt)
        self.assertIn("export VASP_EXE=", txt)
        self.assertIn("OMPI_COMM_WORLD_LOCAL_RANK", txt)
        self.assertIn("${SLURM_CPUS_PER_TASK:-25}", txt)
        self.assertNotIn("SLURM_LOCALID", txt)

    def test_retune_without_gpu_keeps_plain_mpirun(self):
        common.retune_slurm_script(self.path, 5, 25, None, mem_gb=300)
        txt = self.path.read_text(encoding="utf-8")
        self.assertNotIn("--gres=", txt)
        self.assertNotIn("OMPI_COMM_WORLD_LOCAL_RANK", txt)
        self.assertIn("mpirun -np $SLURM_NTASKS $VASP_EXE", txt)

    def test_retune_removes_old_duplicate_tasks_lines(self):
        self.path.write_text("#SBATCH -n 5\n#SBATCH --ntasks-per-node=5\n"
                             "#SBATCH --cpus-per-task=7\nmpirun -np 5 $VASP_EXE\n", encoding="utf-8")
        common.retune_slurm_script(self.path, 7, 7, 2)
        txt = self.path.read_text(encoding="utf-8")
        self.assertNotIn("#SBATCH -n ", txt)
        self.assertEqual(txt.count("--ntasks"), 1)
        self.assertIn("#SBATCH --ntasks-per-node=7", txt)

    def test_layout_validation(self):
        s = pathlib.Path(self.tmp) / "ok.sh"
        s.write_text("#SBATCH --ntasks-per-node=7\nmpirun -np $SLURM_NTASKS vasp_std\n", encoding="utf-8")
        ok, nt, _ = common.check_neb_script_layout(s, 5)
        self.assertFalse(ok)   # 7 不是 IMAGES=5 的整数倍
        s.write_text("#SBATCH --ntasks-per-node=5\nmpirun -np $SLURM_NTASKS vasp_std\n", encoding="utf-8")
        ok, nt, msg = common.check_neb_script_layout(s, 5)
        self.assertTrue(ok)
        self.assertEqual(nt, 5)

    def test_retune_endpoints(self):
        root = pathlib.Path(self.tmp) / "neb_multi"
        for name in ("IS", "TS_1", "FS"):
            d = root / name
            d.mkdir(parents=True)
            (d / "vasp_slurm.sh").write_text(SCRIPT_TEMPLATE, encoding="utf-8")
        res = common.retune_endpoints(root, gpus=2, cpus_per_task=32, cores=128)
        names = {n for n, _, _, _ in res}
        self.assertEqual(names, {"IS", "TS_1", "FS"})
        txt = (root / "IS" / "vasp_slurm.sh").read_text(encoding="utf-8")
        self.assertIn("#SBATCH --ntasks-per-node=2", txt)
        self.assertIn("#SBATCH --cpus-per-task=32", txt)
        self.assertIn("#SBATCH --gres=gpu:2", txt)


if __name__ == "__main__":
    unittest.main()
