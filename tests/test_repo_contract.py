# -*- coding: utf-8 -*-
"""公开约定：路由表与 docs/help.md 一致；`help` 输出包含一级命令。"""

import io
import contextlib
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _route_names():
    src = (ROOT / "vaspflow.py").read_text(encoding="utf-8")
    names = set()
    for m in re.finditer(r"cmd\s+in\s*\[([^\]]+)\]", src):
        names |= set(re.findall(r"'([^']+)'", m.group(1)))
    for m in re.finditer(r"cmd\s*==\s*'([^']+)'", src):
        names.add(m.group(1))
    return names


class TestRepoContract(unittest.TestCase):
    def test_routes_documented(self):
        aliases = {"check_cpu", "check_gpu", "check_slurm", "checkinp", "cpucheck",
                   "gpucheck", "slurmcheck", "util", "-h", "--help", "help",
                   "-v", "--version"}
        help_md = (ROOT / "docs" / "help.md").read_text(encoding="utf-8")
        missing = sorted(c for c in _route_names() if c not in help_md and c not in aliases)
        self.assertEqual(missing, [], f"路由命令未写入 docs/help.md: {missing}")

    def test_help_output_lists_primary_commands(self):
        import help as help_mod
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            help_mod.show_help()
        out = buf.getvalue()
        for cmd in ("cpu", "gpu", "opt", "esc", "neb", "cohp", "cdd",
                    "pack", "check", "status", "defect", "sym", "version"):
            self.assertIn(cmd, out, f"help 输出缺少命令 {cmd}")


if __name__ == "__main__":
    unittest.main()
