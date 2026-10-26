# -*- coding: utf-8 -*-
"""CP2KFLOW 帮助系统（对应 vaspflow-ui 的 help.py，逐函数照搬语义）。

命令清单写在 docs/help.md（文档与代码分离），本模块只负责渲染与分页。
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_CYAN = "\033[36m"
C_BLUE = "\033[34m"
C_GREEN = "\033[32m"
C_DIM = "\033[2m"


def render_markdown_to_terminal(md_text: str) -> str:
    """Markdown -> 轻量 ANSI 彩色控制台文本。"""
    rendered_lines = []
    for line in md_text.splitlines():
        if line.startswith("# "):
            title = line[2:].strip()
            rendered_lines.append(f"\n{C_BOLD}{C_CYAN}{'=' * 85}{C_RESET}")
            rendered_lines.append(f"{C_BOLD}{C_CYAN}  🧪 {title}{C_RESET}")
            rendered_lines.append(f"{C_BOLD}{C_CYAN}{'=' * 85}{C_RESET}")
            continue
        if line.startswith("## "):
            rendered_lines.append(f"\n{C_BOLD}{C_BLUE}【{line[3:].strip()}】{C_RESET}")
            continue
        if line.startswith("> "):
            rendered_lines.append(f"  {C_DIM}{line[2:].strip()}{C_RESET}")
            continue
        if line.strip() == "---":
            rendered_lines.append(f"{C_DIM}{'-' * 85}{C_RESET}")
            continue
        if line.startswith("* "):
            content = re.sub(r"`(.*?)`", rf"{C_BOLD}{C_GREEN}\1{C_RESET}", line[2:].strip())
            rendered_lines.append(f"  • {content}")
            continue
        rendered_lines.append(re.sub(r"`(.*?)`", rf"{C_BOLD}{C_GREEN}\1{C_RESET}", line))
    return "\n".join(rendered_lines) + "\n"


def show_help():
    """优先读 docs/help.md，回退同级 help.md；超屏时用 less 分页。"""
    base_dir = Path(__file__).resolve().parent
    md_file = base_dir / "docs" / "help.md"
    if not md_file.exists():
        md_file = base_dir / "help.md"
    if not md_file.exists():
        print(f"[-] 错误: 未能在 {base_dir}/docs/help.md 找到帮助手册！")
        return

    rendered = render_markdown_to_terminal(md_file.read_text(encoding="utf-8"))
    is_interactive = sys.stdout.isatty()
    term_height = shutil.get_terminal_size((80, 24)).lines
    if is_interactive and rendered.count("\n") > term_height and shutil.which("less"):
        try:
            proc = subprocess.Popen(["less", "-RFX"], stdin=subprocess.PIPE, text=True)
            proc.communicate(input=rendered)
            return
        except Exception:
            pass
    print(rendered)


if __name__ == "__main__":
    show_help()
