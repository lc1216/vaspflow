# -*- coding: utf-8 -*-
"""Level 2 帮助层 —— 命令字典与渲染。

命令清单写在 ``docs/help.md``（**文档与代码分离**）：改命令只改 Markdown。
本模块只负责把 Markdown 渲染成终端友好的文本，并在内容超屏时按需分页。

⚠️ 代码与帮助文档**没有自动校验**——所以离线回归脚本 ``samples/run_samples.py``
里加了一条断言：路由表里的每个主命令都必须能在 ``docs/help.md`` 里找到。
"""

from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
CANDIDATES = (HERE / "docs" / "help.md", HERE / "help.md")

_COLORS = {
    "reset": "\033[0m",
    "title": "\033[1;36m",
    "section": "\033[1;33m",
    "dim": "\033[2m",
    "code": "\033[1;32m",
    "bullet": "\033[36m",
}


def _use_color():
    if os.environ.get("NO_COLOR"):
        return False
    return sys.stdout.isatty()


def _stdout_encoding():
    return getattr(sys.stdout, "encoding", None) or "utf-8"


def _can_encode(text):
    """Windows 默认 GBK 控制台编不出 ``•`` 之类的装饰字符——那就退回 ASCII 画法。"""
    try:
        text.encode(_stdout_encoding())
        return True
    except (UnicodeEncodeError, LookupError):
        return False


def render_markdown_to_terminal(md_text, color=None):
    """极简 Markdown → 终端渲染（``#`` 框线标题 / ``##`` 小节 / ``>`` 说明 / ``*`` 列表 / 反引号加粗绿）。"""
    use_color = _use_color() if color is None else color
    c = _COLORS if use_color else {k: "" for k in _COLORS}
    bar_char = "═" if _can_encode("═") else "="
    bullet = "•" if _can_encode("•") else "-"
    arrow = "▸" if _can_encode("▸") else ">"
    out = []
    for raw in md_text.splitlines():
        line = raw.rstrip()
        if line.startswith("```"):
            continue  # 围栏行不打印（内容原样保留），免得终端里出现裸反引号
        if line.startswith("# "):
            text = line[2:].strip()
            bar = bar_char * max(8, min(72, len(text) + 12))
            out.append("")
            out.append(f"{c['title']}{bar}{c['reset']}")
            out.append(f"{c['title']}  {text}{c['reset']}")
            out.append(f"{c['title']}{bar}{c['reset']}")
        elif line.startswith("## "):
            out.append("")
            out.append(f"{c['section']}【{line[3:].strip()}】{c['reset']}")
        elif line.startswith("### "):
            out.append(f"{c['section']}  {arrow} {line[4:].strip()}{c['reset']}")
        elif line.startswith(">"):
            out.append(f"{c['dim']}  {line.lstrip('> ').strip()}{c['reset']}")
        elif re.match(r"^\s*[*+-] ", line):
            out.append(f"{c['bullet']}  {bullet} {c['reset']}{line.strip()[2:]}")
        else:
            out.append(line)
    text = "\n".join(out)
    if use_color:
        text = re.sub(r"`([^`]+)`", lambda m: f"{c['code']}{m.group(1)}{c['reset']}", text)
    else:
        text = re.sub(r"`([^`]+)`", r"\1", text)
    return text


def help_path():
    for cand in CANDIDATES:
        if cand.exists():
            return cand
    return None


def read_help_md():
    p = help_path()
    if p is None:
        return "# cp2kflow\n\n> 找不到 docs/help.md"
    return p.read_text(encoding="utf-8")


def show_help(use_pager=True):
    """打印帮助；内容超过终端高度且 ``less`` 可用时自动分页。"""
    text = render_markdown_to_terminal(read_help_md())
    # Windows GBK 控制台兜底：编不出的字符替换掉，而不是抛 UnicodeEncodeError
    if hasattr(sys.stdout, "reconfigure"):
        try:
            sys.stdout.reconfigure(errors="replace")
        except (OSError, ValueError):
            pass
    height = shutil.get_terminal_size((100, 40)).lines
    pager = shutil.which("less") if use_pager else None
    if pager and sys.stdout.isatty() and text.count("\n") + 2 > height:
        try:
            subprocess.run([pager, "-RFX"], input=text, text=True, check=False)
            return
        except OSError:
            pass
    print(text)


def command_names(md_text=None):
    """从帮助文档里抽出命令名（供路由一致性自检使用）。"""
    text = read_help_md() if md_text is None else md_text
    names = []
    for line in text.splitlines():
        m = re.match(r"^\s*[*+-]\s+`?([a-z][a-z0-9_-]*)", line)
        if m:
            names.append(m.group(1))
    return names
