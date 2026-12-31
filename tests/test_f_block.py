# -*- coding: utf-8 -*-
"""f 区元素（镧系/锕系）支持：数据、LDAUL/LMAXMIX、check、sym、PDOS/COHP 预设。"""

import io
import contextlib
import pathlib
import tempfile
import unittest

import core
from check import checkinp


def _poscar(elements, counts=None, coords=None):
    counts = counts or [1] * len(elements)
    if coords is None:
        coords = []
        for i in range(sum(counts)):
            coords.append(f"{0.1 * (i + 1):.3f} 0.000 0.000")
    return (
        "test\n1.0\n10 0 0\n0 10 0\n0 0 10\n"
        + " ".join(elements) + "\n"
        + " ".join(str(c) for c in counts) + "\nDirect\n"
        + "\n".join(coords) + "\n"
    )


def _potcar(elements):
    return "".join(f"   TITEL  = PAW_PBE {e}\n   ZVAL = 4.0\n" for e in elements)


class TestFBlockCore(unittest.TestCase):
    def test_full_f_block_registered(self):
        self.assertEqual(len(core.LANTHANIDES), 15)
        self.assertEqual(len(core.ACTINIDES), 15)
        self.assertEqual(core.F_BLOCK_ELEMENTS,
                         set(core.LANTHANIDES) | set(core.ACTINIDES))
        for el in ("La", "Ce", "Lu", "U", "Md", "No", "Lr"):
            self.assertIn(el, core.TM_DATA)
            self.assertEqual(core.TM_DATA[el].get("l"), 3)
        self.assertTrue(core.has_f_block(["Lu", "O"]))
        self.assertFalse(core.has_f_block(["Fe", "O"]))

    def test_hubbard_l_token(self):
        self.assertEqual(core.hubbard_l_token("Lu", 0.0), "-1")
        self.assertEqual(core.hubbard_l_token("Lu", 6.0), "3")
        self.assertEqual(core.hubbard_l_token("Eu", 4.5), "3")
        self.assertEqual(core.hubbard_l_token("Fe", 4.5), "2")
        self.assertEqual(core.hubbard_l_token("O", 0), "-1")

    def test_setup_magmom_and_u_f_element(self):
        mag, ldaul, ldauu, ldauj = core.setup_magmom_and_u(
            ["Lu", "O"], [1, 1], True, u_dict={"Lu": 0.0})
        self.assertEqual(ldaul, "-1 -1")
        self.assertEqual(ldauu, "0.0 0")
        self.assertEqual(mag, "1*0.0 1*0")

        mag, ldaul, ldauu, ldauj = core.setup_magmom_and_u(
            ["Lu", "O"], [1, 1], True, u_dict={"Lu": 6.0})
        self.assertEqual(ldaul, "3 -1")
        self.assertEqual(ldauu, "6.0 0")

    def test_setup_magmom_and_u_eu_default(self):
        shared = {el: data["u_default"] for el, data in core.TM_DATA.items()}
        _mag, ldaul, ldauu, _ldauj = core.setup_magmom_and_u(
            ["Eu", "O"], [1, 1], True, u_dict=shared)
        self.assertEqual(ldaul.split()[0], "3")
        self.assertAlmostEqual(float(ldauu.split()[0]), 4.5)


class TestAutoLmaxmix(unittest.TestCase):
    def _case(self, elements):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(_poscar(elements), encoding="utf-8")
        (d / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        return d, d / "INCAR"

    def test_f_element_gets_lmaxmix_6(self):
        d, incar = self._case(["Lu", "O"])
        core.smart_modify_incar(incar, {"ENCUT": 520})
        txt = incar.read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^\s*LMAXMIX\s*=\s*6\b")

    def test_existing_lmaxmix_4_raised_to_6(self):
        d, incar = self._case(["Lu", "O"])
        incar.write_text("ENCUT = 520\nLMAXMIX = 4\n", encoding="utf-8")
        core.smart_modify_incar(incar, {"ENCUT": 520})
        txt = incar.read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^\s*LMAXMIX\s*=\s*6\b")
        self.assertEqual(txt.count("LMAXMIX"), 1)

    def test_d_element_does_not_get_lmaxmix(self):
        d, incar = self._case(["Fe", "O"])
        core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertNotIn("LMAXMIX", incar.read_text(encoding="utf-8"))

    def test_explicit_lmaxmix_override_respected(self):
        d, incar = self._case(["Lu", "O"])
        core.smart_modify_incar(incar, {"LMAXMIX": 4})
        self.assertRegex(incar.read_text(encoding="utf-8"),
                         r"(?m)^\s*LMAXMIX\s*=\s*4\b")

    def test_existing_lmaxmix_6_with_description_kept(self):
        # INCAR 模板常在数值后带 "(Mixing cut-off, 4-d, 6-f)" 说明；
        # 不能把说明当值而误判成 LMAXMIX < 6。
        d, incar = self._case(["Lu", "O"])
        incar.write_text(
            "ENCUT = 520\nLMAXMIX = 6 (Mixing cut-off, 4-d, 6-f)\n",
            encoding="utf-8")
        core.smart_modify_incar(incar, {"ENCUT": 520})
        txt = incar.read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^\s*LMAXMIX\s*=\s*6\b")
        self.assertEqual(txt.count("LMAXMIX"), 1)

    def test_existing_lmaxmix_4_with_description_raised(self):
        d, incar = self._case(["Lu", "O"])
        incar.write_text(
            "ENCUT = 520\nLMAXMIX = 4 (For d elements)\n",
            encoding="utf-8")
        core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertRegex(incar.read_text(encoding="utf-8"),
                         r"(?m)^\s*LMAXMIX\s*=\s*6\b")


class TestCheckFBlock(unittest.TestCase):
    def _dir(self, incar_text):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(_poscar(["Na", "Fe", "Lu", "O"]), encoding="utf-8")
        (d / "POTCAR").write_text(_potcar(["Na", "Fe", "Lu", "O"]), encoding="utf-8")
        (d / "INCAR").write_text(incar_text, encoding="utf-8")
        return d

    BASE = (
        "ISPIN = 2\nLDAU = .TRUE.\nLDAUTYPE = 2\n"
        "LDAUJ = 0 0 0 0\nLMAXMIX = 6\nLASPH = .TRUE.\nMAGMOM = 1*0.0 1*4.0 1*0.0 1*0\n"
    )

    def test_f_without_u_allowed(self):
        # Lu 不加 U（LDAUU=0，LDAUL=-1）是合法的；只有 Fe 有 U
        d = self._dir(self.BASE + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 0 0\n")
        issues = checkinp.check_dir(d)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])

    def test_f_with_wrong_ldaul_fatal(self):
        d = self._dir(self.BASE + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 6.0 0\n")
        issues = checkinp.check_dir(d)
        self.assertTrue(any(lv == "fatal" and "f 元素" in m for lv, m in issues))

    def test_f_with_ldaul_3_ok(self):
        d = self._dir(self.BASE + "LDAUL = -1 2 3 -1\nLDAUU = 0 4.5 6.0 0\n")
        issues = checkinp.check_dir(d)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])

    def test_ldau_false_skips_f_ldaul_check(self):
        d = self._dir(self.BASE.replace("LDAU = .TRUE.", "LDAU = .FALSE.")
                      + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 6.0 0\n")
        issues = checkinp.check_dir(d)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])

    def test_f_lmaxmix_missing_fatal(self):
        d = self._dir(self.BASE.replace("LMAXMIX = 6\n", "LMAXMIX = 4\n")
                      + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 0 0\n")
        issues = checkinp.check_dir(d)
        self.assertTrue(any(lv == "fatal" and "LMAXMIX" in m and "ZHEGV" in m
                            for lv, m in issues))
        self.assertTrue(any(lv == "fatal" and "LMAXMIX" in m for lv, m in issues))

    def test_f_lasph_warning(self):
        d = self._dir(self.BASE.replace("LASPH = .TRUE.\n", "")
                      + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 0 0\n")
        issues = checkinp.check_dir(d)
        self.assertTrue(any(lv == "warn" and "LASPH" in m for lv, m in issues))
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [])

    def test_f_lmaxmix_6_with_description_no_fatal(self):
        # VASPFLOW 生成的 INCAR 会写成 "LMAXMIX = 6 (Mixing cut-off, ...)"；
        # 自检不能把括号说明当作数值，否则会把 6 误读成 4 并误报致命。
        d = self._dir(
            self.BASE.replace(
                "LMAXMIX = 6\n",
                "LMAXMIX = 6 (Mixing cut-off, 4-d, 6-f)\n")
            + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 0 0\n")
        issues = checkinp.check_dir(d)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [],
                         f"LMAXMIX = 6 带说明时不应判致命: {issues}")

    def test_f_lmaxmix_4_with_description_fatal(self):
        d = self._dir(
            self.BASE.replace(
                "LMAXMIX = 6\n",
                "LMAXMIX = 4 (For d elements)\n")
            + "LDAUL = -1 2 -1 -1\nLDAUU = 0 4.5 0 0\n")
        issues = checkinp.check_dir(d)
        self.assertTrue(any(lv == "fatal" and "LMAXMIX = 4" in m
                            for lv, m in issues))


class TestSymFBlock(unittest.TestCase):
    def test_sym_child_incar_lu(self):
        from opt.sym import _inherit_incar_child
        d = pathlib.Path(tempfile.mkdtemp())
        # 母版：Na Fe O（Fe 有 U）；派生：Na Lu O（Lu 默认不加 U）
        (d / "POSCAR").write_text(_poscar(["Na", "Fe", "O"]), encoding="utf-8")
        (d / "INCAR").write_text(
            "ISPIN = 2\nLDAU = .TRUE.\nLDAUTYPE = 2\nLDAUJ = 0 0 0\n"
            "LDAUL = -1 2 -1\nLDAUU = 0 4.5 0\n"
            "MAGMOM = 1*0.0 1*4.0 1*0\nLMAXMIX = 4\nENCUT = 520\n",
            encoding="utf-8")
        child = d / "child"
        child.mkdir()
        (child / "POSCAR").write_text(_poscar(["Na", "Lu", "O"]), encoding="utf-8")
        (child / "POTCAR").write_text(_potcar(["Na", "Lu", "O"]), encoding="utf-8")
        _inherit_incar_child(d, d / "INCAR", child, d / "POSCAR",
                             "2", ["0", "4.5", "0"], "0.1", "0.4", "测试")
        txt = (child / "INCAR").read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^\s*LMAXMIX\s*=\s*6\b")
        self.assertRegex(txt, r"(?m)^\s*ISPIN\s*=\s*2\b")
        issues = checkinp.check_dir(child)
        self.assertEqual([m for lv, m in issues if lv == "fatal"], [],
                         f"派生 INCAR 仍有致命自检错误: {issues}")


class TestOrbitalsFBlock(unittest.TestCase):
    def test_pdos_f_orbital_columns(self):
        from esc.pdos_common import find_orbital_cols
        cols = ["Energy",
                "up(Lu_1_fz3)", "dw(Lu_1_fz3)",
                "up(Lu_1_fxz2)", "dw(Lu_1_fxz2)",
                "up(Lu_1_dz2)", "dw(Lu_1_dz2)",
                "up(Lu_1_fz(x2-y2))", "dw(Lu_1_fz(x2-y2))"]
        self.assertEqual(find_orbital_cols(cols, 1, "fz3"), (1, 2))
        self.assertEqual(find_orbital_cols(cols, 1, "fxz2"), (3, 4))
        # dz2 不能误命中 fxz2（旧实现按子串 'z2' 会命中 fxz2）
        self.assertEqual(find_orbital_cols(cols, 1, "dz2"), (5, 6))
        self.assertEqual(find_orbital_cols(cols, 1, "fz(x2-y2)"), (7, 8))

    def test_dos_wannier_orbital_map_f(self):
        from esc.dos import ORBITAL_NUM_MAP
        self.assertEqual(ORBITAL_NUM_MAP.get("f"), 7)
        self.assertEqual(sum(ORBITAL_NUM_MAP.get(o, 0) for o in
                             ("fz3", "fxz2", "fyz2", "fz(x2-y2)",
                              "fxyz", "fx(x2-3y2)", "fy(3x2-y2)")), 7)

    def test_cohp_presets_f(self):
        from esc.cohp.workflow import LobsterinGenerator
        self.assertIn("4f", LobsterinGenerator.ORBITAL_PRESETS["Lu"])
        self.assertIn("5f", LobsterinGenerator.ORBITAL_PRESETS["U"])


class TestUAdvice(unittest.TestCase):
    def setUp(self):
        core._F_BLOCK_ADVICE_SEEN.clear()

    def test_advice_lines(self):
        lines = core.f_block_u_advice_lines(
            ["Na", "Fe", "Ce", "Eu", "Lu", "U", "O"],
            current_u={"Ce": 4.5, "Eu": 0.0, "Lu": 0.0, "U": 4.0},
            context_name="测试")
        txt = "\n".join(lines)
        self.assertIn("检测到 f 区元素（测试）", txt)
        self.assertIn("Lu:", txt)
        self.assertIn("通常不需要加 U", txt)
        self.assertIn("当前采用值=0（不加 U）", txt)
        self.assertIn("Ce:", txt)
        self.assertIn("Eu:", txt)
        self.assertIn("当前采用值=0（不加 U）", txt)
        self.assertIn("U:", txt)
        self.assertIn("建议 Ueff", txt)
        self.assertNotIn("Fe:", txt)
        self.assertIn("LMAXMIX=6", txt)
        self.assertEqual(core.f_block_u_advice_lines(["Fe", "O"]), [])

    def test_setup_magmom_prints_advice(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            core.setup_magmom_and_u(
                ["Fe", "Lu", "O"], [1, 1, 1], True,
                u_dict={"Fe": 4.5, "Lu": 0.0}, context_name="SYM")
        out = buf.getvalue()
        self.assertIn("检测到 f 区元素（SYM）", out)
        self.assertIn("Lu:", out)
        self.assertIn("通常不需要加 U", out)

    def test_smart_modify_prints_advice_once(self):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(_poscar(["Lu", "O"]), encoding="utf-8")
        (d / "INCAR").write_text("ENCUT = 520\n", encoding="utf-8")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            core.smart_modify_incar(d / "INCAR", {"ENCUT": 520})
            core.smart_modify_incar(d / "INCAR", {"ENCUT": 530})
        self.assertEqual(buf.getvalue().count("检测到 f 区元素"), 1)
        self.assertIn("Lu:", buf.getvalue())


class _TTY:
    def isatty(self):
        return True


class TestLrealPrompt(unittest.TestCase):
    def setUp(self):
        self._old_flag = core.F_BLOCK_LREAL_PROMPT_ENABLED
        self._old_asked = core._F_BLOCK_LREAL_ASKED
        self._old_ans = core._F_BLOCK_LREAL_ANSWER
        core.F_BLOCK_LREAL_PROMPT_ENABLED = True
        core._F_BLOCK_LREAL_ASKED = False
        core._F_BLOCK_LREAL_ANSWER = False
        core._F_BLOCK_ADVICE_SEEN.clear()

    def tearDown(self):
        core.F_BLOCK_LREAL_PROMPT_ENABLED = self._old_flag
        core._F_BLOCK_LREAL_ASKED = self._old_asked
        core._F_BLOCK_LREAL_ANSWER = self._old_ans

    def _incar(self, text="LREAL = Auto\nENCUT = 520\n"):
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(_poscar(["Lu", "O"]), encoding="utf-8")
        (d / "INCAR").write_text(text, encoding="utf-8")
        return d, d / "INCAR"

    def test_prompt_yes_sets_lreal_false(self):
        from unittest.mock import patch
        _d, incar = self._incar()
        with patch("builtins.input", return_value="y") as inp, \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()) as buf:
            core.smart_modify_incar(incar, {"ENCUT": 520})
        txt = incar.read_text(encoding="utf-8")
        self.assertRegex(txt, r"(?m)^\s*LREAL\s*=\s*\.FALSE\.")
        self.assertTrue(inp.called)
        prompt = inp.call_args[0][0]
        self.assertIn("LREAL", prompt)
        self.assertIn("Lu", prompt)
        self.assertIn("已设置 LREAL = .FALSE.", buf.getvalue())

    def test_prompt_lists_only_f_elements_and_is_multiline(self):
        from unittest.mock import patch
        d = pathlib.Path(tempfile.mkdtemp())
        (d / "POSCAR").write_text(
            _poscar(["Na", "Fe", "Lu", "P", "O"]), encoding="utf-8")
        (d / "INCAR").write_text("LREAL = Auto\nENCUT = 520\n",
                                 encoding="utf-8")
        with patch("builtins.input", return_value="y") as inp, \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(d / "INCAR", {"ENCUT": 520})
        prompt = inp.call_args[0][0]
        self.assertGreaterEqual(prompt.count("\n"), 2,
                                f"提示应换行而不是挤成一行: {prompt!r}")
        self.assertIn("检测到 f 区元素：Lu", prompt)
        self.assertNotIn("Na", prompt)
        self.assertNotIn("Fe", prompt)
        self.assertRegex(prompt, r"检测到 f 区元素：[^\n]*Lu\n")
        self.assertNotIn(", ", prompt.split("\n", 1)[0])

    def test_prompt_no_keeps_auto(self):
        from unittest.mock import patch
        _d, incar = self._incar()
        with patch("builtins.input", return_value="n"), \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertRegex(incar.read_text(encoding="utf-8"), r"(?m)^\s*LREAL\s*=\s*Auto")

    def test_already_false_does_not_ask(self):
        from unittest.mock import patch
        _d, incar = self._incar("LREAL = .FALSE.\nENCUT = 520\n")
        with patch("builtins.input", side_effect=AssertionError("不应询问")), \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertRegex(incar.read_text(encoding="utf-8"), r"(?m)^\s*LREAL\s*=\s*\.FALSE\.")

    def test_non_interactive_does_not_change(self):
        from unittest.mock import patch
        _d, incar = self._incar()
        with patch("builtins.input", side_effect=AssertionError("不应询问")), \
                patch("sys.stdin", io.StringIO("")), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertRegex(incar.read_text(encoding="utf-8"), r"(?m)^\s*LREAL\s*=\s*Auto")

    def test_answer_reused_once(self):
        from unittest.mock import patch
        _d, incar1 = self._incar()
        d2 = pathlib.Path(tempfile.mkdtemp())
        (d2 / "POSCAR").write_text(_poscar(["Lu", "O"]), encoding="utf-8")
        (d2 / "INCAR").write_text("LREAL = Auto\nENCUT = 520\n", encoding="utf-8")
        with patch("builtins.input", return_value="y"), \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(incar1, {"ENCUT": 520})
        with patch("builtins.input", side_effect=AssertionError("不应再次询问")), \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(d2 / "INCAR", {"ENCUT": 520})
        self.assertRegex((d2 / "INCAR").read_text(encoding="utf-8"), r"(?m)^\s*LREAL\s*=\s*\.FALSE\.")

    def test_library_default_no_prompt(self):
        from unittest.mock import patch
        core.F_BLOCK_LREAL_PROMPT_ENABLED = False
        _d, incar = self._incar()
        with patch("builtins.input", side_effect=AssertionError("库调用不应询问")), \
                patch("sys.stdin", _TTY()), contextlib.redirect_stdout(io.StringIO()):
            core.smart_modify_incar(incar, {"ENCUT": 520})
        self.assertRegex(incar.read_text(encoding="utf-8"), r"(?m)^\s*LREAL\s*=\s*Auto")


if __name__ == "__main__":
    unittest.main()
