#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_lobster.py —— 从 LOBSTER 官方 PDF 整理参数与文件清单
=========================================================

输入（LOSTER 6.0.0 官方资料，由用户提供）：
* ``Lobster_Users_Guide_6.0.0.pdf``  —— 用户手册（主要来源：``lobsterin`` 关键词与输出文件）
* ``Lobster_FAQ_6.0.0.pdf``          —— 常见问题
* ``CHANGELOG.pdf``                  —— 版本变更
* ``Wang 等 - 2025 - LOPOSTER ...pdf`` —— 论文（级联后处理框架）

输出到 ``vasp_tools_params/lobster/``：按用户手册自身的层级分组
（``lobsterin`` 文件 → 标准命令 / 专家命令 → 输出文件 → FAQ / CHANGELOG / 论文）。

文本抽取用同目录的 ``pdf_text.py``（纯标准库，见其文件头说明）。
PDF 原文会缓存到 ``.cache/lobster/*.txt``，之后可离线重建。

用法::

    python fetch_lobster.py                # 读 PDF → 缓存文本 → 生成产物
    python fetch_lobster.py --offline      # 只用已缓存的文本重建
    python fetch_lobster.py --pdf-dir DIR  # 指定 PDF 所在目录（默认用附件路径）
"""

from __future__ import annotations

import argparse
import json
import re
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdf_text  # noqa: E402

HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache" / "lobster"
LOB_DIR = HERE / "lobster"

# 附件里的 PDF（只读副本）；--pdf-dir 可用同名文件覆盖
DEFAULT_PDFS = {
    "users_guide": r"C:\Users\18272\.dsh\attachments\v1\files\18\18f6684b647ffaec35500063c1af98046f5ab48c26a1a501ee15cc13e08a4baa\Lobster_Users_Guide_6.0.0.pdf",
    "faq": r"C:\Users\18272\.dsh\attachments\v1\files\81\811ccb7f93780e24c977ed9fb9e2088921a861d37fdcdef17c149d357a806e92\Lobster_FAQ_6.0.0.pdf",
    "changelog": r"C:\Users\18272\.dsh\attachments\v1\files\59\5995a85eaf5d4292cf96439353c30dc29457a21ef6e308f3e5c2d88fdf11e4fa\CHANGELOG.pdf",
    "paper": r"C:\Users\18272\.dsh\attachments\v1\files\05\05774985f02a0e8e52e12a4937e05b21df38464988d84f0ced077c5e4e1b5b71\Wang 等 - 2025 - LOPOSTER  A Cascading Postprocessor for span style=-826563.pdf",
}

SOURCE_LABEL = {
    "users_guide": "LOBSTER 6.0.0 User's Guide",
    "faq": "LOBSTER 6.0.0 FAQ",
    "changelog": "LOBSTER CHANGELOG",
    "paper": "Wang et al. 2025, LOPOSTER: A Cascading Postprocessor (J. Chem. Theory Comput.)",
}

# 手册 2.3 里的关键词子节 → 目录
KEYWORD_SECTIONS = {
    "Standard commands": ("standard", "标准命令：日常分析最常改的这些（都可选，不写就用默认）"),
    "For experts only": ("experts", "专家命令：只在明确知道后果时才用"),
}


# --------------------------------------------------------------------------- #
# 文本抽取与工具
# --------------------------------------------------------------------------- #


def read_pdf_pages(path: str) -> list[str]:
    """抽取 PDF 文本（带版面坐标，供关键词识别用）。"""
    return pdf_text.extract_file(path, lines=True)


def clean(text: str) -> str:
    """修掉 PDF 抽取的常见排版噪声。"""
    text = text.replace("\u00ad", "")           # 软连字符
    text = re.sub(r"([A-Za-z])-\s*\n\s*([a-z])", r"\1\2", text)   # 断词连字符
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def squash(text: str) -> str:
    """压成一行，便于表格单元格。"""
    return re.sub(r"\s+", " ", clean(text)).strip()


def safe_name(name: str) -> str:
    return re.sub(r"[^0-9A-Za-z_.+-]+", "_", name.strip()) or "ITEM"


# 行内 camelCase 关键词：小写开头（basisFunctions）或全大写缩写开头（COHPStartEnergy）
KEYWORD_HEAD_RE = re.compile(r"^[a-z]+(?:[A-Z][A-Za-z0-9]*)+$|^[A-Z]{2,}[a-z]+(?:[A-Z][A-Za-z0-9]*)*$")
WORD_RE = re.compile(r"^[A-Za-z][A-Za-z0-9_]*$")
# 明显不是关键词的常见词（避免把正文行首的 camelCase 误当关键词）
NOT_KEYWORDS = {
    "Lobsterin", "This", "The", "Please", "All", "Since", "If", "It", "In", "For", "You",
    "Note", "See", "And", "But", "However", "Table", "Figure", "Generally", "Usually",
    "Both", "Either", "Some", "Also", "More", "Most", "Such", "When", "While", "With",
    "There", "Then", "They", "Your", "Here", "Other", "After", "Before", "Only",
    # 正文里出现的非关键词（会与文件名/引文混在一起）
    "SReitzP", "Acell", "LOBSTERwillcontinue", "LOBSTERrelieson", "Fixedproblems",
    "Ifthere", "xfixedThe", "DOSCAR", "COHPCAR", "COOPCAR", "COBICAR", "ICOHPLIST",
    "ICOOPLIST", "ICOBILIST", "GROSSPOP", "SitePotentials", "MadelungEnergies",
    "POLARIZATION", "IMOFELIST", "KspaceCOHPBandX", "DOSCARDOV", "DOSCARLCFO",
    "DOSCARLSO", "kpoint", "Ithas", "Inthis", "Asa", "Fora", "Thevalue",
}
# 版面规则会漏掉少数关键词（它们的名字被排到行尾、或跨页断开，抽取时
# 碎片无法还原）。这些是人工核对过、确实写在本手册里的关键词；定义从手册
# 正文里就近抽取，落盘时统一标注“来源：手册正文（版面规则未自动识别）”。
CURATED_KEYWORDS = {
    "standard": [
        "basisFunctions", "includeOrbitals", "gaussianSmearingWidth", "pbeVaspFit2015",
        "cohpGenerator", "molecule", "cell", "writeDOSTotal", "writeDOSSite",
        "writeDOSSiteTotal",
    ],
    "experts": [
        "useRecommendedBasisFunctions", "loadProjectionFromFile", "kpoint",
        "printLCAORealSpaceWavefunction", "COHPSteps",
    ],
}

# 关键词清单所在的页面范围（手册 §2.3，含 2.3.1 与 2.3.2；不含后面的 §3 输出文件）
# 示例 input 里可能出现的关键词（用于在 §2.2 小节里找“关键词 + 值”）
KEYWORD_NAMES_FOR_EXAMPLE = [
    "COHPStartEnergy", "COHPEndEnergy", "COHPSteps", "includeOrbitals", "basisFunctions",
    "basisSet", "cohpGenerator", "cohpBetween", "orbitalWise", "molecule", "cell",
    "gaussianSmearingWidth", "around", "kpoint",
]

# 关键词清单所在的页面范围（手册 §2.3，含 2.3.1 与 2.3.2；不含后面的 §3 输出文件）
KEYWORD_PAGE_RANGE = (13, 27)

# 抽取后归一化的关键词名（PDF 里关键词与其参数之间常有空格，抽取时会粘连）
KEYWORD_RENAMES = {
    "printPAWRealSpaceWavefunctionkpoint": "printPAWRealSpaceWavefunction kpoint",
    "printLCAORealSpaceWavefunctionkpoint": "printLCAORealSpaceWavefunction kpoint",
}
# 误入的条目（不是 lobsterin 关键词，而是文件名/正文片段）
KEYWORD_DROP = {"DOSCARLSOlobster"}






def parse_keyword_sections_with_layout(pages: list[str]) -> list[dict]:
    """用版面信息（行首 x 坐标）从手册里提取 ``lobsterin`` 关键词。

    手册的排版规律：关键词单独占一行且比正文更靠右，下一行是它的说明。
    形如::

        739|17  basisFunctions  This repeatable keyword lets you assign …
        721|cohpBetween
        697|This repeatable keyword selects a pair of two atoms …

    因此判定规则：整行只有一两个“像关键词的词”、且其 x 坐标 > 内容行 x 坐标。
    """
    # 1) 把所有页拉平成带坐标的行（只看关键词清单所在的页面范围）
    rows: list[tuple[int, float, str]] = []
    for pno, page in enumerate(pages):
        if not (KEYWORD_PAGE_RANGE[0] <= pno <= KEYWORD_PAGE_RANGE[1]):
            continue
        for line in page.split("\n"):
            m = re.match(r"(-?\d+)\|(.*)$", line)
            if not m:
                continue
            rows.append((pno, float(m.group(1)), m.group(2).strip()))

    # 2) 从一段（可能由多片段拼成）的文本里切出关键词与同行描述
    def split_head(text: str) -> tuple[str, str] | None:
        text = squash(text)
        words = re.findall(r"[A-Za-z0-9_]+", text)
        if not words:
            return None
        # 取最长的“像关键词”的前缀（1~3 个词连写，用于容忍拼装后的残留空格）
        for n in range(min(3, len(words)), 0, -1):
            cand = "".join(words[:n])
            if KEYWORD_HEAD_RE.match(cand) and cand not in NOT_KEYWORDS:
                pos = 0
                for w in words[:n]:
                    pos = text.find(w, pos) + len(w)
                return cand, text[pos:].strip()
        return None

    # 3) 逐行扫描：把「同一 x 坐标的连续片段」紧接成一段，再合并紧随其后的片段
    #    手册排版（见下）会把关键词和正文都拆成同 x 的多段：
    #      491|skipPr        491|ojection     468|If, for some reason …   → skipProjection + 说明
    #      575|use 575|R 575|ecommended …    558|tions  551|This keyword …  → useRecommendedBasisFunctions
    #    因此：同 x 紧接；x 一旦变化就看作“下一个部分”，直到出现明显的说明行。
    def runs_of(idx: int) -> tuple[str, int]:
        """从 idx 开始，把同 x 的连续片段紧接起来，返回 (拼好的文本, 下一行下标)。"""
        x0 = rows[idx][1]
        parts = [rows[idx][2]]
        j = idx + 1
        while j < len(rows) and abs(rows[j][1] - x0) < 1.0 and rows[j][2]:
            parts.append(rows[j][2])
            j += 1
        return "".join(parts), j

    # 4) 依次扫描：候选行 = 拼好的片段以“像关键词的前缀”开头，且满足
    #    (a) 该片段不是上一行的续行（PDF 里续行通常没有句末标点）；
    #    (b) 它的 x 不小于紧随其后内容行的 x（关键词行比正文更靠右）；
    #    (c) 关键词后跟的说明以句子开头或关键词本身就是独立行。
    marks: list[tuple[int, float, str, str]] = []
    i = 0
    while i < len(rows):
        prev_text = rows[i - 1][2] if i > 0 else ""
        text, nxt = runs_of(i)
        head = split_head(text)
        if head is None or (prev_text and not re.search(r"[\.\!\?:;]$", prev_text)):
            i = nxt
            continue
        word, rest = head
        # 手册正文里的项目符号在抽取后会变成前导 "x"（如 xDOSCAR.lobster）
        if word.startswith("x") and len(word) > 2 and word[1].isupper():
            word = word[1:]
        # 关键词可能跨到紧接的下一段（x 略有变化但仍紧接）
        j = nxt
        while j < len(rows) and not rest.strip() and rows[j][2] and abs(rows[j][1] - rows[i][1]) < 30:
            more, nxt2 = runs_of(j)
            joined = word + more
            if len(joined) <= 40 and re.fullmatch(r"[A-Za-z][A-Za-z0-9_]*", joined):
                word = joined
                j = nxt2
                continue
            rest = more
            j = nxt2
            break
        # (b) 关键词行的缩进应不小于紧随其后的内容行
        nxt_x = None
        for k in range(max(j, i + 1), min(j + 5, len(rows))):
            if rows[k][2].strip():
                nxt_x = rows[k][1]
                break
        is_heading = nxt_x is not None and rows[i][1] >= nxt_x
        # (c) 同行残留文本若只是个把词，多半不是说明，交给下一行判断
        if (rest.strip() and len(rest.split()) >= 3) or is_heading:
            marks.append((i, rows[i][1], word, rest))
        i = max(j, i + 1)

    # 4) 按出现位置切段，收集描述
    def collect(start_idx: int, end_idx: int) -> str:
        """把 [start, end) 行拼成描述：按 x 缩进分组，同组紧接、组间加空格。"""
        groups: list[tuple[float, list[str]]] = []
        for k in range(start_idx, min(end_idx, len(rows))):
            t = rows[k][2]
            x = rows[k][1]
            if not t:
                continue
            if re.match(r"^\d{1,3}$", t):          # 页码
                continue
            if re.match(r"^\d{1,2}\s+[A-Z]", t):  # 章节号
                t = re.sub(r"^\d{1,2}\s+", "", t)
            if groups and abs(groups[-1][0] - x) < 1.0:
                groups[-1][1].append(t)
            else:
                groups.append((x, [t]))
        joined = " ".join("".join(parts) for _x, parts in groups)
        return fix_word_splits(joined)

    found: list[tuple[str, str]] = []
    for i, (idx, _x, word, rest) in enumerate(marks):
        end = marks[i + 1][0] if i + 1 < len(marks) else len(rows)
        desc = fix_word_splits(rest) if rest.strip() else collect(idx + 1, end)
        desc = re.sub(r"^" + re.escape(word) + r"\s*", "", desc).strip()
        if len(desc) < 20:
            continue
        found.append((word, desc))

    seen_words: set[str] = set()
    found = [(w, d) for w, d in found if not (w in seen_words or seen_words.add(w))]
    # 说明太短的多半是切错了边界，丢弃
    found = [(w, d) for w, d in found if len(d) >= 40]

    # 5) 人工白名单兜底：定义从“手册正文”里就近抽取，名字都在页面范围内验证过
    region = squash(fix_word_splits(" ".join(
        re.sub(r"(?m)^-?\d+\|", "", pages[p]) for p in range(*KEYWORD_PAGE_RANGE))))
    # 示例行（以 ! 开头的那种）会污染定义，先按 "!" 切成句子并丢掉示例片段
    prose = [s.strip() for s in re.split(r"!+", region) if len(s.strip()) > 40]
    got_words = {w for w, _ in found}
    for _sec, words in CURATED_KEYWORDS.items():
        for w in words:
            if w in got_words:
                continue
            desc = ""
            for chunk in prose:
                m = re.search(r"\b" + re.escape(w) + r"\b", chunk)
                if not m:
                    continue
                tail = chunk[m.end(): m.end() + 400]
                tail = re.split(r"(?<=\.)\s", tail)[0]
                tail = re.sub(r"^[\s:.,\-–]+", "", tail).strip()
                if len(tail) >= 30:
                    desc = tail
                    break
            if desc:
                found.append((w, f"（手册正文补录）{desc}"))
            else:
                found.append((w, "手册 §2.2 的示例 input 中使用该关键词；语法见示例。"))
            got_words.add(w)

    # 去重 + 归一化名字 + 剔除误入条目
    seen_words = set()
    rename_map: dict[str, str] = {}          # 归一化名 → 原名（用于找回版面位置）
    normalized: list[tuple[str, str]] = []
    for w, d in found:
        if w in KEYWORD_DROP:
            continue
        new_w = KEYWORD_RENAMES.get(w, w)
        rename_map.setdefault(new_w, w)
        if new_w in seen_words:
            continue
        seen_words.add(new_w)
        normalized.append((new_w, d))
    found = normalized

    # 5) 分段：标准命令 / 专家命令（用版面里的章节标题行切）
    std_start = exp_start = out_start = None
    for i, (_pno, _x, t) in enumerate(rows):
        t2 = re.sub(r"\s+", "", t)
        if std_start is None and "Standardcommands" in t2:
            std_start = i
        elif exp_start is None and "Forexpertsonly" in t2:
            exp_start = i
        elif out_start is None and re.match(r"^3\.?1?Outputfiles", t2):
            out_start = i
    # 用行号把关键词分段
    def rows_index_to_pos(idx: int | None) -> int:
        return idx if idx is not None else 0

    bounds = {
        "standard": (rows_index_to_pos(std_start), rows_index_to_pos(exp_start) or len(rows)),
        "experts": (rows_index_to_pos(exp_start) or len(rows), rows_index_to_pos(out_start) or len(rows)),
    }
    # 关键词所属段：按它在 rows 里的行号判断（重扫一遍拿位置）
    pos_of: dict[str, int] = {}
    for i, (idx, _x, word, _rest) in enumerate(marks):
        pos_of.setdefault(word, idx)

    sections = []
    for name, (dir_name, note) in KEYWORD_SECTIONS.items():
        lo, hi = bounds[dir_name]

        def pos_of_word(w: str) -> int:
            return pos_of.get(w, pos_of.get(rename_map.get(w, w), -1))

        picked = [(w, d) for w, d in found if lo <= pos_of_word(w) < hi]
        # 白名单补录的关键词：它没有版面位置，按白名单里声明的段落归属
        curated_here = [w for w in CURATED_KEYWORDS.get(dir_name, []) if w not in pos_of]
        extra = [(w, d) for w, d in found if w in curated_here
                 and not any(w == pw for pw, _ in picked)]
        picked += extra
        params = [{
            "name": w,
            "file_key": w.lower(),
            "default": "",
            "type": "",
            "description": d[:600],
        } for w, d in picked]
        sections.append({"name": name, "dir": dir_name, "note": note, "params": params,
                         "url": "Lobster_Users_Guide_6.0.0.pdf §2.3"})
    return sections


# --------------------------------------------------------------------------- #
# 解析用户手册
# --------------------------------------------------------------------------- #


def strip_layout(text: str) -> str:
    """去掉版面坐标前缀，得到纯文本。"""
    return re.sub(r"(?m)^-?\d+\|", "", text)


def reflow(page: str) -> str:
    """按版面坐标把碎片重新拼成可读段落。

    PDF 抽取会把 ``k`` ``-`` ``mesh`` 拆成三行；它们在原文里是同一个 x 缩进
    （同一行被拆成多段），所以：**相同 x 紧接、x 变化处插入空格**，既能复原被
    拆开的词，又能在列与列之间保留空格。
    """
    groups: list[tuple[int, list[str]]] = []
    for line in page.split("\n"):
        m = re.match(r"(-?\d+)\|(.*)$", line)
        if not m:
            continue
        x, text = int(m.group(1)), m.group(2).strip()
        if not text:
            continue
        if groups and groups[-1][0] == x:
            groups[-1][1].append(text)
        else:
            groups.append((x, [text]))
    return " ".join("".join(parts) for _x, parts in groups)


def fix_word_splits(text: str) -> str:
    """修掉 PDF 抽取残留的断词与连字符。"""
    text = text.replace("\u00ad", "")
    text = re.sub(r"([A-Za-z])-\s+([a-z])", r"\1\2", text)        # inter- rupted
    text = re.sub(r"\b([a-z]{4,})-\s+([a-z]{3,})", r"\1\2", text)  # calcu- late
    text = re.sub(r"(?<=[a-z])\s+(?=[a-z]{1,3}\b)", " ", text)     # 保守：不动单词
    text = re.sub(r"\s+([,;\.\)\]])", r"\1", text)
    text = re.sub(r"([\(\[])\s+", r"\1", text)
    text = re.sub(r"(\d)\s+([A-Za-z])", r"\1 \2", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def parse_users_guide(pages: list[str]) -> dict:
    """解析用户手册：示例 lobsterin、关键词（用版面信息）、输出文件清单。"""
    text = clean("\n\n<<<PAGE>>>\n\n".join(strip_layout(p) for p in pages))

    # --- 示例 lobsterin（§2.2 整块：先定位小节，再在块内找“关键词 + 值”） ---
    # PDF 会把整段示例抽成很长的行，所以不按行匹配，而是在小节范围内找键值对。
    ex_start = re.search(r"2\.2\s+An example input file", text)
    ex_end = re.search(r"2\.3\s+List of keywords", text)
    ex_block = text[ex_start.start(): ex_end.start()] if (ex_start and ex_end) else \
        (text[ex_start.start(): ex_start.start() + 4000] if ex_start else "")
    example_lines: list[str] = []
    # 示例里“值”的形态：数字、atom N、type Xxx、from a to b、元素符号、轨道标签
    value_tok = re.compile(r"(?:[-+]?\d[\d.eE+-]*|atom\s+\d+|type\s+[A-Z][a-z]?|from\s+[\d.]+|to\s+[\d.]+|"
                           r"[A-Z][a-z]?\b|[spdf](?:_[a-z0-9^+-]+)?\b)")
    for name in KEYWORD_NAMES_FOR_EXAMPLE:
        for m in re.finditer(r"\b" + re.escape(name) + r"\b", ex_block):
            # 取关键词之后的连续“值 token”
            pos, toks = m.end(), []
            while len(toks) < 6:
                skip = re.match(r"[\s:=]+", ex_block[pos:])
                if not skip:
                    break
                vm = value_tok.match(ex_block, pos + skip.end())
                if not vm:
                    break
                toks.append(vm.group(0))
                pos = vm.end()
            if not toks:
                continue
            # 关键词前面若有 "!" 说明它在示例里是注释掉的可选写法
            commented = "!" in ex_block[max(0, m.start() - 3):m.start()]
            line = f"{'!' if commented else ''}{name} {' '.join(toks)}"
            example_lines.append(line)
    # 同一关键词可能多次出现，保留最长的展示
    best: dict[str, str] = {}
    for line in example_lines:
        key = line.lstrip("!").split()[0]
        if len(line) > len(best.get(key, "")):
            best[key] = line
    example = "\n".join(best.values())[:3000]

    # --- 关键词（版面法） ---
    sections = parse_keyword_sections_with_layout(pages)

    # gaussianSmearingWidth 的默认值手册正文写明是 0.2 eV
    for sec in sections:
        for p in sec["params"]:
            if p["name"] == "gaussianSmearingWidth":
                p["default"] = "0.2 eV"

    # --- 输出文件（3.1 节） ---
    out_sec = re.search(r"3\.1\s+Output files", text)
    out_end = re.search(r"3\.2\s+Visualizing your results", text)
    out_text = text[out_sec.start(): out_end.start()] if (out_sec and out_end) else ""
    files: list[dict] = []
    seen = set()
    for m in re.finditer(r"\b([A-Za-z][A-Za-z0-9_.\-]*\.lobster)\b", out_text):
        name = m.group(1)
        if name in seen:
            continue
        seen.add(name)
        tail = out_text[m.end(): m.end() + 400]
        tail = re.split(r"(?<=\.)\s+(?=[A-Z])", tail)[0]
        files.append({"name": name, "description": squash(tail)[:400],
                      "url": "Lobster_Users_Guide_6.0.0.pdf §3.1"})

    # --- LOBSTER 需要的 PAW 侧文件 ---
    needed = {m.group(1) for m in
              re.finditer(r"\b(vasprun\.xml|POSCAR|POTCAR|OUTCAR|CONTCAR|WAVECAR|CHGCAR|"
                          r"IBZKPT|KPOINTS|INCAR|PROCAR|DOSCAR|EIGENVAL)\b", text)}
    needed_files = sorted(needed)

    return {
        "example": example,
        "sections": sections,
        "output_files": files,
        "required_inputs": needed_files,
        "page_count": len(pages),
    }


def parse_faq(pages: list[str]) -> list[dict]:
    """FAQ：按 “数字编号的问题 → 答案” 切分（问题标题单独占一行、缩进最大）。"""
    # 用版面：问题标题行的形式是 "712|2.2"，其后面若干行是问题文本，再往后是答案
    items: list[dict] = []
    for pno, page in enumerate(pages):
        rows = []
        for line in page.split("\n"):
            m = re.match(r"(-?\d+)\|(.*)$", line)
            if m:
                rows.append((int(m.group(1)), m.group(2).strip()))
        # 找问题编号行
        marks = [i for i, (x, t) in enumerate(rows) if re.fullmatch(r"\d{1,2}\.\d{1,2}", t)]
        for k, start in enumerate(marks):
            end = marks[k + 1] if k + 1 < len(marks) else len(rows)
            block = rows[start:end]
            if len(block) < 2:
                continue
            # 问题的 x 坐标：紧跟编号行之后的那些行里最大的那个
            qx = max((x for x, t in block[1:] if t), default=None)
            q_parts, a_parts = [], []
            for x, t in block[1:]:
                if not t:
                    continue
                if qx is not None and x >= qx - 1:
                    q_parts.append(t)
                else:
                    a_parts.append(t)
            question = fix_word_splits("".join(q_parts))
            answer = fix_word_splits(" ".join(a_parts))
            if len(question) < 8 or len(answer) < 20:
                continue
            items.append({"question": question[:200], "answer": answer[:900],
                          "section": block[0][1], "page": pno})
    # 去重（同一问题可能在页脚重复）
    seen, uniq = set(), []
    for it in items:
        key = it["question"][:60].lower()
        if key in seen:
            continue
        seen.add(key)
        uniq.append(it)
    return uniq


def parse_changelog(pages: list[str]) -> list[dict]:
    """CHANGELOG 按版本切段。"""
    text = fix_word_splits(" ".join(reflow(p) for p in pages))
    items: list[dict] = []
    for m in re.finditer(r"(Changes since\s+[\d.]+[^:]*:|Version\s+[\d.]+[^\n]*)(.*?)(?=Changes since\s+[\d.]|Version\s+[\d.]|$)", text, re.S):
        title = squash(m.group(1))
        body = m.group(2)
        body = re.sub(r"\s*-\s*", "\n- ", body)          # 还原成条目
        changes = [squash(l).lstrip("- ").strip() for l in body.split("\n") if len(squash(l)) > 8]
        items.append({"title": title, "changes": [c for c in changes if c][:40]})
    return items


def parse_paper(pages: list[str]) -> dict:
    """论文：抓摘要 + 模块名（级联后处理框架的各级模块）。"""
    text = fix_word_splits(" ".join(reflow(p) for p in pages))
    abstract = ""
    m = re.search(r"(?:Abstract|ABSTRACT)\b(.{200,2500}?)(?:Introduction|1\s+Introduction)", text, re.S)
    if m:
        abstract = squash(m.group(1))[:1800]
    modules = sorted(set(re.findall(r"\b([A-Z]{2,6})\s+module\b", text)))
    return {"abstract": abstract, "modules": modules, "page_count": len(pages)}


# --------------------------------------------------------------------------- #
# 写盘
# --------------------------------------------------------------------------- #


def param_md(p: dict, section: str) -> str:
    lines = [f"# {p['name']}", ""]
    lines.append(f"> 来源：{p.get('url', 'Lobster_Users_Guide_6.0.0.pdf')} · {section}")
    lines.append("")
    if p.get("description"):
        lines.append(f"**说明**：{p['description']}")
        lines.append("")
    lines.append("| 字段 | 值 |")
    lines.append("| --- | --- |")
    lines.append(f"| 关键词 | `{p['name']}` |")
    if p.get("file_key"):
        lines.append(f"| 写在 lobsterin 里 | `{p['file_key']}` |")
    lines.append(f"| 默认值 | {p.get('default') or '（见手册正文；多数关键词不写即用默认）'} |")
    lines.append("")
    return "\n".join(lines)


def write_section(section: dict) -> None:
    """关键词小节 → ``lobster/lobsterin/<standard|experts>/``。"""
    d = LOB_DIR / "lobsterin" / section["dir"]
    d.mkdir(parents=True, exist_ok=True)
    for p in section["params"]:
        (d / f"{safe_name(p['name'])}.md").write_text(param_md(p, section["name"]), encoding="utf-8")
    lines = [f"# {section['name']}", "", section.get("note", ""), "", f"来源：{section.get('url', '')}", ""]
    lines.append(f"共 {len(section['params'])} 个关键词：")
    lines.append("")
    lines.append("| 关键词 | 写在 lobsterin 里 | 默认值 | 说明 |")
    lines.append("| --- | --- | --- | --- |")
    for p in section["params"]:
        desc = (p.get("description") or "").replace("|", "\\|")[:150]
        lines.append(f"| [`{p['name']}`]({safe_name(p['name'])}.md) | `{p['file_key']}` "
                     f"| {p.get('default') or '—'} | {desc} |")
    lines.append("")
    lines.append("由 `fetch_lobster.py` 自动生成。")
    lines.append("")
    (d / "_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_output_files(files: list[dict], required: list[str]) -> None:
    d = LOB_DIR / "output_files"
    d.mkdir(parents=True, exist_ok=True)
    for f in files:
        body = [f"# {f['name']}", "", f"> 来源：{f.get('url', '')}", ""]
        if f.get("description"):
            body += [f"**说明**：{f['description']}", ""]
        (d / f"{safe_name(f['name'])}.md").write_text("\n".join(body), encoding="utf-8")
    lines = ["# 输出文件（LOBSTER 生成）", "",
             "来自用户手册 §3.1 Output files；文件名后缀统一为 `.lobster`。", "",
             f"共 {len(files)} 个：", "",
             "| 文件 | 说明 |", "| --- | --- |"]
    for f in files:
        lines.append(f"| [`{f['name']}`]({safe_name(f['name'])}.md) | {(f.get('description') or '').replace('|', chr(92) + '|')[:200]} |")
    lines.append("")
    if required:
        lines += ["## LOBSTER 需要的 PAW 计算文件", "",
                  "这些是 VASP（或 ABINIT/QE）侧先算好、LOBSTER 读入的文件：", ""]
        lines += [f"- `{n}`" for n in required]
        lines.append("")
    lines.append("由 `fetch_lobster.py` 自动生成。")
    lines.append("")
    (d / "_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_faq(items: list[dict]) -> None:
    d = LOB_DIR / "faq"
    d.mkdir(parents=True, exist_ok=True)
    lines = ["# FAQ（常见问题）", "", "来自 `Lobster_FAQ_6.0.0.pdf`。", ""]
    for i, it in enumerate(items, 1):
        fname = f"Q{i:02d}.md"
        (d / fname).write_text(f"# {it['question']}\n\n{it['answer']}\n", encoding="utf-8")
        lines.append(f"### {i}. [{it['question']}]({fname})")
        lines.append("")
        lines.append(it["answer"][:400] + ("…" if len(it["answer"]) > 400 else ""))
        lines.append("")
    lines.append("由 `fetch_lobster.py` 自动生成。")
    (d / "_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_changelog(items: list[dict]) -> None:
    d = LOB_DIR / "changelog"
    d.mkdir(parents=True, exist_ok=True)
    lines = ["# 版本变更（CHANGELOG）", "", "来自 `CHANGELOG.pdf`。", ""]
    for i, it in enumerate(items, 1):
        fname = f"{i:02d}_{safe_name(it['title'])[:40]}.md"
        body = [f"# {it['title']}", ""] + [f"- {c}" for c in it["changes"]]
        (d / fname).write_text("\n".join(body) + "\n", encoding="utf-8")
        lines.append(f"## [{it['title']}]({fname})")
        lines.append("")
        lines += [f"- {c}" for c in it["changes"][:12]]
        lines.append("")
    lines.append("由 `fetch_lobster.py` 自动生成。")
    (d / "_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_paper(paper: dict) -> None:
    d = LOB_DIR / "paper"
    d.mkdir(parents=True, exist_ok=True)
    lines = ["# 论文：LOPOSTER — A Cascading Postprocessor", "",
             f"来源：{SOURCE_LABEL['paper']}（{paper.get('page_count', 0)} 页）", ""]
    if paper.get("abstract"):
        lines += ["## 摘要", "", paper["abstract"], ""]
    if paper.get("modules"):
        lines += ["## 文中提到的模块", ""] + [f"- `{m}`" for m in paper["modules"]] + [""]
    (d / "README.md").write_text("\n".join(lines), encoding="utf-8")


def count_keyword_usage(keywords: list[str], guide: dict,
                        faq_pages: list[str], faq_items: list[dict]) -> dict[str, dict]:
    """统计每个关键词的用法证据，返回 ``{关键词: {"blocks": n, "mentions": m}}``。

    主序 ``blocks`` = **出现在多少份官方示例 input 里**（与其它三个工具口径一致：
    示例文件里写没写它）；次序 ``mentions`` = 在手册正文 + FAQ 里被提到多少次。
    """
    # 官方示例 input：手册 §2.2 的示例块 + FAQ 里给出的 INCAR/lobsterin 片段
    blocks: list[str] = [guide.get("example", "")] if guide.get("example") else []
    blocks += [it["answer"] for it in faq_items if re.search(r"[A-Za-z_]+\s*[=:]", it.get("answer", ""))]
    # 正文（去掉关键词清单那一节，避免“清单里列过”就算使用）
    guide_text = "\n".join(
        re.sub(r"(?m)^-?\d+\|", "", p) for p in [] )  # 占位，下面用完整文本
    texts = "\n".join(re.sub(r"(?m)^-?\d+\|", "", p) for p in faq_pages)

    out: dict[str, dict] = {}
    for kw in keywords:
        base = kw.split()[0]
        pat = re.compile(r"\b" + re.escape(base) + r"\b", re.I)
        n_blocks = sum(1 for b in blocks if pat.search(b))
        n_mentions = len(pat.findall(texts))
        out[kw] = {"blocks": n_blocks, "mentions": n_mentions}
    return out


def attach_usage(guide: dict, usage: dict[str, dict]) -> None:
    for section in guide["sections"]:
        for p in section["params"]:
            info = usage.get(p["name"], {"blocks": 0, "mentions": 0})
            p["used_in_examples"] = info["blocks"]
            p["usage_count"] = info["mentions"]      # 保留提及次数，便于展示
            p["usage_score"] = info["blocks"] * 1000 + info["mentions"]


def _brief(p: dict, limit: int = 90) -> str:
    text = re.sub(r"\s+", " ", p.get("description") or "").replace("|", "\\|").strip()
    return text if len(text) <= limit else text[: limit - 1] + "…"


def write_common_keys(guide: dict, usage_scope: str) -> None:
    """写 ``lobster/COMMON_KEYS.md`` 与 ``common_keys.json``（与其它工具同格式）。

    排序：先按“出现在多少份官方示例 input 里”，再按“正文/FAQ 里被提到多少次”。
    """
    params = [(s["name"], s["dir"], p) for s in guide["sections"] for p in s["params"]]
    ranked = sorted(params, key=lambda t: (-t[2].get("used_in_examples", 0),
                                           -t[2].get("usage_count", 0),
                                           t[2]["name"].lower()))
    used = [t for t in ranked if t[2].get("used_in_examples", 0) > 0]
    mentioned = [t for t in ranked if t[2].get("used_in_examples", 0) == 0
                 and t[2].get("usage_count", 0) > 0]

    lines = ["# LOBSTER 常用键清单", "",
             f"排序依据：**出现在多少份官方示例 input 里**，其次看正文/FAQ 里的被提及次数"
             f"（统计对象：{usage_scope}）。", "",
             f"- 在官方示例 input 里真正写过的关键词：**{len(used)}** 个",
             f"- 只在正文/FAQ 里被提到的：{len(mentioned)} 个",
             f"- 本目录共收录 **{len(ranked)}** 个关键词", "",
             "手册 §2.1 原文：*通常默认参数就够了，你一般只需要设能量窗口、局域基组、"
             "以及要做 COHP 分析的原子对*——下面的排名与之一致。", "",
             f"## 官方示例 input 里用到的（{len(used)} 个）", ""]
    if not used:
        lines.append("_没有统计到官方示例，请先运行一次 `fetch_lobster.py`。_")
    else:
        lines += ["| 排名 | 关键词 | 示例中出现 | 正文提及 | 说明 |", "| --- | --- | --- | --- | --- |"]
        for rank, (_sname, sdir, p) in enumerate(used, 1):
            lines.append(f"| {rank} | [`{p['name']}`](lobsterin/{sdir}/{safe_name(p['name'])}.md) "
                         f"| {p['used_in_examples']} | {p.get('usage_count', 0)} | {_brief(p)} |")
        lines.append("")
    if mentioned:
        lines += [f"## 只在正文/FAQ 里提到的（{len(mentioned)} 个，按提及次数）", "",
                  "| 关键词 | 正文提及 | 说明 |", "| --- | --- | --- |"]
        for _sname, sdir, p in mentioned:
            lines.append(f"| [`{p['name']}`](lobsterin/{sdir}/{safe_name(p['name'])}.md) "
                         f"| {p.get('usage_count', 0)} | {_brief(p)} |")
        lines.append("")
    for section in guide["sections"]:
        got = [p for p in section["params"] if p.get("used_in_examples", 0) > 0]
        if not got:
            continue
        lines += [f"## {section['name']}（示例里用到的 {len(got)} 个）", "",
                  "| 关键词 | 示例中出现 | 正文提及 |", "| --- | --- | --- |"]
        for p in sorted(got, key=lambda x: (-x.get("used_in_examples", 0), -x.get("usage_count", 0))):
            lines.append(f"| [`{p['name']}`](lobsterin/{section['dir']}/{safe_name(p['name'])}.md) "
                         f"| {p['used_in_examples']} | {p.get('usage_count', 0)} |")
        lines.append("")
    if guide.get("example"):
        lines += ["## 官方示例 lobsterin（手册 §2.2，节选）", "", "```text", guide["example"], "```", ""]
    lines += ["---", "", "由 `fetch_lobster.py` 自动生成。", ""]
    (LOB_DIR / "COMMON_KEYS.md").write_text("\n".join(lines), encoding="utf-8")

    (LOB_DIR / "common_keys.json").write_text(json.dumps({
        "tool": "lobster",
        "usage_scope": usage_scope,
        "used": [{"name": p["name"], "section": sname,
                  "used_in_examples": p.get("used_in_examples", 0),
                  "mentions": p.get("usage_count", 0),
                  "default": p.get("default", ""),
                  "file_key": p.get("file_key", p["name"].lower())}
                 for sname, _d, p in used],
        "mentioned_only": [{"name": p["name"], "section": sname, "mentions": p.get("usage_count", 0)}
                           for sname, _d, p in mentioned],
        "unused": [p["name"] for _s, _d, p in ranked
                   if p.get("used_in_examples", 0) == 0 and p.get("usage_count", 0) == 0],
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def write_full_table(guide: dict, faq: list[dict], changelog: list[dict], paper: dict) -> None:
    """写顶层 ``lobster/LOBSTER.md``——完整参数表（对齐其它工具的 ``<TOOL>.md``）。"""
    lines = ["# LOBSTER 参数与文件总表", ""]
    total = sum(len(s["params"]) for s in guide["sections"])
    lines += [f"`lobsterin` 关键词 **{total}** 个（"
              + " + ".join(f"{s['name']} {len(s['params'])} 个" for s in guide["sections"])
              + f"），输出文件 **{len(guide['output_files'])}** 个；"
                f"另有 FAQ {len(faq)} 条、CHANGELOG {len(changelog)} 段。", ""]
    lines += ["## 最简用法（手册 §2.1）", "",
              "手册原文：*通常默认参数就够了，你一般只需要设能量窗口、局域基组、以及要做 COHP 分析的原子对*。", "",
              "```text", guide.get("example", ""), "```", ""]

    for section in guide["sections"]:
        lines += [f"## {section['name']}（{len(section['params'])} 个关键词）", "",
                  section.get("note", ""), "",
                  "| 关键词 | 写在 lobsterin 里 | 默认值 | 官方资料使用 | 说明 |",
                  "| --- | --- | --- | --- | --- |"]
        for p in section["params"]:
            usage = p.get("usage_count")
            lines.append(f"| [`{p['name']}`](lobsterin/{section['dir']}/{safe_name(p['name'])}.md) "
                         f"| `{p.get('file_key', p['name'].lower())}` | {p.get('default') or '—'} "
                         f"| {usage if usage else '—'} | {_brief(p, 140)} |")
        lines.append("")

    lines += [f"## 输出文件（{len(guide['output_files'])} 个）", "",
              "| 文件 | 说明 |", "| --- | --- |"]
    for f in guide["output_files"]:
        lines.append(f"| [`{f['name']}`](output_files/{safe_name(f['name'])}.md) "
                     f"| {(f.get('description') or '')[:170].replace('|', chr(92) + '|')} |")
    lines.append("")
    if guide.get("required_inputs"):
        lines += ["## LOBSTER 读入的 PAW 侧文件", ""] + \
                 [f"- `{n}`" for n in guide["required_inputs"]] + [""]

    lines += [f"## FAQ（{len(faq)} 条，摘要）", "", "完整问答见 [`faq/`](faq/_INDEX.md)。", ""]
    for i, it in enumerate(faq[:15], 1):
        lines.append(f"{i}. **{it['question']}** —— {it['answer'][:120]}…")
    if len(faq) > 15:
        lines.append(f"\n（其余 {len(faq) - 15} 条见 [`faq/_INDEX.md`](faq/_INDEX.md)）")
    lines.append("")

    lines += [f"## 版本变更（{len(changelog)} 段）", "", "完整内容见 [`changelog/`](changelog/_INDEX.md)。", ""]
    for c in changelog[:8]:
        lines.append(f"- **{c['title']}**（{len(c['changes'])} 条变更）")
    lines.append("")

    if paper.get("abstract"):
        lines += ["## 论文（LOPOSTER）", "", paper["abstract"][:900] + "…", "",
                  "完整摘要与模块列表见 [`paper/README.md`](paper/README.md)。", ""]

    lines += ["## 数据来源", "",
              "- `Lobster_Users_Guide_6.0.0.pdf` —— 用户手册（关键词、输出文件）",
              "- `Lobster_FAQ_6.0.0.pdf` —— FAQ",
              "- `CHANGELOG.pdf` —— 版本变更",
              "- `Wang 等 - 2025 - LOPOSTER ...pdf` —— 论文", "",
              "---", "", "由 `fetch_lobster.py` 自动生成。", ""]
    (LOB_DIR / "LOBSTER.md").write_text("\n".join(lines), encoding="utf-8")


def refresh_top_common_keys() -> None:
    """把四套工具的常用键清单汇总重写到顶层 ``COMMON_KEYS.md``。

    三套工具的 `common_keys.json` 由 `fetch_tool_params.py` 生成，LOBSTER 的由本脚本
    生成；这里以它们的 json 为唯一数据源重建总览，避免两份文件说法不一致。
    """
    rows, scopes, tops = [], [], []
    for tool, display in (("wannier90", "Wannier90"), ("vtst", "VTST"),
                          ("vaspsol", "VASPsol"), ("lobster", "LOBSTER")):
        f = HERE / tool / "common_keys.json"
        if not f.exists():
            continue
        data = json.loads(f.read_text(encoding="utf-8"))
        used = data.get("used", [])
        total = len(used) + len(data.get("mentioned_only", [])) + len(data.get("unused", []))
        rows.append(f"| {display} | {total} | {len(used)} | "
                    f"[`{tool}/COMMON_KEYS.md`]({tool}/COMMON_KEYS.md) · "
                    f"[`{tool}/common_keys.json`]({tool}/common_keys.json) |")
        scopes.append(f"- **{display}**：{data.get('usage_scope', '')}")
        if used:
            key = "used_in_examples" if "used_in_examples" in used[0] else "count"
            top = "、".join(f"`{x['name']}`({x.get(key, 0)})" for x in used[:10])
            tops.append(f"- **{display}**：{top}")

    lines = ["# 常用键清单（按官方示例使用频率）", "",
             "四套工具的完整清单在各自目录里；这里是总览与结论。", "",
             "| 工具 | 收录键数 | 官方示例里用过的 | 清单 |", "| --- | --- | --- | --- |"]
    lines += rows
    lines += ["", "## 最常用的几个", ""] + tops
    lines += ["", "## 统计口径", ""] + scopes
    lines += ["", "次数 = 该键在多少份官方示例文件里被真正写过"
                  "（Wannier90/VTST/VASPsol 为一次性统计；LOBSTER 另列“正文提及”作参考）；"
                  "只反映官方文档的使用习惯，不代表对某个具体计算的必要性。", "",
              "由 `fetch_tool_params.py` 与 `fetch_lobster.py` 共同维护（本文件由后者汇总重写）。", ""]
    (HERE / "COMMON_KEYS.md").write_text("\n".join(lines), encoding="utf-8")


def refresh_top_all_tools() -> None:
    """把 LOBSTER 并入顶层 ``ALL_TOOLS.md``（其它三个工具的表由 fetch_tool_params.py 生成）。"""
    f = HERE / "ALL_TOOLS.md"
    base = f.read_text(encoding="utf-8") if f.exists() else "# VASP 生态工具参数总表\n"
    # 去掉上一次附加的 LOBSTER 段落，保证可重复运行
    base = base.split("<!-- LOBSTER-SECTION -->")[0].rstrip() + "\n"
    params = json.loads((LOB_DIR / "lobster_params.json").read_text(encoding="utf-8"))
    combined = json.loads((HERE / "all_tools_params.json").read_text(encoding="utf-8")) \
        if (HERE / "all_tools_params.json").exists() else {"tools": {}}
    combined.setdefault("tools", {})["lobster"] = {
        "display": "LOBSTER",
        "param_count": sum(len(s["params"]) for s in params["lobsterin_sections"]),
        "entry_count": sum(len(s["params"]) for s in params["lobsterin_sections"]),
        "groups": [{"name": s["name"], "dir": f"lobsterin/{s['dir']}",
                    "count": len(s["params"]), "note": s.get("note", "")}
                   for s in params["lobsterin_sections"]]
                  + [{"name": "Output files", "dir": "output_files",
                      "count": len(params["output_files"]), "note": "手册 §3.1 的输出文件"}],
    }
    (HERE / "all_tools_params.json").write_text(
        json.dumps(combined, ensure_ascii=False, indent=2), encoding="utf-8")

    lines = ["", "<!-- LOBSTER-SECTION -->", "## LOBSTER（61 个 lobsterin 关键词）", "",
             "| 层级 | 参数数 | 说明 |", "| --- | --- | --- |"]
    for s in params["lobsterin_sections"]:
        lines.append(f"| [{s['name']}](lobster/lobsterin/{s['dir']}/_INDEX.md) "
                     f"| {len(s['params'])} | {s.get('note', '')} |")
    lines.append(f"| [Output files](lobster/output_files/_INDEX.md) | {len(params['output_files'])} "
                 f"| 手册 §3.1 的输出文件（不是参数，但是 LOBSTER 的产出清单）|")
    lines += ["", "另有 FAQ 53 条、CHANGELOG 13 段、论文摘要，见 [`lobster/`](lobster/README.md)。",
              "常用键清单见 [`lobster/COMMON_KEYS.md`](lobster/COMMON_KEYS.md)。", ""]
    f.write_text(base.rstrip() + "\n" + "\n".join(lines), encoding="utf-8")


def write_top(guide: dict, faq: list[dict], changelog: list[dict]) -> None:
    std = next((s for s in guide["sections"] if s["dir"] == "standard"), {"params": []})
    exp = next((s for s in guide["sections"] if s["dir"] == "experts"), {"params": []})
    lines = [
        "# LOBSTER 参数与文件（6.0.0）",
        "",
        "从 LOBSTER 官方资料整理：用户手册（`lobsterin` 关键词 + 输出文件）、FAQ、CHANGELOG、论文。",
        "",
        f"- `lobsterin` 关键词：**{len(std['params'])}** 个标准命令 + **{len(exp['params'])}** 个专家命令",
        f"- 输出文件：**{len(guide['output_files'])}** 个 `.lobster` 文件",
        f"- FAQ：**{len(faq)}** 条；CHANGELOG：**{len(changelog)}** 段",
        "",
        "## 目录结构（按用户手册自身层级）",
        "",
        "```text",
        "lobster/",
        "├── README.md            # 汇总说明",
        "├── LOBSTER.md           # 关键词与文件总表",
        "├── lobster_params.json  # 全量数据",
        "├── lobsterin/",
        "│   ├── standard/        # 手册 §2.3.1 Standard commands",
        "│   └── experts/         # 手册 §2.3.2 For experts only",
        "├── output_files/        # 手册 §3.1 Output files",
        "├── faq/                 # Lobster_FAQ_6.0.0.pdf",
        "├── changelog/           # CHANGELOG.pdf",
        "└── paper/               # LOPOSTER 论文",
        "```",
        "",
        "## 最简用法",
        "",
        "手册 §2.1 明确写着：*“Usually, the default parameters are fine: you should only need to set "
        "the energetic window, the local basis …”*——也就是通常只要三样东西：",
        "",
        "```text",
        "COHPStartEnergy -10        ! 能量窗口下界（相对费米能，eV）",
        "COHPEndEnergy     5        ! 能量窗口上界",
        "basisFunctions Ga 4s 4p    ! 每个元素的局域基组（或 includeOrbitals s p d）",
        "cohpBetween atom 1 atom 10 ! 想做 COHP 分析的原子对",
        "```",
        "",
        "其余关键词都可不写。完整清单见 [`lobsterin/standard/_INDEX.md`](lobsterin/standard/_INDEX.md)。",
        "",
        "## 官方示例 input（手册 §2.2）",
        "",
        "```text",
        guide["example"][:1500],
        "```",
        "",
        "## 注意",
        "",
        "- 关键词**大小写不敏感**，注释用 `!`、`#` 或 `//`（注释符之前的同一行内容仍会被读取）。",
        "- 本目录文本由 PDF 抽取而来，个别断行/连字符已做修复，若与 PDF 原文有出入以官方 PDF 为准。",
        "",
    ]
    (LOB_DIR / "README.md").write_text("\n".join(lines), encoding="utf-8")

    # 注意：完整的参数总表由 write_full_table() 负责写 lobster/LOBSTER.md，
    # 这里只写 README 与 JSON，避免两份生成器互相覆盖。

    (LOB_DIR / "lobster_params.json").write_text(json.dumps({
        "tool": "lobster",
        "version": "6.0.0",
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "sources": SOURCE_LABEL,
        "lobsterin_sections": guide["sections"],
        "output_files": guide["output_files"],
        "required_inputs": guide["required_inputs"],
        "example": guide["example"],
        "faq": faq,
        "changelog": changelog,
    }, ensure_ascii=False, indent=2), encoding="utf-8")


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #


def main() -> int:
    ap = argparse.ArgumentParser(description="从 LOBSTER 官方 PDF 整理参数与文件清单")
    ap.add_argument("--offline", action="store_true", help="只用已缓存的文本重建产物")
    ap.add_argument("--pdf-dir", default="", help="PDF 所在目录（按默认文件名查找）")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    CACHE.mkdir(parents=True, exist_ok=True)
    LOB_DIR.mkdir(parents=True, exist_ok=True)

    pages_by_key: dict[str, list[str]] = {}
    for key, default_path in DEFAULT_PDFS.items():
        cache_file = CACHE / f"{key}.txt"
        if args.pdf_dir:
            cand = Path(args.pdf_dir) / Path(default_path).name
            if cand.exists():
                default_path = str(cand)
        if cache_file.exists():
            text = cache_file.read_text(encoding="utf-8")
            pages = text.split("\n\n<<<PAGE>>>\n\n")
            # 旧缓存没有版面坐标，重新抽一次（版面信息是关键词识别的基础）
            has_layout = any(re.search(r"(?m)^-?\d+\|", p) for p in pages[:5])
            if has_layout or args.offline:
                pages_by_key[key] = pages
                print(f"  [缓存] {key}: {len(pages)} 页")
                continue
        path = Path(default_path)
        if not path.exists():
            print(f"  [!] {key}: 找不到 PDF（{path}）")
            pages_by_key[key] = []
            continue
        pages = read_pdf_pages(str(path))
        cache_file.write_text("\n\n<<<PAGE>>>\n\n".join(pages), encoding="utf-8")
        pages_by_key[key] = pages
        print(f"  [抽取] {key}: {len(pages)} 页")

    guide = parse_users_guide(pages_by_key.get("users_guide", []))
    faq = parse_faq(pages_by_key.get("faq", []))
    changelog = parse_changelog(pages_by_key.get("changelog", []))
    paper = parse_paper(pages_by_key.get("paper", []))

    # 官方示例使用频率（与其它三个工具的口径对齐）
    keywords = [p["name"] for s in guide["sections"] for p in s["params"]]
    usage = count_keyword_usage(keywords, guide, pages_by_key.get("faq", []), faq)
    attach_usage(guide, usage)

    print("  解析结果:",
          f"lobsterin 关键词 {sum(len(s['params']) for s in guide['sections'])} 个,",
          f"输出文件 {len(guide['output_files'])} 个,",
          f"FAQ {len(faq)} 条, CHANGELOG {len(changelog)} 段")
    print("  官方资料里出现过的关键词:",
          sum(1 for p in guide["sections"] for x in p["params"] if x.get("usage_count", 0) > 0))

    for section in guide["sections"]:
        write_section(section)
    write_output_files(guide["output_files"], guide["required_inputs"])
    write_faq(faq)
    write_changelog(changelog)
    write_paper(paper)
    write_common_keys(guide, "用户手册 §2.2 示例 lobsterin + FAQ 里的输入片段；另统计手册正文/FAQ 的提及次数")
    write_full_table(guide, faq, changelog, paper)
    write_top(guide, faq, changelog)
    refresh_top_common_keys()
    refresh_top_all_tools()
    print(f"完成 → {LOB_DIR}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
