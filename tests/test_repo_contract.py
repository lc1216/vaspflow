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

    def test_help_sections_unique(self):
        """文档不能出现重复的 ## 标题（真实踩过：help 输出章节重复）。"""
        from collections import Counter
        md = (ROOT / "docs" / "help.md").read_text(encoding="utf-8")
        heads = [l.strip() for l in md.splitlines() if l.startswith("## ")]
        dup = [k for k, v in Counter(heads).items() if v > 1]
        self.assertEqual(dup, [], f"docs/help.md 有重复章节: {dup}")
        bullets = [l.strip() for l in md.splitlines() if l.strip().startswith("* ")]
        dup_b = [k for k, v in Counter(bullets).items() if v > 1]
        self.assertEqual(dup_b, [], f"docs/help.md 有重复条目: {dup_b[:3]}")

    def test_check_is_own_module(self):
        md = (ROOT / "docs" / "help.md").read_text(encoding="utf-8")
        self.assertIn("## ✅ CHECK 模块", md)
        # 从 CHECK 标题到下一个 ## 之间应包含四个 check 命令
        block = md.split("## ✅ CHECK 模块", 1)[1].split("\n## ", 1)[0]
        for k in ("check gpu", "check cpu", "check slurm", "check [dir...]"):
            self.assertIn(k, block)

    def test_help_has_banner(self):
        import help as help_mod
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            help_mod.show_help()
        out = buf.getvalue()
        self.assertIn("VASPFLOW Developer Team", out)
        self.assertIn("Copyright (c) 2026", out)
        self.assertIn("██╗", out)

    def test_help_command_colors_and_alignment(self):
        import help as help_mod
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            help_mod.show_help()
        out = buf.getvalue()
        # 指令名绿色加粗、参数青色加粗
        self.assertIn("\x1b[1m\x1b[32mcheck\x1b[0m", out)
        self.assertIn("\x1b[1m\x1b[36m gpu", out)
        # 同一节内冒号列对齐
        plain = re.sub(r"\x1b\[[0-9;]*m", "", out)
        block = plain.split("【✅ CHECK", 1)[1].split("【", 1)[0]
        cols = {l.index(" : ") for l in block.splitlines()
                if l.strip().startswith("•") and " : " in l}
        self.assertEqual(len(cols), 1, f"CHECK 节冒号未对齐: {cols}")

    def test_all_colons_aligned_globally(self):
        import help as help_mod
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            help_mod.show_help()
        plain = re.sub(r"\x1b\[[0-9;]*m", "", buf.getvalue())
        cols = {l.index(" : ") for l in plain.splitlines()
                if l.strip().startswith("•") and " : " in l}
        self.assertEqual(len(cols), 1, f"全篇冒号未对齐: {sorted(cols)}")

    def test_no_chinese_placeholders(self):
        md = (ROOT / "docs" / "help.md").read_text(encoding="utf-8")
        bad = [m for m in re.findall(r"[<\[][^>\]]+[>\]]", md) if re.search(r"[\u4e00-\u9fff]", m)]
        self.assertEqual(bad, [], f"help.md 仍有中文占位符: {sorted(set(bad))}")


if __name__ == "__main__":
    unittest.main()
