# -*- coding: utf-8 -*-
"""本次改进的回归测试：路径契约、POSCAR/INCAR 解析、演练模式与配置改写。"""
import contextlib
import io
import pathlib
import tempfile
import unittest

import core
import ui
import slurm_gen
from check import checkinp
from neb import common as neb_common
from pathutil import first_positional, resolve_target_dir, copy_asset, remove_files


def _poscar(title="test", elements=("Si",), counts=(1,), coord="Direct",
            selective=False, scale="1.0"):
    lines = [title, scale, "5 0 0", "0 5 0", "0 0 5",
             " ".join(elements), " ".join(str(c) for c in counts)]
    if selective:
        lines.append("Selective dynamics")
    lines.append(coord)
    for i in range(sum(counts)):
        lines.append(f"{0.1 * (i + 1):.3f} 0.000 0.000" + (" T T T" if selective else ""))
    return "\n".join(lines) + "\n"


class TestPathUtil(unittest.TestCase):
    def test_positional_skips_flags(self):
        self.assertEqual(first_positional(["--vdw=12", "out"], "d"), "out")
        self.assertEqual(first_positional(["--novdw"], "d"), "d")
        self.assertEqual(first_positional(["--x", "a", "--y=1"], "d"), "a")

    def test_resolve_target_dir(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        self.assertEqual(resolve_target_dir([], "geo", tmp), tmp / "geo")
        self.assertEqual(resolve_target_dir(["--novdw"], "cell", tmp), tmp / "cell")
        self.assertEqual(resolve_target_dir(["out"], "geo", tmp), tmp / "out")
        self.assertEqual(resolve_target_dir(["."], "geo", tmp), tmp)

    def test_copy_asset_same_file_is_noop(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        p = tmp / "POSCAR"
        p.write_text("x", encoding="utf-8")
        self.assertFalse(copy_asset(p, p))
        self.assertFalse(copy_asset(p, tmp / "POSCAR"))
        self.assertTrue(copy_asset(p, tmp / "sub" / "POSCAR"))
        self.assertTrue((tmp / "sub" / "POSCAR").exists())

    def test_remove_files_only_files(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "OUTCAR").write_text("x", encoding="utf-8")
        (tmp / "keep.txt").write_text("x", encoding="utf-8")
        sub = tmp / "sub"
        sub.mkdir()
        (sub / "OUTCAR").write_text("x", encoding="utf-8")
        removed = remove_files(tmp, ["OUTCAR", "sub"])
        self.assertEqual(removed, ["OUTCAR"])
        self.assertTrue((tmp / "keep.txt").exists())
        self.assertTrue(sub.exists())


class TestCoreParsing(unittest.TestCase):
    def test_blank_title_selective_dynamics(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "POSCAR").write_text(
            _poscar(title="", elements=("Si",), counts=(1,), selective=True),
            encoding="utf-8")
        cell, elements, counts, cart = core.read_poscar_geometry(tmp / "POSCAR")
        self.assertIsNotNone(cell)
        self.assertEqual(elements, ["Si"])
        self.assertEqual(counts, [1])
        self.assertEqual(cart.shape, (1, 3))
        self.assertAlmostEqual(float(cart[0, 0]), 0.5)

    def test_negative_scale_volume(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "POSCAR").write_text(_poscar(scale="-8.0"), encoding="utf-8")
        cell, _e, _c, _cart = core.read_poscar_geometry(tmp / "POSCAR")
        self.assertIsNotNone(cell)
        self.assertAlmostEqual(float(cell[0, 0]), 2.0)

    def test_smart_modify_case_insensitive(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        incar = tmp / "INCAR"
        incar.write_text("ENCUT = 400\nISPIN = 2\n", encoding="utf-8")
        core.smart_modify_incar(incar, {"encut": 520}, to_disable=["ispin"])
        txt = incar.read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^ENCUT\s*=\s*520\b")
        self.assertNotRegex(txt, r"(?m)^encut\s*=")
        self.assertEqual(txt.count("ENCUT"), 1)
        self.assertRegex(txt, r"(?m)^#ISPIN")

    def test_setup_magmom_non_interactive_default(self):
        old_stdin = core.sys.stdin
        core.sys.stdin = io.StringIO("")
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                mag, ldaul, ldauu, _j = core.setup_magmom_and_u(
                    ["Fe", "O"], [1, 1], True, u_dict=None)
        finally:
            core.sys.stdin = old_stdin
        self.assertEqual(ldaul, "2 -1")
        self.assertAlmostEqual(float(ldauu.split()[0]), 4.5)
        self.assertIn("1*4.0", mag)


class TestCheckFailClosed(unittest.TestCase):
    def test_missing_potcar_fatal(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "POSCAR").write_text(_poscar(), encoding="utf-8")
        (tmp / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        issues = checkinp.check_dir(tmp)
        self.assertTrue(any(lv == "fatal" and "POTCAR" in m for lv, m in issues))

    def test_empty_poscar_falls_back_to_contcar(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "POSCAR").write_text("", encoding="utf-8")
        (tmp / "CONTCAR").write_text(_poscar(), encoding="utf-8")
        (tmp / "POTCAR").write_text("   TITEL  = PAW_PBE Si\n   ZVAL = 4.0\n", encoding="utf-8")
        (tmp / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        issues = checkinp.check_dir(tmp)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])


class TestDryRunContract(unittest.TestCase):
    def tearDown(self):
        ui.TaskSubmitter.set_submit_enabled(True)

    def test_confirm_submit_does_not_prompt_in_dry_run(self):
        ui.TaskSubmitter.set_submit_enabled(False)
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(ui.TaskSubmitter.confirm_submit("submit? "))

    def test_submit_job_dry_run_skips_precheck(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        # 没有 POSCAR/POTCAR：真实提交会被预检拦住，但演练只应生成/检查脚本
        (tmp / "vasp_slurm.sh").write_text("#!/bin/bash\n", encoding="utf-8")
        ui.TaskSubmitter.set_submit_enabled(False)
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            jid = ui.TaskSubmitter.submit_job(tmp, "vasp_slurm.sh", verbose=True)
        self.assertIsNone(jid)
        self.assertIn("--no-submit", buf.getvalue())


class TestMachineConfig(unittest.TestCase):
    def setUp(self):
        self._old = slurm_gen.CONFIG

    def tearDown(self):
        slurm_gen.CONFIG = self._old

    def test_typed_exe_uses_configured_basename(self):
        slurm_gen.CONFIG = dict(slurm_gen.DEFAULT_CONFIG)
        slurm_gen.CONFIG.update({
            "vasp_exe": {"cpu": "/opt/vasp/bin/vasp_custom"},
            "launcher": "", "walltime": None,
        })
        text = 'VASP_EXE="/old/vasp_std"\n# VASP_EXE="/old/vasp_gam"\n'
        out = slurm_gen._apply_machine_profile(text, "cpu")
        self.assertIn('VASP_EXE="/opt/vasp/bin/vasp_custom"', out)
        self.assertIn('# VASP_EXE="/opt/vasp/bin/vasp_gam"', out)

    def test_inherited_script_derives_bin_dir_from_single_vasp_exe_dir(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "vasp_std").write_text("x", encoding="utf-8")
        slurm_gen.CONFIG = dict(slurm_gen.DEFAULT_CONFIG)
        slurm_gen.CONFIG.update({
            "vasp_exe": {"cpu": str(tmp / "vasp_std")},
            "vasp_bin_dir": None,
            "launcher": "", "walltime": None,
        })
        text = 'VASP_EXE="/nonexistent/old/vasp_std"\n'
        out = slurm_gen._apply_machine_profile(text, None)
        self.assertIn('VASP_EXE="' + str(tmp / "vasp_std").replace("\\", "/") + '"', out)


class TestParchgParser(unittest.TestCase):
    def test_eigenval_parses_all_kpoints(self):
        from esc import parchg
        tmp = pathlib.Path(tempfile.mkdtemp())
        eigenval = (
            "Si\n 1 1 1\n 0.0\n 0.0\n 2 2 1\n"
            "0.0 0.0 0.0 0.5\n"
            "1 1.0 1.0\n2 2.0 0.0\n"
            "\n"
            "0.5 0.0 0.0 0.5\n"
            "1 0.5 1.0\n2 3.0 0.0\n"
        )
        (tmp / "EIGENVAL").write_text(eigenval, encoding="utf-8")
        import os
        old = os.getcwd()
        os.chdir(tmp)
        try:
            is_spin, up, dn = parchg._parse_eigenval_structure()
        finally:
            os.chdir(old)
        self.assertFalse(is_spin)
        self.assertEqual(dn, [])
        self.assertEqual(len(up), 4)
        self.assertEqual(sorted(b["e"] for b in up), [0.5, 1.0, 2.0, 3.0])


class TestNebRetune(unittest.TestCase):
    def test_mem_preserved_when_not_overridden(self):
        tmp = pathlib.Path(tempfile.mkdtemp())
        script = tmp / "vasp_slurm.sh"
        script.write_text(
            "#!/bin/bash\n#SBATCH -p debug\n#SBATCH --ntasks-per-node=2\n"
            "#SBATCH --mem=300G\nmpirun -np 2 $VASP_EXE\n", encoding="utf-8")
        neb_common.retune_slurm_script(script, 5, 25, None)
        txt = script.read_text(encoding="utf-8")
        self.assertIn("#SBATCH --mem=300G", txt)
        self.assertIn("#SBATCH --ntasks-per-node=5", txt)


class TestRemainingFixes(unittest.TestCase):
    def test_voltage_missing_dir_returns_error_code(self):
        import os
        import voltage
        tmp = pathlib.Path(tempfile.mkdtemp())
        old = os.getcwd()
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rc = voltage.run_voltage_calc(["no_such_phase_dir"])
        finally:
            os.chdir(old)
        self.assertEqual(rc, 1)

    def test_parse_poscar_raises_typed_error(self):
        from errors import VaspflowError
        tmp = pathlib.Path(tempfile.mkdtemp())
        (tmp / "POSCAR").write_text("", encoding="utf-8")
        with self.assertRaises(VaspflowError) as ctx:
            core.parse_poscar(tmp / "POSCAR")
        self.assertIn("V-MATE", str(ctx.exception))
        self.assertEqual(ctx.exception.code, 1)

    def test_lobster_script_applies_machine_profile(self):
        from esc.cohp import workflow
        tmp = pathlib.Path(tempfile.mkdtemp())
        cfg = dict(slurm_gen.DEFAULT_CONFIG)
        cfg.update({
            "partition": "gpu_test", "account": "acct_test",
            "walltime": "24:00:00", "lobster_mem": "120G", "prelude": [],
        })
        old_load = slurm_gen._load_config
        old_cfg = slurm_gen.CONFIG
        slurm_gen._load_config = lambda verbose=False: cfg
        slurm_gen.CONFIG = cfg
        try:
            out = workflow.create_lobster_slurm_script(tmp, "/opt/lobster", 8)
            text = out.read_text(encoding="utf-8")
        finally:
            slurm_gen._load_config = old_load
            slurm_gen.CONFIG = old_cfg
        self.assertIn("#SBATCH -p gpu_test", text)
        self.assertIn("#SBATCH -A acct_test", text)
        self.assertIn("#SBATCH -t 24:00:00", text)
        self.assertIn("#SBATCH --mem=120G", text)
        self.assertNotIn("#SBATCH -p debug", text)

    def test_find_ancestor_file_prefers_local(self):
        from opt import surf_opt
        tmp = pathlib.Path(tempfile.mkdtemp())
        sub = tmp / "sub"
        sub.mkdir()
        (tmp / "INCAR").write_text("ENCUT = 400\n", encoding="utf-8")
        (sub / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        self.assertEqual(surf_opt.find_ancestor_file(sub, "INCAR"), sub / "INCAR")
        (sub / "INCAR").unlink()
        self.assertEqual(surf_opt.find_ancestor_file(sub, "INCAR"), tmp / "INCAR")

    def test_vasp_output_parses_outcar(self):
        import vasp_output
        tmp = pathlib.Path(tempfile.mkdtemp())
        outro = tmp / "OUTCAR"
        outro.write_text(
            "   ENCUT  =  520.0 eV\n"
            "  free  energy   TOTEN  =      -10.500000 eV\n"
            "  energy  without entropy=     -10.400000  energy(sigma->0) =     -10.450000\n"
            " reached required accuracy - stopping structural energy minimisation\n"
            " General timing and accounting informations for this job:\n",
            encoding="utf-8")
        info = vasp_output.parse_energy_file(outro)
        self.assertAlmostEqual(info["toten"], -10.5)
        self.assertAlmostEqual(info["sigma0"], -10.45)
        self.assertAlmostEqual(info["encut"], 520.0)
        self.assertEqual(info["n_steps"], 1)
        self.assertTrue(info["finished"])
        self.assertTrue(info["ionic_ok"])
        self.assertEqual(vasp_output.find_energy_source(tmp)[0], outro)

    def test_cohp_missing_structure_returns_error(self):
        import os
        from esc.cohp import workflow
        tmp = pathlib.Path(tempfile.mkdtemp())
        old = os.getcwd()
        os.chdir(tmp)
        try:
            with contextlib.redirect_stdout(io.StringIO()):
                rc = workflow.run_cohp_workflow(["cohp_missing"])
        finally:
            os.chdir(old)
        self.assertEqual(rc, 1)

    def test_adsorb_stale_vdw_keys(self):
        from opt import adsorb
        self.assertIn("LUSE_VDW", adsorb.VDW_STALE_KEYS)
        self.assertIn("BPARAM", adsorb.VDW_STALE_KEYS)
        self.assertNotIn("IVDW", adsorb.VDW_STALE_KEYS)


if __name__ == "__main__":
    unittest.main()
