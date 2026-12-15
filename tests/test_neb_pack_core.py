# -*- coding: utf-8 -*-
"""NEB 收敛门禁、pack 命名与 core 几何助手。"""

import io
import contextlib
import os
import pathlib
import tempfile
import unittest

import numpy as np

import core
from neb import auto_neb
from esc.charge_density.cdd_delta.molecule import find_molecules, _bond_cut, parse_formula


class TestNebGate(unittest.TestCase):
    def _endpoint(self, root, name, converged=True, contcar=True, steps=5, nsw=500):
        d = root / name
        d.mkdir(parents=True, exist_ok=True)
        (d / "INCAR").write_text(f"NSW = {nsw}\n", encoding="utf-8")
        if contcar:
            (d / "CONTCAR").write_text("x\n", encoding="utf-8")
        (d / "OSZICAR").write_text("".join(f"   {i} F= -.1E+03\n" for i in range(1, steps + 1)),
                                   encoding="utf-8")
        (d / "OUTCAR").write_text("reached required accuracy\n" if converged else "free energy\n",
                                  encoding="utf-8")
        return d

    def test_converged_passes(self):
        root = pathlib.Path(tempfile.mkdtemp())
        self._endpoint(root, "IS")
        self._endpoint(root, "FS")
        log = io.StringIO()
        self.assertTrue(auto_neb.ensure_endpoints_converged(root, log, ("IS", "FS")))

    def test_unconverged_nsw_exhausted_fails(self):
        root = pathlib.Path(tempfile.mkdtemp())
        self._endpoint(root, "IS")
        self._endpoint(root, "FS", converged=False, steps=500, nsw=500)
        log = io.StringIO()
        self.assertFalse(auto_neb.ensure_endpoints_converged(root, log, ("IS", "FS")))

    def test_force_env_overrides(self):
        root = pathlib.Path(tempfile.mkdtemp())
        self._endpoint(root, "IS")
        self._endpoint(root, "FS", converged=False, steps=500, nsw=500)
        os.environ["VASPFLOW_NEB_FORCE"] = "1"
        try:
            log = io.StringIO()
            self.assertTrue(auto_neb.ensure_endpoints_converged(root, log, ("IS", "FS")))
        finally:
            os.environ.pop("VASPFLOW_NEB_FORCE", None)


class TestPackNames(unittest.TestCase):
    def _make(self, root: pathlib.Path, folder: str):
        for sub in ("001", "002"):
            d = root / folder / sub
            d.mkdir(parents=True, exist_ok=True)
            (d / "CHGCAR").write_text("x" * 500, encoding="utf-8")

    def test_multi_root_same_name_gets_parent_prefix(self):
        from tools.pack import _pack_main
        tmp = pathlib.Path(tempfile.mkdtemp())
        self._make(tmp, "A/x")
        self._make(tmp, "B/x")
        old = os.getcwd()
        os.chdir(tmp)
        try:
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                rc = _pack_main(["A/x", "B/x", "--mode=multi", "--levels=1",
                                 "--name=CHGCAR", "--compress=none"])
            self.assertEqual(rc, 0)
            self.assertTrue((tmp / "A_x_CHGCAR_depth1.tar").exists())
            self.assertTrue((tmp / "B_x_CHGCAR_depth1.tar").exists())
        finally:
            os.chdir(old)


class TestCoreGeometry(unittest.TestCase):
    def test_read_poscar_geometry_and_vacuum(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(
            "Si\n1.0\n 10 0 0\n 0 10 0\n 0 0 20\n"
            "Si\n2\nDirect\n0.5 0.5 0.05\n0.5 0.5 0.15\n", encoding="utf-8")
        cell, els, cnts, cart = core.read_poscar_geometry(d / "POSCAR")
        self.assertIsNotNone(cell)
        self.assertEqual(els, ["Si"])
        self.assertEqual(cnts, [2])
        self.assertEqual(cart.shape, (2, 3))
        axis, name, gap = core.detect_vacuum_axis(cell, cart)
        self.assertEqual(name, "z")
        self.assertGreater(gap, 10)

    def test_unique_labels(self):
        root = pathlib.Path("/tmp")
        dirs = [root / "A/001", root / "B/001", root / "B/002"]
        self.assertEqual(core.unique_labels(root, dirs), ["A", "B/001", "B/002"])

    def test_inspect_dir_converged(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "OUTCAR").write_text("reached required accuracy\n", encoding="utf-8")
        (d / "OSZICAR").write_text("   1 F= -.10E+03\n   2 F= -.11E+03\n", encoding="utf-8")
        res = core.inspect_dir(d)
        self.assertEqual(res["state"], core.STATE_OK)
        self.assertAlmostEqual(res["energy"], -110.0)

    def test_push_dir_restores(self):
        old = os.getcwd()
        tmp = tempfile.mkdtemp()
        with core.push_dir(tmp):
            self.assertEqual(os.path.realpath(os.getcwd()), os.path.realpath(tmp))
        self.assertEqual(os.getcwd(), old)


class TestMolecule(unittest.TestCase):
    def test_bond_tolerance(self):
        self.assertAlmostEqual(_bond_cut("H", "O"), 1.25)
        self.assertAlmostEqual(_bond_cut("H", "O", 1.2), 1.5)
        self.assertAlmostEqual(_bond_cut("Fe", "O"), (1.32 + 0.66) * 1.12)

    def test_find_water(self):
        cell = np.diag([10.0, 10.0, 10.0])
        per = ["O", "H", "H"]
        cart = np.array([[5.0, 5.0, 5.0], [5.97, 5.0, 5.0], [4.03, 5.0, 5.0]])
        hits = find_molecules(cell, per, cart, "H2O")
        self.assertEqual(len(hits), 1)
        hits_tight = find_molecules(cell, per, cart, "H2O", tolerance=0.5)
        self.assertEqual(len(hits_tight), 0)


if __name__ == "__main__":
    unittest.main()
