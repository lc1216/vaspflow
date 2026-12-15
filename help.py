# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path


BANNER_LINES = [' ************************************************************************************************************', ' ██╗   ██╗  █████╗  ███████╗ ██████╗  ███████╗ ██╗       ██████╗  ██╗    ██╗        v.2026.10                ', ' ██║   ██║ ██╔══██╗ ██╔════╝ ██╔══██╗ ██╔════╝ ██║      ██╔═══██╗ ██║    ██║        Copyright (c) 2026 lc1216', ' ██║   ██║ ███████║ ███████╗ ██████╔╝ █████╗   ██║      ██║   ██║ ██║ █╗ ██║        VASPFLOW Developer Team  ', ' ╚██╗ ██╔╝ ██╔══██║ ╚════██║ ██╔═══╝  ██╔══╝   ██║      ██║   ██║ ██║███╗██║                                 ', '  ╚████╔╝  ██║  ██║ ███████║ ██║      ██║      ███████╗ ╚██████╔╝ ╚███╔███╔╝                                 ', '   ╚═══╝   ╚═╝  ╚═╝ ╚══════╝ ╚═╝      ╚═╝      ╚══════╝  ╚═════╝   ╚══╝╚══╝                                  ', ' ************************************************************************************************************']

# 终端 ANSI 极光冷蓝风格色盘
C_RESET = "\033[0m"
C_BOLD = "\033[1m"
C_CYAN = "\033[36m"
C_BLUE = "\033[34m"
C_GREEN = "\033[32m"
C_YELLOW = "\033[33m"
C_DIM = "\033[2m"


def banner_text():
    """终端顶部的 ASCII 横幅（VASPFLOW 字标 + 版本/版权），绿色加粗。"""
    return "\n".join(f"{C_BOLD}{C_GREEN}{line}{C_RESET}" for line in BANNER_LINES)


def _split_bullet(content):
    """把 `cmd : desc` 拆成 (cmd_md, desc_md)；找不到反引号外的冒号返回 (content, None)。"""
    in_tick = False
    for i, ch in enumerate(content):
        if ch == "`":
            in_tick = not in_tick
        elif ch == ":" and not in_tick:
            return content[:i].rstrip(), content[i + 1:].strip()
    return content, None


def _plain(md):
    return md.replace("`", "")


def _color_spans(text, color):
    return re.sub(r"`(.*?)`", lambda m: f"{C_BOLD}{color}{m.group(1)}{C_RESET}", text)


def _render_command(cmd_md):
    """命令部分上色：首 token（指令名）绿色加粗，其余（子命令/参数/别名）黄色加粗。

    返回 (带色文本, 纯文本宽度用于冒号对齐)。
    """
    plain = _plain(cmd_md).strip()
    tokens = plain.split()
    if not tokens:
        return plain, plain
    first = tokens[0]
    rest = plain[len(first):]
    out = f"{C_BOLD}{C_GREEN}{first}{C_RESET}"
    if rest.strip():
        out += f"{C_BOLD}{C_YELLOW}{rest}{C_RESET}"
    return out, plain


def render_markdown_to_terminal(md_text: str) -> str:
    """将 Markdown 语法转换为轻量 ANSI 彩色控制台文本。

    * `* 条目`：把冒号前的命令部分按「指令名 / 参数」分色，并把同一节内所有条目的冒号对齐；
    * 行内代码（反引号）在说明文字里用青色，在命令里按角色用绿/黄。
    """
    lines = md_text.splitlines()

    # 第一遍：解析每个 * 条目，并按节（## 或 >）统计命令部分的最大宽度
    parsed = [None] * len(lines)
    widths = {}
    sections = {}
    cur_section, cur_max = [], 0
    for idx, line in enumerate(lines):
        if line.startswith("## ") or line.startswith("> "):
            for j in cur_section:
                sections[j] = cur_max
            cur_section, cur_max = [], 0
            continue
        if line.startswith("* "):
            cmd, desc = _split_bullet(line[2:].strip())
            parsed[idx] = (cmd, desc)
            if desc is not None:
                w = len(_plain(cmd))
                widths[idx] = w
                cur_max = max(cur_max, w)
            cur_section.append(idx)
    for j in cur_section:
        sections[j] = cur_max

    rendered_lines = []
    for idx, line in enumerate(lines):
        # 一级标题 (# )
        if line.startswith("# "):
            title = line[2:].strip()
            rendered_lines.append(f"\n{C_BOLD}{C_CYAN}{'=' * 85}{C_RESET}")
            rendered_lines.append(f"{C_BOLD}{C_CYAN}  🚀 {title}{C_RESET}")
            rendered_lines.append(f"{C_BOLD}{C_CYAN}{'=' * 85}{C_RESET}")
            continue

        # 二级标题 (## )
        if line.startswith("## "):
            section = line[3:].strip()
            rendered_lines.append(f"\n{C_BOLD}{C_BLUE}【{section}】{C_RESET}")
            continue

        # 引用说明 (> )
        if line.startswith("> "):
            desc = line[2:].strip()
            rendered_lines.append(f"  {C_DIM}{_color_spans(desc, C_CYAN)}{C_RESET}")
            continue

        # 分割线 (---)
        if line.strip() == "---":
            rendered_lines.append(f"{C_DIM}{'-' * 85}{C_RESET}")
            continue

        # 列表条目 (* `cmd` : desc)
        if line.startswith("* ") and parsed[idx] is not None:
            cmd, desc = parsed[idx]
            cmd_colored, cmd_plain = _render_command(cmd)
            if desc is None:
                rendered_lines.append(f"  {C_BOLD}{C_CYAN}•{C_RESET} {cmd_colored}")
                continue
            pad = max(0, sections.get(idx, widths.get(idx, 0)) - len(cmd_plain))
            desc_colored = _color_spans(desc, C_CYAN)
            rendered_lines.append(f"  {C_BOLD}{C_CYAN}•{C_RESET} {cmd_colored}"
                                  f"{' ' * pad} {C_DIM}:{C_RESET} {desc_colored}")
            continue

        normal_line = _color_spans(line, C_CYAN)
        rendered_lines.append(normal_line)

    return "\n".join(rendered_lines) + "\n"


def show_help():
    """自动优先读取 docs/help.md，兼容同级 help.md"""
    base_dir = Path(__file__).resolve().parent
    
    # 优先在 docs/ 目录下查找，若无则查找当前目录
    md_file = base_dir / "docs" / "help.md"
    if not md_file.exists():
        md_file = base_dir / "help.md"

    if not md_file.exists():
        print(f"[-] 错误: 未能在 {base_dir}/docs/help.md 找到帮助手册！")
        return

    with open(md_file, "r", encoding="utf-8") as f:
        raw_md = f.read()

    rendered = banner_text() + "\n\n" + render_markdown_to_terminal(raw_md)

    is_interactive = sys.stdout.isatty()
    term_height = shutil.get_terminal_size((80, 24)).lines
    total_lines = rendered.count("\n")

    # 超出屏幕高度时自动唤醒 less 分页器平滑滚动，按 q 退出
    if is_interactive and total_lines > term_height and shutil.which("less"):
        try:
            proc = subprocess.Popen(["less", "-RFX"], stdin=subprocess.PIPE, text=True)
            proc.communicate(input=rendered)
            return
        except Exception:
            pass

    print(rendered)


if __name__ == "__main__":
    show_help()