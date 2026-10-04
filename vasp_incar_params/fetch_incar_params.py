#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_incar_params.py
=====================

从 VASP Wiki 的 ``Category:INCAR_tag`` 抓取 *全部* INCAR 标签（INCAR tag / 参数）
页面，整理成结构化数据集，输出到本脚本所在目录。

数据来源
--------
* 分类成员列表：
  https://vasp.at/wiki/api.php?action=query&list=categorymembers&cmtitle=Category:INCAR_tag
* 每页原始 wikitext：
  https://vasp.at/wiki/api.php?action=query&prop=revisions&rvprop=content&rvslots=main
* 参数正文（HTML，仅用于渲染成 Markdown）：
  https://vasp.at/wiki/api.php?action=parse&page=<TAG>&prop=text

产物
----
::

    vasp_incar_params/
    ├── incar_params.json     # 全量结构化数据（614 个参数，含正文）
    ├── incar_params.csv      # 扁平索引（name/type/default/description/...）
    ├── INCAR_TAGS.md         # 全参数速查总表
    ├── README.md             # 数据集说明
    ├── tags/<NAME>.md        # 每个参数一份 Markdown 文档
    └── fetch_incar_params.py # 本脚本

用法
----
::

    python fetch_incar_params.py                # 增量抓取（已存在的正文不重复下载）
    python fetch_incar_params.py --refresh      # 忽略缓存，全部重新抓取
    python fetch_incar_params.py --index-only   # 只用本地缓存重建索引/文档

依赖：仅 Python 3.8+ 标准库（urllib / json / re / html）。
原始内容版权归 VASP Wiki 所有（GNU FDL 1.2），本数据集仅作本地检索/开发用途。
"""

from __future__ import annotations

import argparse
import csv
import html as html_mod
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

# --------------------------------------------------------------------------- #
# 基本配置
# --------------------------------------------------------------------------- #

API = "https://vasp.at/wiki/api.php"
ARTICLE = "https://vasp.at/wiki/"
CATEGORY = "Category:INCAR_tag"
UA = "vaspflow-incar-indexer/1.0 (local documentation index; stdlib urllib)"

HERE = Path(__file__).resolve().parent
TAG_DIR = HERE / "tags"
CACHE_DIR = HERE / ".cache"          # wikitext / html 原始缓存
JSON_OUT = HERE / "incar_params.json"
CSV_OUT = HERE / "incar_params.csv"
INDEX_OUT = HERE / "INCAR_TAGS.md"
COMMON_OUT = HERE / "COMMON_TAGS.md"
COMMON_JSON_OUT = HERE / "common_tags.json"

# 用来统计"使用频率"的官方页面分类：教程 / 操作指南 / 计算设置
USAGE_CATEGORIES = ["Category:Tutorials", "Category:Howto", "Category:Calculation setup"]
CORE_THRESHOLD = 4                   # 出现次数 >= 该值算核心标签
EXTENDED_THRESHOLD = 1               # 出现次数 >= 该值算扩展标签

TITLE_BATCH = 40          # 每次 revisions 请求取多少页 wikitext
SLEEP = 0.4               # 请求间隔（秒），对维基保持礼貌
MAX_RETRY = 4

# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #


def _get(url: str, tries: int = MAX_RETRY) -> str:
    last = None
    for attempt in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=90) as resp:
                return resp.read().decode("utf-8", "replace")
        except Exception as exc:  # noqa: BLE001 - 网络抖动统一重试
            last = exc
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"请求失败：{url}\n{last}")


def api(**params) -> dict:
    params.setdefault("format", "json")
    params.setdefault("formatversion", "2")
    data = json.loads(_get(API + "?" + urllib.parse.urlencode(params)))
    if "error" in data:
        raise RuntimeError(f"API error {data['error'].get('code')}: {data['error'].get('info')}")
    return data


# --------------------------------------------------------------------------- #
# 分类枚举
# --------------------------------------------------------------------------- #


def list_category_members() -> list[dict]:
    """返回 Category:INCAR_tag 下所有页面（name / pageid），自动翻页。

    注意：``Category:INCAR_tag`` 里混有少量非主命名空间页面（例如
    ``Construction:NMAXFOCKAE and LMAXFOCKAE``），这些页面受 Lockdown 扩展
    保护、无法读取，因此只取主命名空间（ns=0）。
    """
    return list_pages_in_category(CATEGORY)


def list_pages_in_category(category: str) -> list[dict]:
    """返回某个分类下的主命名空间页面，自动翻页。"""
    members, cont = [], None
    while True:
        q = {
            "action": "query",
            "list": "categorymembers",
            "cmtitle": category,
            "cmlimit": "500",
            "cmtype": "page",
            "cmnamespace": "0",
            "cmprop": "ids|title|sortkey",
        }
        if cont:
            q["cmcontinue"] = cont
        data = api(**q)
        members.extend(data["query"]["categorymembers"])
        cont = data.get("continue", {}).get("cmcontinue")
        if not cont:
            break
        time.sleep(SLEEP)
    return members


def fetch_wikitext(titles: list[str]) -> dict[str, str]:
    """批量取页面 wikitext；受保护页面会被单独跳过并记录。"""
    out: dict[str, str] = {}
    for i in range(0, len(titles), TITLE_BATCH):
        chunk = titles[i : i + TITLE_BATCH]
        try:
            data = api(
                action="query",
                prop="revisions",
                rvprop="content",
                rvslots="main",
                titles="|".join(chunk),
            )
            pages = data["query"]["pages"]
        except Exception as exc:  # noqa: BLE001 - 一个受保护页面会连带整批失败
            print(f"  [!] 批次 {i}-{i + len(chunk)} 失败（{exc}），逐页重试", flush=True)
            pages = []
            for title in chunk:
                try:
                    single = api(
                        action="query",
                        prop="revisions",
                        rvprop="content",
                        rvslots="main",
                        titles=title,
                    )
                    pages.extend(single["query"]["pages"])
                except Exception as inner:  # noqa: BLE001
                    print(f"  [!] 跳过 {title}：{inner}", flush=True)
                time.sleep(0.2)
        for page in pages:
            if "missing" in page or "invalid" in page:
                continue
            try:
                text = page["revisions"][0]["slots"]["main"]["content"]
            except (KeyError, IndexError):
                continue
            out[page["title"]] = text
        print(f"  [wikitext] {min(i + TITLE_BATCH, len(titles))}/{len(titles)}", flush=True)
        time.sleep(SLEEP)
    return out


def fetch_rendered(name: str) -> str:
    """取 MediaWiki 渲染后的正文 HTML（模板展开、公式、表格都在里面）。"""
    data = api(action="parse", page=name, prop="text", disablelimitreport=1)
    return data.get("parse", {}).get("text", "")


# --------------------------------------------------------------------------- #
# wikitext 小工具
# --------------------------------------------------------------------------- #


def find_balanced(text: str, start: int) -> tuple[str, int]:
    """在 text[start] == '{' 处解析一个 {{...}} 模板，返回 (内部内容, 结束下标+1)。"""
    assert text[start : start + 2] == "{{"
    i, depth = start + 2, 1
    while i < len(text):
        if text.startswith("{{", i):
            depth += 1
            i += 2
        elif text.startswith("}}", i):
            depth -= 1
            i += 2
            if depth == 0:
                return text[start + 2 : i - 2], i
        else:
            i += 1
    return text[start + 2 :], len(text)


def split_top_level(body: str, sep: str = "|") -> list[str]:
    """按顶层分隔符切分模板参数（忽略嵌套模板/链接内部的 sep）。"""
    parts, buf = [], []
    i, depth_t, depth_l = 0, 0, 0
    while i < len(body):
        two = body[i : i + 2]
        if two == "{{":
            depth_t += 1
            buf.append(two)
            i += 2
            continue
        if two == "}}":
            depth_t -= 1
            buf.append(two)
            i += 2
            continue
        if two == "[[":
            depth_l += 1
            buf.append(two)
            i += 2
            continue
        if two == "]]":
            depth_l -= 1
            buf.append(two)
            i += 2
            continue
        ch = body[i]
        if ch == sep and depth_t == 0 and depth_l == 0:
            parts.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    parts.append("".join(buf))
    return parts


def first_template(text: str, name: str) -> str | None:
    """取出第一个 ``{{name|...}}`` 的完整内部内容（不含最外层花括号）。"""
    m = re.search(r"\{\{\s*" + re.escape(name) + r"\s*(\||\}\})", text)
    if not m:
        return None
    body, _ = find_balanced(text, m.start())
    return body


def strip_templates(text: str) -> str:
    """删除所有 {{...}} 模板（用于从标签中还原纯文本）。"""
    out, i = [], 0
    while i < len(text):
        if text.startswith("{{", i):
            _, i = find_balanced(text, i)
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def strip_wiki_markup(text: str) -> str:
    """把一小段 wikitext 拍平成纯文本（用于 type / default / description 字段）。"""
    text = strip_templates(text)
    text = re.sub(r"<ref[^>]*>.*?</ref>", "", text, flags=re.S)
    text = re.sub(r"<ref[^>]*/>", "", text)
    # 行内公式转成 $...$，避免把 LaTeX 源码原样塞进字段
    text = re.sub(
        r"<math[^>]*>(.*?)</math>",
        lambda m: "$" + re.sub(r"^\\displaystyle\s*", "", html_mod.unescape(m.group(1)).strip()) + "$",
        text,
        flags=re.S | re.I,
    )
    # 行内 HTML：上下标转成可读文本，代码/粗体保留内容
    text = re.sub(r"<(sub|sup)[^>]*>(.*?)</\1>", lambda m: ("_" if m.group(1).lower() == "sub" else "^") + "{" + m.group(2).strip() + "}", text, flags=re.S | re.I)
    text = re.sub(r"<(code|b|strong|i|em|kbd|samp|tt|span)[^>]*>(.*?)</\1>", r"\2", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\[\[([^\]\|]+)\|([^\]]+)\]\]", r"\2", text)
    text = re.sub(r"\[\[([^\]]+)\]\]", r"\1", text)
    text = text.replace("'''", "").replace("''", "")
    # 列表/缩进前缀（含 :::* 这类缩进列表）逐行去掉
    text = "\n".join(re.sub(r"^[\*#:;]+\s*", "", ln.strip()) for ln in text.split("\n"))
    text = html_mod.unescape(text)
    text = re.sub(r"\s+", " ", text)
    # 模板/标记剥离后常留下多余空格： "Fast ,"、"( =4"、"( .TRUE. )" 等
    text = re.sub(r"\s+([,;\.\)\]])", r"\1", text)
    text = text.replace("( ", "(").replace(" )", ")").replace("[ ", "[").replace(" ]", "]")
    text = re.sub(r"\(\s*([=<>])", r"(\1", text)
    # {{TAG|X}} 被剥掉后可能只剩 "=值" 或 "(=值)"，去掉孤立等号
    text = re.sub(r"\(\s*=\s*", "(", text)
    text = re.sub(r"(?<=[\s(])=\s*", "", text)
    text = text.lstrip("= ").strip() if text.startswith("=") else text
    text = re.sub(r"\s+\|\s*$", "", text)
    return text.strip(" \t|")


# --------------------------------------------------------------------------- #
# 元数据抽取
# --------------------------------------------------------------------------- #


TYPE_KEYWORDS = {
    "real", "integer", "int", "string", "logical", "boolean", "bool", "complex",
    "real array", "integer array", "complex array", "string array",
    "block construct", "block", "real matrix",
}


def looks_like_type(value: str) -> bool:
    """判断 TAGDEF 的某个参数是否描述数据类型。"""
    v = value.strip().strip("[]").strip().lower()
    if not v:
        return False
    if "[" in value or "]" in value:
        return True
    if v in TYPE_KEYWORDS:
        return True
    return bool(re.fullmatch(r"(real|integer|complex|string|logical)\s+(array|matrix|vector)", v))


def parse_tagdef(wikitext: str) -> dict:
    """解析页面顶部的 ``{{TAGDEF|NAME|TYPE|DEFAULT}}`` 与 ``{{DEF|...}}`` 信息框。

    TAGDEF 的参数个数不固定：类型与默认值都可能缺省（在模块里有真实例子），
    所以这里先剥掉标签名，再用 ``looks_like_type`` 判断剩下哪个是类型。
    """
    info = {"type": "", "default": "", "available": ""}

    body = first_template(wikitext, "TAGDEF")
    if body is not None:
        raw_args = [a for a in split_top_level(body)]
        info["tagdef_raw"] = "{{" + body + "}}"
        parts = [strip_wiki_markup(a) for a in raw_args]
        # 第 1 个参数是标签名（可能带 {{TAG|...}} 包裹）
        if parts and parts[0].strip().upper().startswith("TAGDEF"):
            parts = parts[1:]
        if parts:
            if len(parts) >= 2 and looks_like_type(parts[1]):
                info["type"] = parts[1]
                info["default"] = parts[2] if len(parts) >= 3 else ""
            elif looks_like_type(parts[0]):
                info["type"] = parts[0]
                info["default"] = parts[1] if len(parts) >= 2 else ""
            else:
                info["default"] = parts[0]
                info["type"] = parts[1] if len(parts) >= 2 else ""

    dbody = first_template(wikitext, "DEF")
    if dbody is not None:
        args = split_top_level(dbody)
        if args and strip_wiki_markup(args[0]).upper().startswith("DEF"):
            args = args[1:]
        # {{DEF|NAME|default|condition|value|condition|value ...}}
        if len(args) >= 2 and not info["default"]:
            info["default"] = strip_wiki_markup(args[1])
        elif len(args) == 1 and not info["default"]:
            info["default"] = strip_wiki_markup(args[0])
        conds = []
        rest = args[2:]
        for j in range(0, len(rest) - 1, 2):
            left = strip_wiki_markup(rest[j])
            right = strip_wiki_markup(rest[j + 1])
            if left and right:
                conds.append(f"{left} → {right}")
        if conds:
            info["default_conditions"] = conds
            if not info["default"]:
                info["default"] = " / ".join(conds)

    abody = first_template(wikitext, "AVAILABLE")
    if abody is not None:
        args = split_top_level(abody)
        if args and strip_wiki_markup(args[0]).upper().startswith("AVAILABLE"):
            args = args[1:]
        info["available"] = strip_wiki_markup("|".join(args))

    return info


def extract_description(wikitext: str) -> str:
    """抽取 ``Description: ...`` 简介（绝大多数 INCAR 标签页都有）。"""
    m = re.search(r"Description\s*:?", wikitext, re.I)
    if m:
        lines = wikitext[m.end() :].split("\n")
        kept: list[str] = []
        for line in lines:
            stripped = line.strip()
            if not stripped:
                if kept:
                    break
                continue
            if stripped.startswith("----") or stripped.startswith("="):
                break
            # 行内的 {{TAG|...}}、{{TAGDEF|NAME}} 属于简介；只有块级信息框才是分界
            if re.match(r"\{\{\s*(DEF|NB|AVAILABLE|DISPLAYTITLE|TOC)\b", stripped, re.I):
                if not kept:
                    # 首行就撞上模板：把模板去掉再看作正文（有些页面用 {{TAGDEF|NAME}} 开头）
                    stripped = strip_wiki_markup(stripped)
                    if not stripped:
                        continue
                elif re.match(r"^\{\{\s*(DEF|NB|AVAILABLE)\b", stripped, re.I):
                    break
            if re.match(r"^[\*#:;]", stripped):
                # 简介不以冒号收尾时，紧接着的列表项属于正文
                if kept and not kept[-1].rstrip().endswith((":", "：")):
                    break
                # 以冒号收尾时列表项算简介的延续，但最多再收 4 条
                if kept and sum(1 for k in kept if re.match(r"^\s*[\*#:;]", k)) >= 4:
                    break
            kept.append(line)
        if kept:
            flat = strip_wiki_markup("\n".join(kept))
            flat = re.sub(r"^\s*\**\s*Description\s*\**\s*:?\s*", "", flat, count=1, flags=re.I)
            return trim_sentence(flat)

    # 页面没有 "Description:" 抬头时，退而取第一个正文段落
    if m:
        return ""
    body = strip_templates(wikitext)
    body = re.sub(r"^\s*----\s*$", "", body, flags=re.M)
    for para in body.split("\n\n"):
        flat = strip_wiki_markup(para.replace("\n", " "))
        if len(flat) > 40 and not flat.startswith("Category:"):
            return trim_sentence(flat)
    return ""


def trim_sentence(text: str, limit: int = 300) -> str:
    """简介过长时在句子边界截断。"""
    text = text.strip()
    # {{TAG|X}}=.TRUE. 这类写法去掉模板后只剩 "=.TRUE. ..."，把前导等号清掉
    text = re.sub(r"^[=＝]\s*", "", text).strip()
    if len(text) <= limit:
        return text
    window = text[:limit]
    cut = max(window.rfind(". "), window.rfind("; "))
    return (window[: cut + 1] if cut > 60 else window.rstrip()) + " …"


def clean_field_math(text: str) -> str:
    """把渲染抬头里残留的 ``[math]\\displaystyle{ ... }[/math]`` 拍成可读文本。"""
    def repl(m: re.Match) -> str:
        body = re.sub(r"^\\displaystyle\s*", "", m.group(1)).strip()
        body = body.strip("{}").strip()
        body = {"=": "=", "\\neq": "≠", "\\le": "≤", "\\ge": "≥", "\\times": "×", "\\cdot": "·"}.get(body, body)
        return body

    text = re.sub(r"\[math\](.*?)\[/math\]", repl, text, flags=re.S)
    text = re.sub(r"\s+", " ", text)
    return text.strip(" ;")


def parse_rendered_header(html: str, name: str) -> dict:
    """从渲染后的信息抬头里读类型/默认值（比模板启发式更可靠）。

    渲染结果形如 ``TAG = [real]`` 与 ``Default: TAG = value``。
    """
    info: dict[str, str] = {}
    flat = html_mod.unescape(re.sub(r"<[^>]+>", " ", html[:1500]))
    flat = re.sub(r"\s+", " ", flat)
    name_re = re.escape(name).replace(r"\ ", r"[ _]?")
    m = re.search(rf"\b{name_re}\b\s*=\s*(\[[a-z ]+\][^\n]*?)(?=\s*Default:|\s*Description|$)", flat, re.I)
    if m:
        info["type"] = clean_field_math(m.group(1))
    m = re.search(r"Default:\s*(.*?)\s*(?:Description|$)", flat, re.I)
    if m:
        value = m.group(1).strip(" ;")
        # 去掉 "<TAG> =" 前缀
        value = re.sub(rf"^\**\s*{name_re}\s*\**\s*=\s*", "", value, flags=re.I).strip(" ;")
        # 渲染抬头偶尔会把标签后的等号读进来（"LREAL = .FALSE." → "= .FALSE."）
        value = re.sub(r"^=\s*", "", value).strip()
        if value and not value.startswith("="):
            info["default"] = clean_field_math(value)
    return info


def extract_categories(wikitext: str) -> list[str]:
    cats = re.findall(r"\[\[Category:([^\]\|]+)", wikitext)
    return sorted({c.strip() for c in cats})


def extract_incar_examples(wikitext: str) -> list[str]:
    """抽取页面里出现的 INCAR 代码示例（<pre> 或缩进代码块）。"""
    examples = []
    for m in re.finditer(r"<pre[^>]*>(.*?)</pre>", wikitext, re.S | re.I):
        code = html_mod.unescape(m.group(1)).strip()
        if code:
            examples.append(code)
    for m in re.finditer(r"^\s+([A-Z][A-Z0-9_]*\s*=.*(?:\n\s+.*)*)", wikitext, re.M):
        code = m.group(1).strip()
        if "=" in code and len(code) < 400:
            examples.append(code)
    # 去重保序
    seen, out = set(), []
    for e in examples:
        if e not in seen:
            seen.add(e)
            out.append(e)
    return out


# --------------------------------------------------------------------------- #
# wikitext -> Markdown
# --------------------------------------------------------------------------- #

LINK_MAP = {
    "TAG": "tag",
    "FILE": "file",
    "TAGBL": "code",
    "SC": "sc",
    "CITE": "cite",
    "NB": "note",
    "CODE": "code",
}


def _link(name: str, text: str = "") -> str:
    label = text or name
    return f"[{label}]({ARTICLE}{urllib.parse.quote(name.replace(' ', '_'))})"


def convert_templates(text: str) -> str:
    """把已知模板替换成 Markdown/可读文本。"""
    out, i = [], 0
    while i < len(text):
        if text.startswith("{{", i):
            body, end = find_balanced(text, i)
            args = split_top_level(body)
            name = args[0].strip()
            up = name.upper()
            rest = args[1:]

            if up == "TAG" and rest:
                out.append(f"`{strip_wiki_markup(rest[0])}`")
            elif up == "=" or (not rest and name.strip() == "="):
                # MediaWiki 的 {{=}} 转义模板，用来在模板参数里写字面等号
                out.append("=")
            elif up == "TAGBL" and rest:
                out.append(f"`{strip_wiki_markup(rest[0])}`")
            elif up == "FILE" and rest:
                fn = strip_wiki_markup(rest[0])
                out.append(f"`{fn}`")
            elif up == "CODE" and rest:
                out.append(f"`{strip_wiki_markup(rest[0])}`")
            elif up == "SC" and rest:
                out.append(f"`{strip_wiki_markup(rest[0])}`")
            elif up == "CITE" and rest:
                out.append(f"[{strip_wiki_markup(rest[0])}]")
            elif up == "NB":
                kind = strip_wiki_markup(rest[0]) if rest else "note"
                note = " ".join(strip_wiki_markup(a) for a in rest[1:] if strip_wiki_markup(a))
                out.append(f"\n> **{kind.title()}**: {note}\n")
            elif up.startswith("TAGDEF") or up in {"DEF", "AVAILABLE", "DISPLAYTITLE", "TOC"}:
                pass  # 已在元数据区处理
            elif up.startswith("MATH") or up == "MATHJAX":
                out.append(strip_wiki_markup(rest[0]) if rest else "")
            else:
                # 未知模板：保留可读参数，丢弃模板名
                keep = [strip_wiki_markup(a) for a in rest if strip_wiki_markup(a)]
                out.append(" ".join(keep))
            i = end
        else:
            out.append(text[i])
            i += 1
    return "".join(out)


def convert_math(text: str) -> str:
    text = re.sub(r"<math[^>]*display[^>]*>(.*?)</math>", lambda m: f"\n\n$$\n{m.group(1).strip()}\n$$\n\n", text, flags=re.S | re.I)
    text = re.sub(r"<math[^>]*>(.*?)</math>", lambda m: f"${m.group(1).strip()}$", text, flags=re.S | re.I)
    text = re.sub(r"<chem[^>]*>(.*?)</chem>", lambda m: f"${m.group(1).strip()}$", text, flags=re.S | re.I)
    text = re.sub(r"<ce>(.*?)</ce>", lambda m: f"${m.group(1).strip()}$", text, flags=re.S | re.I)
    return text


def convert_links(text: str) -> str:
    def repl(m: re.Match) -> str:
        target = m.group(1)
        label = m.group(2) if m.lastindex and m.lastindex >= 2 else None
        label = label or target
        target = target.strip()
        if target.startswith("Category:") or target.startswith("File:") or target.startswith(":"):
            return label
        anchor = ""
        if "#" in target:
            page, anchor = target.split("#", 1)
            anchor = "#" + urllib.parse.quote(anchor.replace(" ", "_"))
            target = page
        if not target:  # 页内锚点 [[#Section|标题]]
            return f"[{label.strip()}]({anchor})"
        url = ARTICLE + urllib.parse.quote(target.replace(" ", "_")) + anchor
        return f"[{label.strip()}]({url})"

    text = re.sub(r"\[\[([^\]\|]+)\|([^\]]*)\]\]", repl, text)
    text = re.sub(r"\[\[([^\]\|]+)\]\]", repl, text)
    # 外部链接
    text = re.sub(r"\[(https?://\S+)\s+([^\]]+)\]", r"[\2](\1)", text)
    return text


def convert_pre_blocks(text: str) -> str:
    def repl(m: re.Match) -> str:
        code = html_mod.unescape(m.group(1)).strip("\n")
        return "\n```\n" + code + "\n```\n"

    text = re.sub(r"<pre[^>]*>(.*?)</pre>", repl, text, flags=re.S | re.I)
    text = re.sub(r"<syntaxhighlight[^>]*>(.*?)</syntaxhighlight>", repl, text, flags=re.S | re.I)
    text = re.sub(r"<source[^>]*>(.*?)</source>", repl, text, flags=re.S | re.I)
    return text


def convert_lists_and_heads(text: str) -> str:
    lines = text.split("\n")
    out = []
    for line in lines:
        raw = line.rstrip()
        stripped = raw.strip()

        m = re.match(r"^(=+)\s*(.+?)\s*\1\s*$", stripped)
        if m:
            level = min(len(m.group(1)), 6)
            out.append("")
            out.append("#" * level + " " + m.group(2))
            out.append("")
            continue

        m = re.match(r"^([\*#]+)\s*(.*)$", stripped)
        if m:
            marks, content = m.group(1), m.group(2)
            depth = max(len(marks) - 1, 0)
            bullet = "1." if "#" in marks else "-"
            out.append("  " * depth + f"{bullet} {content}")
            continue

        if stripped == "----":
            out.append("")
            out.append("---")
            out.append("")
            continue

        if stripped.startswith(":"):
            content = stripped.lstrip(":").strip()
            if content and re.match(r"^(\$\$|\\|.*=.*\\frac)", content):
                out.append("")
                out.append(f"$$ {content} $$" if not content.startswith("$$") else content)
                out.append("")
            else:
                out.append("  " + content)
            continue

        out.append(raw)

    return "\n".join(out)


def drop_balanced_spans(html: str, class_key: str) -> str:
    """删除 ``<span class="...class_key...">`` 及其配对结束标签。

    ``mw-editsection`` 里还嵌着 ``<span>``，用非贪婪正则匹配不干净，
    所以这里按标签配对来删。
    """
    out, pos = [], 0
    pattern = re.compile(r"<span[^>]*class=\"[^\"]*" + re.escape(class_key) + r"[^\"]*\"[^>]*>", re.I)
    while True:
        m = pattern.search(html, pos)
        if not m:
            break
        out.append(html[pos : m.start()])
        depth, i = 1, m.end()
        while i < len(html) and depth:
            nxt_open = html.find("<span", i)
            nxt_close = html.find("</span>", i)
            if nxt_close == -1:
                break
            if nxt_open != -1 and nxt_open < nxt_close:
                depth += 1
                i = nxt_open + 5
            else:
                depth -= 1
                i = nxt_close + 7
        pos = i
    out.append(html[pos:])
    return "".join(out)


def protect_equals(text: str) -> tuple[str, str]:
    """把 ``{{=}}`` 换成占位符，避免被链接解析规则打散。"""
    marker = "\x00EQ\x00"
    return text.replace("{{=}}", marker), marker


def restore_equals(text: str, marker: str) -> str:
    return text.replace(marker, "=")


def protect_math(text: str) -> tuple[str, list[str]]:
    """把公式（``$$...$$`` / ``$...$``）抽成占位符，避免被 Markdown 规则破坏。

    公式里常有 ``|``、``=``、``:``、``<`` 等字符，一旦被表格/列表/去标签规则碰到就会被截断。
    占位符必须不含 ``$`` 且首尾都是字母，否则 ``$...$`` 匹配可能跨两个占位符吃掉中间正文。
    """
    kept: list[str] = []

    def hold(m: re.Match) -> str:
        kept.append(m.group(0))
        return f"ZZMATHX{len(kept) - 1}XZZ"

    text = re.sub(r"\$\$.*?\$\$", hold, text, flags=re.S)
    text = re.sub(r"\$[^$\n]*\$", hold, text)
    return text, kept


def restore_math(text: str, kept: list[str]) -> str:
    for idx, value in enumerate(kept):
        text = text.replace(f"ZZMATHX{idx}XZZ", value)
    return text


# --------------------------------------------------------------------------- #
# 占位符（mask）机制：把公式/代码片段从文本里摘出来，处理完再放回去，
# 避免 ``<``、``|``、``{`` 这些字符被去标签 / 表格 / 列表规则破坏。
# 占位符首尾都是字母且不含 ``$``，不会被公式正则误匹配。
# --------------------------------------------------------------------------- #

# 占位符格式：ZZ + 类型 + X + 序号 + XZZ（例如 ZZMATHX0XZZ）。
# 首尾必须是字母，且整串不含 ``$``，否则会被 ``$...$`` 公式正则误匹配。
MASK_KINDS = ("MATH", "CODE", "PRE")
MASK_RE = re.compile(r"ZZ(" + "|".join(MASK_KINDS) + r")X(\d+)XZZ")
_MASK_STORE: dict[str, list[str]] = {kind: [] for kind in MASK_KINDS}


def reset_mask() -> None:
    for key in _MASK_STORE:
        _MASK_STORE[key].clear()


def mask_pattern(text: str, kind: str, pattern: str, flags: int = 0, transform=None) -> str:
    """按正则把匹配内容摘成占位符，返回替换后的文本。"""
    def repl(m: re.Match) -> str:
        value = transform(m) if transform else m.group(0)
        _MASK_STORE[kind].append(value)
        return f"ZZ{kind}X{len(_MASK_STORE[kind]) - 1}XZZ"

    return re.sub(pattern, repl, text, flags=flags)


def unmask(text: str, only: str | None = None) -> str:
    """把所有（或指定类型的）占位符还原成原文。"""
    only = only.rstrip("X") if only else None

    def repl(m: re.Match) -> str:
        kind, idx = m.group(1), int(m.group(2))
        if only and kind != only:
            return m.group(0)
        return _MASK_STORE[kind][idx]

    return MASK_RE.sub(repl, text)


def strip_leftover_templates(text: str) -> str:
    """清掉残留的 ``{{...}}``，但跳过公式区（那里是 LaTeX 花括号）。"""
    text, kept = protect_math(text)
    text = convert_templates(text)
    return restore_math(text, kept)


def note_box_to_md(cells: list[str]) -> str | None:
    """识别 ``{{NB|...}}`` 提示框（表格）并转成引用块，否则返回 None。"""
    if len(cells) == 2:
        kind, note = cells[0].strip(":："), cells[1]
    elif len(cells) == 1:
        m = re.match(r"\**\s*([^:*：]{2,20})\**\s*[:：]\s*(.*)", cells[0], re.S)
        if not m:
            return None
        kind, note = m.group(1).strip(), m.group(2).strip()
    else:
        return None
    kind = kind.strip("* ").strip(":：").strip()
    if not kind or not note:
        return None
    return f"\n\n> **{kind}**: {note}\n\n"


def html_table_to_md(html: str) -> str:
    """把渲染后的 HTML 表格转成 Markdown 管道表。

    单行表格（``<td>Mind: ...</td>`` 形式）是 ``{{NB|...}}`` 提示框，
    转成引用块比表格更可读。
    """
    rows = re.findall(r"<tr[^>]*>(.*?)</tr>", html, re.S | re.I)
    md_rows = []
    for row in rows:
        cells = re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", row, re.S | re.I)
        if not cells:
            continue
        cleaned = []
        for cell in cells:
            cell = re.sub(r"<(br|/p|/div|/li)[^>]*>", " ", cell, flags=re.I)
            cell = re.sub(r"<li[^>]*>", "• ", cell, flags=re.I)
            cell = re.sub(r"<[^>]+>", "", cell)
            cell = html_mod.unescape(cell)
            cell = re.sub(r"\s+", " ", cell).strip().replace("|", "\\|")
            cleaned.append(cell)
        md_rows.append(cleaned)
    if not md_rows:
        return html
    if len(md_rows) == 1:
        note = note_box_to_md(md_rows[0])
        if note:
            return note
    width = max(len(r) for r in md_rows)
    md_rows = [r + [""] * (width - len(r)) for r in md_rows]
    head, body = md_rows[0], md_rows[1:]
    lines = ["| " + " | ".join(head) + " |", "| " + " | ".join(["---"] * width) + " |"]
    lines += ["| " + " | ".join(r) + " |" for r in body]
    return "\n".join(lines)


def _heading_to_md(name: str, title: str, tag: str) -> str:
    """页面标题 ``<TAG> settings`` 作为一级标题，其余标题保持相对层级。"""
    clean = re.sub(r"<[^>]+>", "", title).strip()
    if clean.upper() == f"{tag.upper()} SETTINGS":
        return f"\n\n# {clean}\n\n"
    return f"\n\n{'#' * min(int(name[1]) + 1, 6)} {clean}\n\n"


def _rx_class_repl(m: re.Match) -> str:
    pattern = html_mod.unescape(m.group(1)).strip()
    pattern = re.sub(r"^\\displaystyle\s*", "", pattern)
    return f"${pattern}$"


RENDERED_NOISE = [
    r"<style.*?</style>",
    r"<script.*?</script>",
    r"<div[^>]*class=\"[^\"]*(toc|navbox|printfooter|catlinks|mw-hidden)[^\"]*\"[^>]*>.*?</div>",
    r"<table[^>]*class=\"[^\"]*(navbox|infobox)[^\"]*\"[^>]*>.*?</table>",
]


def rendered_to_md(html: str, tag: str = "") -> str:
    """把 MediaWiki 渲染后的正文 HTML 转成可读 Markdown。

    相比自己解析 wikitext，走渲染结果可以拿到模板展开后的真实默认值、
    ``{{NB}}`` 提示框、表格等，保真度更高。

    关键点：公式、代码块、``<code>`` 片段会先被换成占位符并一直保留到最后，
    因为 ``&lt;`` 解码后会变成 ``<``，若还留在正文里会被"去标签"规则连同
    后面的内容一起吃掉（ENCUT 的公式就踩过这个坑）。
    """
    reset_mask()
    text = html
    # 去掉编辑链接、目录盒、catlinks 等噪音
    for pattern in RENDERED_NOISE:
        text = re.sub(pattern, "", text, flags=re.S | re.I)
    text = drop_balanced_spans(text, "mw-editsection")
    text = drop_balanced_spans(text, "mw-cite-backlink")
    # 代码块先摘出来（用原始 HTML 实体，稍后再解码），这样它内部的
    # [math]...[/math] / {{...}} 不会被当成正文处理
    text = mask_pattern(
        text, "PRE", r"<pre[^>]*>(.*?)</pre>", flags=re.S | re.I,
        transform=lambda m: "\n\n```\n" + html_mod.unescape(
            re.sub(r"<[^>]+>", "", m.group(1))
        ).replace("[math]\\displaystyle{", "$").replace("}[/math]", "$")
         .replace("[math]", "$").replace("[/math]", "$").strip("\n") + "\n```\n\n",
    )
    # 实体解码放在去标签之前，避免 &lt; 解码后又被当成标签起点
    text = html_mod.unescape(text)
    # SimpleMathJax：LaTeX 源码在 span 里的 [math]...[/math] 中
    text = mask_pattern(
        text, "MATH",
        r"<span[^>]*class=\"[^\"]*smj-container[^\"]*\"[^>]*>\s*\[math\](.*?)\[/math\]\s*</span>",
        flags=re.S | re.I,
        transform=lambda m: "$" + re.sub(r"^\\displaystyle\s*", "", m.group(1).strip()) + "$",
    )
    text = mask_pattern(
        text, "MATH", r"\[math\](.*?)\[/math\]", flags=re.S | re.I,
        transform=lambda m: "$" + re.sub(r"^\\displaystyle\s*", "", m.group(1).strip()) + "$",
    )
    text = mask_pattern(
        text, "MATH", r"<math[^>]*>(.*?)</math>", flags=re.S | re.I,
        transform=lambda m: "$" + re.sub(r"<[^>]+>", "", m.group(1)).strip() + "$",
    )
    # <code> 里可能嵌着链接（例：{{TAG|X}} 渲染成的自链接），先摘出来，
    # 最后再与其余文本一起走模板/链接转换，避免出现半截 Markdown
    text = mask_pattern(text, "CODE", r"<code[^>]*>(.*?)</code>", flags=re.S | re.I,
                        transform=lambda m: re.sub(r"<[^>]+>", "", m.group(1)).strip())
    # 表格
    text = re.sub(r"<table.*?</table>", lambda m: "\n\n" + html_table_to_md(m.group(0)) + "\n\n", text, flags=re.S | re.I)
    # 标题
    for lvl in range(6, 0, -1):
        text = re.sub(
            rf"<h{lvl}[^>]*>(.*?)</h{lvl}>",
            lambda m, l=lvl: _heading_to_md(f"h{l}", m.group(1), tag),
            text,
            flags=re.S | re.I,
        )
    # 结构
    text = re.sub(r"<li[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"</li>", "\n", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<hr\s*/?>", "\n\n---\n\n", text, flags=re.I)
    text = re.sub(r"</p>", "\n\n", text, flags=re.I)
    text = re.sub(r"<p[^>]*>", "\n", text, flags=re.I)
    text = re.sub(r"</(div|ul|ol|tr|blockquote|dd|dt|dl)>", "\n\n", text, flags=re.I)
    text = re.sub(r"<(div|ul|ol|blockquote|dd|dt|dl)[^>]*>", "\n", text, flags=re.I)
    # 粗斜体 / 链接
    text = re.sub(r"<b[^>]*>(.*?)</b>", r"**\1**", text, flags=re.S | re.I)
    text = re.sub(r"<strong[^>]*>(.*?)</strong>", r"**\1**", text, flags=re.S | re.I)
    text = re.sub(r"<i[^>]*>(.*?)</i>", r"*\1*", text, flags=re.S | re.I)
    text = re.sub(r"<em[^>]*>(.*?)</em>", r"*\1*", text, flags=re.S | re.I)
    text = re.sub(
        r"<a[^>]*href=\"([^\"]+)\"[^>]*>(.*?)</a>",
        lambda m: f"[{re.sub(r'<[^>]+>', '', m.group(2)).strip()}]({urllib.parse.urljoin(ARTICLE, m.group(1))})",
        text,
        flags=re.S | re.I,
    )
    text = re.sub(r"<[^>]+>", "", text)
    # 清掉占位符之外的残留模板（公式/代码还在占位符里，不会被碰）
    text = convert_templates(text)
    # 还原代码片段：做模板/链接转换后再包反引号
    for idx in range(len(_MASK_STORE["CODE"])):
        converted = convert_links(convert_templates(_MASK_STORE["CODE"][idx])).strip()
        text = text.replace(f"ZZCODEX{idx}XZZ", f"`{converted}`" if converted else "")
    # 还原公式与代码块
    text = unmask(text, "MATH")
    text = unmask(text, "PRE")
    # 收尾
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    text = re.sub(r"\*\*\s*\*\*", "", text)      # 空的加粗标记
    lines = [ln.rstrip() for ln in text.split("\n")]
    return "\n".join(lines).strip()


def strip_info_header(body_md: str, name: str) -> str:
    """删掉正文开头与元数据表重复的 ``TAG = type / Default`` 抬头块。"""
    marker = re.search(r"(?m)^\s*(?:#+\s*)?\**\s*Description\s*\**\s*:?", body_md)
    if marker:
        body_md = body_md[marker.start() :]
    name_re = re.escape(name).replace(r"\ ", r"[ _]?")
    body_md = re.sub(
        rf"(?m)^.*?\[?`?\b{name_re}\b`?\]?[^\n]{{0,40}}=\s*\[?[a-z ]*\]?[^\n]*\n?",
        "",
        body_md,
        count=1,
    )
    body_md = re.sub(r"(?m)^\s*Default:[^\n]*\n?", "", body_md, count=1)
    body_md = re.sub(r"(?m)^\s*\**\s*Description\s*\**\s*:?\s*", "", body_md.lstrip(), count=1, flags=re.I)
    return body_md.lstrip()


def wikitext_to_md(wikitext: str) -> str:
    """离线把 wikitext 转成 Markdown（渲染接口拿不到时的退路）。

    比渲染路径粗糙（无法展开模板），但保证每个标签至少有一份可读正文。
    """
    text = re.sub(r"<!--.*?-->", "", wikitext, flags=re.S)
    text = re.sub(r"\{\{\s*DISPLAYTITLE:[^}]*\}\}", "", text)
    # 先保护公式与代码，避免被模板/链接规则破坏
    holders: list[str] = []

    def _hold(value: str) -> str:
        holders.append(value)
        return f"@@H{len(holders) - 1}@@"

    def _hold_math(m: re.Match) -> str:
        display = "display" in m.group(0)[:40].lower()
        body = m.group(1).strip()
        return _hold(f"\n\n$$\n{body}\n$$\n\n" if display else f"${body}$")

    text = re.sub(r"<math[^>]*>(.*?)</math>", _hold_math, text, flags=re.S | re.I)
    text = re.sub(r"<chem[^>]*>(.*?)</chem>", lambda m: _hold(f"${m.group(1).strip()}$"), text, flags=re.S | re.I)

    def _hold_pre(m: re.Match) -> str:
        code = html_mod.unescape(re.sub(r"<[^>]+>", "", m.group(2))).strip("\n")
        return _hold("\n\n```\n" + code + "\n```\n\n")

    text = re.sub(r"<(pre|syntaxhighlight|source)[^>]*>(.*?)</\1>", _hold_pre, text, flags=re.S | re.I)
    # 行内 HTML
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"<hr\s*/?>", "\n\n---\n\n", text, flags=re.I)
    text = re.sub(r"<(sub|sup)[^>]*>(.*?)</\1>", lambda m: ("_" if m.group(1).lower() == "sub" else "^") + "{" + m.group(2).strip() + "}", text, flags=re.S | re.I)
    text = re.sub(r"<(code|kbd|samp|tt|span)[^>]*>(.*?)</\1>", lambda m: f"`{strip_templates(m.group(2)).strip()}`", text, flags=re.S | re.I)
    text = re.sub(r"<(b|strong)[^>]*>(.*?)</\1>", r"**\2**", text, flags=re.S | re.I)
    text = re.sub(r"<(i|em)[^>]*>(.*?)</\1>", r"*\2*", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    # 模板与链接（{{=}} 先保护起来）
    text, eq_marker = protect_equals(text)
    text = convert_templates(text)
    text = convert_links(text)
    text = restore_equals(text, eq_marker)
    text = re.sub(r"\[\[Category:[^\]]*\]\]", "", text)
    text = re.sub(r"__[A-Z]+__", "", text)
    # 列表/表格规则会吃掉公式里的 "|"、"="，先把（已转成 $...$ 的）公式抽出来
    text, math_kept = protect_math(text)
    text = convert_lists_and_heads(text)
    text = restore_math(text, math_kept)
    for idx, value in enumerate(holders):
        text = text.replace(f"@@H{idx}@@", value)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


# --------------------------------------------------------------------------- #
# 单页处理
# --------------------------------------------------------------------------- #


def build_param(name: str, wikitext: str, rendered_html: str) -> dict:
    meta = parse_tagdef(wikitext)
    description = extract_description(wikitext)

    if rendered_html:
        header = parse_rendered_header(rendered_html, name)
        # 渲染结果里的抬头比模板启发式更权威
        if header.get("type"):
            meta["type"] = header["type"]
        if header.get("default"):
            meta["default"] = header["default"]
        body_md = strip_info_header(rendered_to_md(rendered_html, tag=name), name)
    else:
        body_md = strip_info_header(wikitext_to_md(wikitext), name)

    return {
        "name": name,
        "url": ARTICLE + urllib.parse.quote(name.replace(" ", "_")),
        "type": meta.get("type", ""),
        "default": meta.get("default", ""),
        "default_conditions": meta.get("default_conditions", []),
        "available": meta.get("available", ""),
        "description": description,
        "categories": extract_categories(wikitext),
        "incar_examples": extract_incar_examples(wikitext),
        "body_markdown": body_md.strip(),
        "body_source": "rendered-html" if rendered_html else "wikitext",
        "wikitext": wikitext,
        "wikitext_chars": len(wikitext),
    }


def param_markdown(p: dict) -> str:
    lines = [f"# {p['name']}", ""]
    lines.append(f"> 来源：[VASP Wiki · {p['name']}]({p['url']})")
    lines.append("")
    if p["description"]:
        lines.append(f"**说明**：{p['description']}")
        lines.append("")
    lines.append("| 字段 | 值 |")
    lines.append("| --- | --- |")
    lines.append(f"| 标签 | `{p['name']}` |")
    lines.append(f"| 类型 | {p['type'] or '—'} |")
    lines.append(f"| 默认值 | {p['default'] or '—'} |")
    if p.get("default_conditions"):
        lines.append("| 默认值条件 | " + "；".join(p["default_conditions"]) + " |")
    if p.get("available"):
        lines.append(f"| 可用性 | {p['available']} |")
    lines.append("")
    if p.get("incar_examples"):
        lines.append("## INCAR 用法示例")
        lines.append("")
        for ex in p["incar_examples"][:3]:
            lines.append("```text")
            lines.append(ex)
            lines.append("```")
            lines.append("")
    lines.append("## 官方文档")
    lines.append("")
    lines.append(p["body_markdown"] or "_（该页面没有正文内容）_")
    lines.append("")
    if p.get("categories"):
        lines.append("---")
        lines.append("")
        lines.append("分类：" + "、".join(p["categories"]))
        lines.append("")
    return "\n".join(lines)


def safe_filename(name: str) -> str:
    """把标签名转成安全的 Markdown 文件名（空格/斜杠换下划线）。"""
    return name.replace(" ", "_").replace("/", "_") + ".md"


# Windows 文件名非法字符；VASP 标签名里出现过 "/"（KERNEL_TRUNCATION/FACTOR），
# 教程页标题里出现过 ":"（Machine learning force field calculations: Basics），
# 不处理的话缓存写盘会静默失败。
_ILLEGAL = r'\/:*?"<>|'


def cache_stem(title: str) -> str:
    """把页面标题转成缓存文件名主干（不含扩展名）。"""
    stem = title
    for ch in _ILLEGAL:
        stem = stem.replace(ch, "_")
    return stem


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #


def main() -> int:
    ap = argparse.ArgumentParser(description="抓取 VASP Wiki INCAR 标签并整理为本地数据集")
    ap.add_argument("--refresh", action="store_true", help="忽略缓存，重新抓取所有页面")
    ap.add_argument("--index-only", "--offline", dest="offline", action="store_true",
                    help="离线模式：只用本地缓存重建 tags/*.md、索引与 JSON，不访问网络")
    ap.add_argument("--no-render", action="store_true", help="不调用 parse 接口，仅从 wikitext 转换")
    ap.add_argument("--core-min", type=int, default=CORE_THRESHOLD,
                    help=f"常用清单里“核心标签”的教程引用次数下限（默认 {CORE_THRESHOLD}）")
    ap.add_argument("--no-usage", action="store_true", help="跳过教程引用统计，不生成常用清单")
    args = ap.parse_args()

    try:  # Windows 控制台默认 GBK，显式切到 UTF-8 便于查看进度
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    TAG_DIR.mkdir(parents=True, exist_ok=True)
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    (CACHE_DIR / "wikitext").mkdir(exist_ok=True)
    (CACHE_DIR / "html").mkdir(exist_ok=True)
    (CACHE_DIR / "usage").mkdir(exist_ok=True)

    print("[1/5] 枚举 Category:INCAR_tag 成员 ...")
    if args.offline:
        # 离线：标签名从已生成的 JSON 或 wikitext 缓存文件名还原，不访问网络
        titles = []
        if JSON_OUT.exists():
            titles = [p["name"] for p in json.loads(JSON_OUT.read_text(encoding="utf-8"))["params"]]
        if not titles:
            for f in sorted((CACHE_DIR / "wikitext").glob("*.txt")):
                titles.append(f.stem.replace("_", " "))
        titles = sorted(set(titles))
        print(f"      离线模式，使用本地清单（{len(titles)} 个标签）")
    else:
        members = list_category_members()
        titles = sorted({m["title"] for m in members})
        print(f"      共 {len(titles)} 个 INCAR 标签")

    if args.offline:
        wikitexts = {}
        for t in titles:
            f = CACHE_DIR / "wikitext" / (cache_stem(t) + ".txt")
            if f.exists():
                wikitexts[t] = f.read_text(encoding="utf-8")
        print(f"      缓存命中 {len(wikitexts)}/{len(titles)} 页")
    else:
        print("[2/5] 抓取 wikitext ...")
        wikitexts = {}
        todo = []
        for t in titles:
            f = CACHE_DIR / "wikitext" / (cache_stem(t) + ".txt")
            if f.exists() and not args.refresh:
                wikitexts[t] = f.read_text(encoding="utf-8")
            else:
                todo.append(t)
        if todo:
            fetched = fetch_wikitext(todo)
            for t, txt in fetched.items():
                (CACHE_DIR / "wikitext" / (cache_stem(t) + ".txt")).write_text(txt, encoding="utf-8")
                wikitexts[t] = txt
        print(f"      wikitext 就绪 {len(wikitexts)} 页")

    print("[3/5] 处理每个标签 ...")
    params = []
    missing = [t for t in titles if t not in wikitexts]
    for name in missing:
        print(f"      [!] {name}: 无缓存内容，已跳过")
    for i, name in enumerate([t for t in titles if t in wikitexts], 1):
        wt = wikitexts[name]
        html_path = CACHE_DIR / "html" / (cache_stem(name) + ".html")
        rendered = ""
        if html_path.exists() and not args.refresh:
            rendered = html_path.read_text(encoding="utf-8")
        elif not args.no_render and not args.offline:
            try:
                rendered = fetch_rendered(name)
                html_path.write_text(rendered, encoding="utf-8")
            except Exception as exc:  # noqa: BLE001
                print(f"      [!] {name}: 渲染抓取失败，改用 wikitext（{exc}）")
            time.sleep(0.15)
        param = build_param(name, wt, rendered)
        params.append(param)
        (TAG_DIR / safe_filename(name)).write_text(param_markdown(param), encoding="utf-8")
        if i % 100 == 0 or i == len(wikitexts):
            print(f"      {i}/{len(wikitexts)}", flush=True)

    print("[4/5] 写出数据集 ...")
    params.sort(key=lambda p: p["name"].upper())

    # 教程引用统计 → 常用清单
    usage: dict[str, int] = {}
    scanned = 0
    if args.no_usage:
        print("[5/5] 已跳过常用清单（--no-usage）")
    else:
        print("[5/5] 统计教程引用次数，生成常用清单 ...")
        known = {p["name"] for p in params}
        try:
            if args.offline:
                usage, scanned, _ = load_usage_from_cache(known)
            else:
                usage, scanned, _ = count_tag_usage(known)
        except Exception as exc:  # noqa: BLE001
            print(f"      [!] 统计失败，改用缓存：{exc}")
            usage, scanned, _ = load_usage_from_cache(known)
        if not usage:
            print("      [!] 没有可用的教程缓存，未生成常用清单（可先联网跑一次）")
        else:
            write_common_list(params, usage, scanned, core_threshold=args.core_min)
            core_n = sum(1 for p in params if usage.get(p["name"], 0) >= args.core_min)
            ext_n = sum(1 for p in params if 1 <= usage.get(p["name"], 0) < args.core_min)
            print(f"      扫描 {scanned} 页 → 核心标签 {core_n} 个（≥{args.core_min} 次），扩展标签 {ext_n} 个")

    payload = {
        "source": {
            "category": CATEGORY,
            "category_url": ARTICLE + "Category:INCAR_tag",
            "api": API,
            "license": "GNU Free Documentation License 1.2 (VASP Wiki)",
            "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "count": len(params),
        },
        "params": params,
    }
    JSON_OUT.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")

    with CSV_OUT.open("w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["name", "type", "default", "description", "usage_refs", "categories", "url", "doc_file"])
        for p in params:
            w.writerow(
                [
                    p["name"],
                    p["type"],
                    p["default"],
                    p["description"],
                    usage.get(p["name"], 0),
                    "|".join(p["categories"]),
                    p["url"],
                    "tags/" + safe_filename(p["name"]),
                ]
            )

    write_index(params)

    outputs = [JSON_OUT.name, CSV_OUT.name, INDEX_OUT.name]
    if COMMON_OUT.exists():
        outputs += [COMMON_OUT.name, COMMON_JSON_OUT.name]
    print(
        f"完成：{len(params)} 个参数 → {', '.join(outputs)}, "
        f"tags/（{len(list(TAG_DIR.glob('*.md')))} 个文件）"
    )
    return 0


def count_tag_usage(known_names: set[str]) -> tuple[dict[str, int], int, list[str]]:
    """统计每个 INCAR 标签在官方教程/操作类页面里被引用了多少次。

    做法：把这些页面里所有 ``{{TAG|XXX}}`` 引用抽出来计数。被官方教程反复提到的
    标签 ≈ 实际高频使用的标签，用来把 600+ 个条目里真正常用的一小撮挑出来。

    返回 ``(每个标签的引用次数, 扫描页数, 扫描的页面标题)``。
    """
    pages: list[str] = []
    for category in USAGE_CATEGORIES:
        try:
            pages.extend(m["title"] for m in list_pages_in_category(category))
        except Exception as exc:  # noqa: BLE001
            print(f"      [!] 枚举 {category} 失败：{exc}")
    pages = sorted(set(pages))

    counts: dict[str, int] = {}
    for i in range(0, len(pages), TITLE_BATCH):
        chunk = pages[i : i + TITLE_BATCH]
        try:
            fetched = fetch_wikitext(chunk)
        except Exception as exc:  # noqa: BLE001
            print(f"      [!] 教程批次 {i} 抓取失败：{exc}")
            continue
        for title, text in fetched.items():
            (CACHE_DIR / "usage").joinpath(cache_stem(title) + ".txt").write_text(text, encoding="utf-8")
            for tag in set(re.findall(r"\{\{\s*TAG\s*\|\s*([^}|]+)", text)):
                tag = tag.strip().replace("_", " ")
                if tag in known_names:
                    counts[tag] = counts.get(tag, 0) + 1
    return counts, len(pages), pages


def load_usage_from_cache(known_names: set[str]) -> tuple[dict[str, int], int, list[str]]:
    """离线模式：只用 ``.cache/usage/`` 里缓存过的教程页面重算引用次数。"""
    counts: dict[str, int] = {}
    pages = []
    usage_dir = CACHE_DIR / "usage"
    if not usage_dir.exists():
        return counts, 0, pages
    for f in sorted(usage_dir.glob("*.txt")):
        pages.append(f.stem)
        text = f.read_text(encoding="utf-8")
        for tag in set(re.findall(r"\{\{\s*TAG\s*\|\s*([^}|]+)", text)):
            tag = tag.strip().replace("_", " ")
            if tag in known_names:
                counts[tag] = counts.get(tag, 0) + 1
    return counts, len(pages), pages


def _common_table(params: list[dict], usage: dict[str, int]) -> list[str]:
    """生成常用清单的 Markdown 表格行。"""
    def cell(s: str, limit: int = 160) -> str:
        s = re.sub(r"\s+", " ", (s or "").replace("|", "\\|")).strip()
        return s if len(s) <= limit else s[: limit - 3] + "..."

    lines = ["| 标签 | 教程引用 | 类型 | 默认值 | 说明 |", "| --- | --- | --- | --- | --- |"]
    for p in sorted(params, key=lambda x: (-usage.get(x["name"], 0), x["name"].upper())):
        link = f"[`{p['name']}`]({p['url']})"
        lines.append(
            f"| {link} | {usage.get(p['name'], 0)} | {cell(p['type'], 60) or '—'} "
            f"| {cell(p['default'], 70) or '—'} | {cell(p['description'])} |"
        )
    return lines


def write_common_list(
    params: list[dict],
    usage: dict[str, int],
    scanned: int,
    core_threshold: int = CORE_THRESHOLD,
    extended_threshold: int = EXTENDED_THRESHOLD,
) -> None:
    """写出 COMMON_TAGS.md（常用清单）与 common_tags.json。"""
    core = [p for p in params if usage.get(p["name"], 0) >= core_threshold]
    extended = [p for p in params if extended_threshold <= usage.get(p["name"], 0) < core_threshold]

    cat_links = "、".join(f"[`{c}`]({ARTICLE}{urllib.parse.quote(c.replace(' ', '_'))})" for c in USAGE_CATEGORIES)
    lines = [
        "# VASP INCAR 常用标签清单",
        "",
        "全量标签见 [`INCAR_TAGS.md`](INCAR_TAGS.md)（613 个）。这个文件只挑**实际会被用到**的那些：",
        "",
        f"- **核心标签（{len(core)} 个）**：在官方教程/操作类页面里被引用 **≥ {core_threshold}** 次，日常计算基本只需要这些。",
        f"- **扩展标签（{len(extended)} 个）**：被引用 **{extended_threshold}–{core_threshold - 1}** 次，按需查。",
        f"- 其余 **{len(params) - len(core) - len(extended)} 个** 是专用方法的细节开关（`ML_*`、`ELPH_*`、`SELFEN_*` 等），留在全量表里备用。",
        "",
        f"统计口径：爬取 {cat_links} 共 **{scanned}** 个页面，统计每个标签被 `{{{{TAG|...}}}}` 引用的次数。",
        "引用次数只代表\"官方文档里被提到的频繁程度\"，不代表对某个具体计算的必要性。",
        "",
        f"## 核心标签（{len(core)} 个，引用 ≥ {core_threshold} 次）",
        "",
    ]
    lines += _common_table(core, usage)
    lines += ["", f"## 扩展标签（{len(extended)} 个，引用 {extended_threshold}–{core_threshold - 1} 次）", ""]
    lines += _common_table(extended, usage)
    lines += [
        "",
        "---",
        "",
        "由 `fetch_incar_params.py` 自动生成（`--core-min` 可调核心阈值）。",
        "每个标签的完整说明、用法示例见 [`tags/`](tags/)；程序读取建议用 "
        "[`common_tags.json`](common_tags.json) 或 [`incar_params.json`](incar_params.json)。",
        "",
    ]
    COMMON_OUT.write_text("\n".join(lines), encoding="utf-8")

    COMMON_JSON_OUT.write_text(
        json.dumps(
            {
                "source": f"{ARTICLE}Category:Tutorials 等教程/操作类分类，共 {scanned} 页",
                "scanned_pages": scanned,
                "core_threshold": core_threshold,
                "extended_threshold": extended_threshold,
                "core": [p["name"] for p in sorted(core, key=lambda x: (-usage.get(x["name"], 0), x["name"]))],
                "extended": [p["name"] for p in sorted(extended, key=lambda x: (-usage.get(x["name"], 0), x["name"]))],
                "usage_counts": {p["name"]: usage.get(p["name"], 0) for p in params},
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )


def write_index(params: list[dict]) -> None:
    lines = [
        "# VASP INCAR 标签总表",
        "",
        f"数据来源：VASP Wiki [`Category:INCAR_tag`]({ARTICLE}Category:INCAR_tag)（共 {len(params)} 个标签）。",
        "由 `fetch_incar_params.py` 自动生成，每个标签的完整说明见 [`tags/`](tags/)。",
        "",
        "| 标签 | 类型 | 默认值 | 说明 |",
        "| --- | --- | --- | --- |",
    ]

    def cell(s: str) -> str:
        s = (s or "").replace("|", "\\|").replace("\n", " ")
        s = re.sub(r"\s+", " ", s).strip()
        return s if len(s) <= 220 else s[:217] + "..."

    for p in params:
        lines.append(
            f"| [`{p['name']}`](tags/{urllib.parse.quote(safe_filename(p['name']))}) "
            f"| {cell(p['type']) or '—'} | {cell(p['default']) or '—'} | {cell(p['description'])} |"
        )
    INDEX_OUT.write_text("\n".join(lines) + "\n", encoding="utf-8")


if __name__ == "__main__":
    sys.exit(main())
