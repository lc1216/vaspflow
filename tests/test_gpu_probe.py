# -*- coding: utf-8 -*-
"""GPU 探测兜底：nvidia-smi 失败时用 lspci 识别硬件，并报告驱动不可用。"""

import io
import json
import contextlib
import unittest

import slurm_gen
import neb.common
import check.check_gpu as cg


LSPCI = "\n".join([
    "3a:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "3b:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "3c:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "3d:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "bb:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "bc:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "bd:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
    "be:00.0 3D controller: NVIDIA Corporation GA102GL [A10] (rev a1)",
])


class _Res:
    def __init__(self, rc=0, out=""):
        self.returncode = rc
        self.stdout = out


class TestLspciGpu(unittest.TestCase):
    def test_parse_lspci(self):
        old = slurm_gen.subprocess.run
        slurm_gen.subprocess.run = lambda *a, **k: _Res(0, LSPCI)
        try:
            n, model = slurm_gen.lspci_gpus()
            self.assertEqual(n, 8)
            self.assertEqual(model, "A10")
        finally:
            slurm_gen.subprocess.run = old

    def test_native_system_driver_down(self):
        old = slurm_gen.subprocess.run
        slurm_gen.subprocess.run = lambda cmd, **k: (
            _Res(1) if "nvidia-smi" in cmd else
            (_Res(0, LSPCI) if cmd[:1] == ["lspci"] else _Res(1))
        )
        try:
            hw = slurm_gen._parse_native_system()
            self.assertEqual(hw["gpus"], 8)
            self.assertEqual(hw["gpu_model"], "A10")
            self.assertFalse(hw["gpu_driver_ok"])
        finally:
            slurm_gen.subprocess.run = old

    def test_detect_node_resources_fallback(self):
        old = neb.common.subprocess.run
        neb.common.subprocess.run = lambda cmd, **k: (
            _Res(0, LSPCI) if cmd[:1] == ["lspci"] else
            (_Res(1) if cmd[:1] == ["scontrol"] else _Res(0, "testnode\n"))
        )
        try:
            r = neb.common.detect_node_resources()
            self.assertEqual(r["gpus"], 8)
            self.assertEqual(r["gpu_model"], "A10")
        finally:
            neb.common.subprocess.run = old

    def test_check_gpu_reports_driver_problem(self):
        old = cg._run
        old_sg = slurm_gen.subprocess.run
        cg._run = lambda cmd, timeout=20: (
            "" if cmd[:1] == ["nvidia-smi"] else
            (LSPCI if cmd[:1] == ["lspci"] else
             (_Res(0, "testnode").stdout if cmd[:1] == ["hostname"] else ""))
        )
        slurm_gen.subprocess.run = lambda cmd, **k: (
            _Res(0, LSPCI) if cmd[:1] == ["lspci"] else _Res(1))
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                cg.run_check_gpu([])
            out = buf.getvalue()
            self.assertIn("lspci 检测到 8 张 NVIDIA 显卡", out)
            self.assertIn("nvidia-smi 不可用", out)
        finally:
            cg._run = old
            slurm_gen.subprocess.run = old_sg


class TestSinfoFallback(unittest.TestCase):
    def test_scontrol_failure_uses_sinfo(self):
        old = slurm_gen.subprocess.run

        def fake(cmd, **k):
            if cmd[:1] == ["sinfo"]:
                return _Res(0, "bms-10974418|debug|drain|gpu:a10:8\n")
            if cmd[:1] == ["hostname"]:
                return _Res(0, "bms-10974418\n")
            return _Res(1)

        slurm_gen.subprocess.run = fake
        try:
            nodes = slurm_gen.get_cluster_hardware_summary()
            info = nodes["bms-10974418"]
            self.assertEqual(info["state"], "drain")
            self.assertEqual(info["partition"], "debug")
            self.assertEqual(info["total_gpus"], 8)
            self.assertEqual(info["gpu_model"], "a10")
        finally:
            slurm_gen.subprocess.run = old


class TestMismatch(unittest.TestCase):
    def test_partial_visibility(self):
        old = slurm_gen.subprocess.run
        old_which = slurm_gen.shutil.which
        slurm_gen.shutil.which = lambda name: "/usr/bin/" + name

        def fake(cmd, **k):
            if cmd[:1] == ["nvidia-smi"]:
                return _Res(0, "NVIDIA A10\n")
            if cmd[:1] == ["lspci"]:
                return _Res(0, LSPCI)
            return _Res(1)

        slurm_gen.subprocess.run = fake
        try:
            hw = slurm_gen._parse_native_system()
            self.assertEqual(hw["gpus"], 1)
            self.assertTrue(hw["gpu_driver_ok"])
            self.assertEqual(hw["gpu_mismatch"], (1, 8))
        finally:
            slurm_gen.subprocess.run = old
            slurm_gen.shutil.which = old_which


class TestBinding(unittest.TestCase):
    def test_parse_vfio_and_nvidia(self):
        old = slurm_gen.subprocess.run
        lspci_out = """3a:00.0 3D controller [0302]: NVIDIA Corporation GA102GL [A10] [10de:2236] (rev a1)
        Kernel driver in use: nvidia
3b:00.0 3D controller [0302]: NVIDIA Corporation GA102GL [A10] [10de:2236] (rev a1)
        Kernel driver in use: vfio-pci
3c:00.0 3D controller [0302]: NVIDIA Corporation GA102GL [A10] [10de:2236] (rev a1)
"""
        slurm_gen.subprocess.run = lambda cmd, **k: _Res(0, lspci_out)
        try:
            ds = slurm_gen.lspci_gpu_details()
            self.assertEqual(len(ds), 3)
            self.assertEqual([d["driver"] for d in ds], ["nvidia", "vfio-pci", ""])
            self.assertEqual(ds[0]["model"], "A10")
            self.assertEqual(slurm_gen.lspci_gpus(), (3, "A10"))
        finally:
            slurm_gen.subprocess.run = old


if __name__ == "__main__":
    unittest.main()
