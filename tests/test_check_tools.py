# -*- coding: utf-8 -*-
"""check 命令：输入自检、Slurm 解析、目录类型识别与 --json 输出。"""

import json
import io
import contextlib
import pathlib
import tempfile
import unittest

import check
from check import checkinp, check_slurm
import check._common as common


class TestInputCheck(unittest.TestCase):
    def test_detects_potcar_order_mismatch(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(
            "Na Fe P O\n1.0\n 6 0 0\n 0 6 0\n 0 0 6\n"
            "Na Fe P O\n1 1 1 1\nDirect\n0 0 0\n0.1 0.1 0.1\n0.2 0.2 0.2\n0.3 0.3 0.3\n",
            encoding="utf-8")
        (d / "POTCAR").write_text(
            "".join(f"   TITEL  = PAW_PBE {e}\n   ZVAL = 6.0\n" for e in ("Fe", "Na", "P", "O")),
            encoding="utf-8")
        (d / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        issues = checkinp.check_dir(d)
        levels = [lv for lv, _ in issues]
        self.assertIn("fatal", levels)

    def test_clean_case_has_no_fatal(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(
            "Si\n1.0\n 5 0 0\n 0 5 0\n 0 0 5\nSi\n1\nDirect\n0 0 0\n", encoding="utf-8")
        (d / "POTCAR").write_text("   TITEL  = PAW_PBE Si\n   ZVAL = 4.0\n", encoding="utf-8")
        (d / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        issues = checkinp.check_dir(d)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])


class TestCheckSlurm(unittest.TestCase):
    def test_dir_hint_categories(self):
        self.assertEqual(check_slurm._dir_hint("/a/neb"), "NEB 工作目录")
        self.assertEqual(check_slurm._dir_hint("/a/neb/path"), "NEB 路径段")
        self.assertEqual(check_slurm._dir_hint("/a/neb/path/03"), "path/03（NEB 图像）")
        self.assertEqual(check_slurm._dir_hint("/a/neb/IS"), "NEB 端点")
        self.assertEqual(check_slurm._dir_hint("/a/x/cdd/CONTCAR2"), "cdd 分量（CONTCAR2）")

    def test_json_output(self):
        def fake_run(cmd, timeout=20):
            if cmd[:1] == ["squeue"]:
                return "202|user|R|0:32:11|debug|1|vasp_gpu_calc|node1\n"
            if cmd[:2] == ["scontrol", "show"]:
                return ("JobId=202 Partition=debug WorkDir=/data/neb/path "
                        "Command=/data/neb/path/vasp_slurm.sh NumNodes=1 "
                        "NumTasks=5 NumCPUs=25 Gres=gpu:2 StdOut=/data/neb/path/vasp_%j.out\n")
            if cmd[:2] == ["scontrol", "show"]:
                return ""
            return "node1\n"
        old = check_slurm._run
        check_slurm._run = fake_run
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = check_slurm.run_check_slurm(["--json"])
            self.assertEqual(rc, 0)
            data = json.loads(buf.getvalue())
            self.assertEqual(data["jobs"][0]["jobid"], "202")
            self.assertEqual(data["jobs"][0]["workdir"], "/data/neb/path")
        finally:
            check_slurm._run = old

    def test_slurm_node_info_parse(self):
        def fake_run(cmd, timeout=20):
            return ("NodeName=node1 Gres=gpu:a10:8 AllocTRES=cpu=25,gres/gpu=2 "
                    "CPUAlloc=25 CPUTot=128 CPULoad=12.5 RealMemory=1000")
        old = common._run
        common._run = fake_run
        try:
            info = common._slurm_node_info()
            self.assertEqual(info["gres_total"], 8)
            self.assertEqual(info["gres_alloc"], 2)
            self.assertEqual(info["cpu_alloc"], 25)
            self.assertEqual(info["cpu_total"], 128)
            self.assertEqual(info["load"], 12.5)
        finally:
            common._run = old


if __name__ == "__main__":
    unittest.main()
