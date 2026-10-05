#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
fetch_tool_params.py
====================

抓取三套常用 VASP 生态工具（Wannier90 / VTST / VASPsol）的**官方参数文档**，
按各自官方的层级结构整理成本地数据集，输出到 ``vasp_tools_params/``。

数据来源
--------
* Wannier90 : https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/
              https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/
              （层级 = 官方 Keyword List 的 System / Job Control / Disentanglement /
                Wannierise / Plot / Transport 等小节）
* VTST      : https://henkelmangroup.github.io/vtsttools/
              （层级 = 官方的方法族：NEB / Dimer / Lanczos / Optimizers / Dynamical Matrix）
* VASPsol   : https://github.com/VASPsol/VASPsol（README）
              https://github.com/henniggroup/VASPsol（USAGE.md，原始版）
              （层级 = 官方 README 的小节：General / Cavity definition /
                Solvent specification / Electrolyte specification / Constant potential）

产物
----
::

    vasp_tools_params/
    ├── README.md                     # 总说明
    ├── ALL_TOOLS.md                  # 三套工具参数总表
    ├── all_tools_params.json         # 汇总索引（不含正文）
    ├── wannier90/
    │   ├── wannier90_params.json     # 全量数据（含正文）
    │   ├── WANNIER90.md              # 参数总表（按官方小节分组）
    │   ├── seedname_win/             # ← 层级目录：官方 Keyword List 分类
    │   │   ├── _INDEX.md
    │   │   └── NUM_WANN.md           # ← 每个参数一份文件
    │   ├── disentanglement/ …
    │   └── postw90/ …                # postw90.x 的参数
    ├── vtst/
    │   ├── vtst_params.json
    │   ├── VTST.md
    │   ├── neb/{_INDEX.md,ICHAIN.md,LCLIMB.md,…}
    │   ├── dimer/ …  lanczos/ …  optimizers/ …  dymmat/ …
    └── vaspsol/
        ├── vaspsol_params.json
        ├── VASPSOL.md
        ├── general/{_INDEX.md,LSOL.md,ISOL.md,…}
        ├── cavity/ …  solvent/ …  electrolyte/ …  constant_potential/ …

用法
----
::

    python fetch_tool_params.py              # 增量抓取（已缓存的原始 HTML 不重复下载）
    python fetch_tool_params.py --refresh    # 忽略缓存全部重抓
    python fetch_tool_params.py --offline    # 不联网，只用 .cache/ 重建产物
    python fetch_tool_params.py --tool vtst  # 只处理某一个工具

依赖：仅 Python 3.8+ 标准库。
内容版权归各自项目所有（Wannier90: GPL；VTST: 见官网；VASPsol: Apache-2.0）。
"""

from __future__ import annotations

import argparse
import html as html_mod
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path

# --------------------------------------------------------------------------- #
# 配置
# --------------------------------------------------------------------------- #

UA = "vaspflow-tools-indexer/1.0 (local documentation index; stdlib urllib)"
HERE = Path(__file__).resolve().parent
CACHE = HERE / ".cache"

W90_BASE = "https://wannier90.readthedocs.io/en/latest/"
# 官方文档里两个程序各自一页：wannier90.x 读 seedname.win，postw90.x 读同一文件的后处理段
W90_PAGES = {
    "wannier90.x": ("seedname_win", "user_guide/wannier90/parameters/",
                    "`seedname.win` 里由 wannier90.x 读取的参数（官方 Keyword List）"),
    "postw90.x": ("postw90", "user_guide/postw90/postw90params/",
                  "`seedname.win` 里由 postw90.x 读取的后处理参数（按功能模块分组）"),
}
VTST_BASE = "https://henkelmangroup.github.io/vtsttools/"
# (页面 slug, 方法族显示名, 说明)；顺序即目录顺序
VTST_PAGES = [
    ("neb", "NEB", "Nudged Elastic Band / CI-NEB：最小能量路径与鞍点搜索"),
    ("dimer", "Dimer", "Dimer 方法：只已知一个初态时寻找鞍点"),
    ("lanczos", "Lanczos", "Lanczos 方法：求最低曲率模式并沿其寻找鞍点"),
    ("optimizers", "Optimizers", "VTST 提供的离子/结构优化器（IOPT 系列）"),
    ("dymmat", "Dynamical Matrix", "有限差分动力学矩阵：振动模式与反应前置因子"),
]
VASPSOL_PLUS_URL = "https://raw.githubusercontent.com/VASPsol/VASPsol/master/README.md"
VASPSOL_ORIG_URL = "https://raw.githubusercontent.com/henniggroup/VASPsol/master/docs/USAGE.md"

# Wannier90 正文里“承载参数”的 h2 小节 → 目录名与说明。
# 注意：Keyword List 的那个 h2 只是分类目录，真正的参数在 System / Job Control /
# Disentanglement / Wannierise / Post-Processing 这些 h2 下面。
W90_DIR_NAMES = {
    "System": ("system", "体系设置：单元格、k 点网格、投影基组、Shells"),
    "Projection": ("projection", "投影基组：初猜 Wannier 中心的定义方式"),
    "Job Control": ("job_control", "任务控制：读写文件、重启、打印级别、单位"),
    "Disentanglement": ("disentanglement", "解纠缠：能量窗口与收敛控制"),
    "Wannierise": ("wannierise", "Wannierise：展宽最小化的迭代与收敛"),
    "Post-Processing": ("post_processing", "后处理：能带/费米面绘图、输运、hopping 输出"),
    # 兼容 Keyword List 里的措辞（若上游改版回这种写法）
    "System Parameters": ("system", "体系设置：单元格、k 点网格、投影基组、Shells"),
    "Job Control Parameters": ("job_control", "任务控制：读写文件、重启、打印级别、单位"),
    "Disentanglement Parameters": ("disentanglement", "解纠缠：能量窗口与收敛控制"),
    "Wannierise Parameters": ("wannierise", "Wannierise：展宽最小化的迭代与收敛"),
    "Plot Parameters": ("post_processing", "后处理：能带/费米面绘图、输运、hopping 输出"),
    "Transport Parameters": ("transport", "输运：BoltzWann / Landauer 相关"),
}

# postw90.x 的参数按功能模块分小节，目录名一一对应
W90_POST_DIR_NAMES = {
    "Global variables": ("global_variables", "postw90 全局量：后处理 k 网格、有效模型、能带插值"),
    "DOS": ("dos", "态密度（dos_task）"),
    "kpath": ("kpath", "沿 k 路径的能带（kpath_task）"),
    "kslice": ("kslice", "k 空间切面 / 费米面（kslice_task）"),
    "berry": ("berry", "Berry 相位：反常霍尔、圆二色、位移电流等（berry_task）"),
    "Gyrotropic": ("gyrotropic", "旋光（gyrotropic_task）"),
    "BoltzWann": ("boltzwann", "BoltzWann 玻尔兹曼输运（boltzwann）"),
    "Generic Band Interpolation": ("generic_band_interpolation", "通用能带插值（geninterp）"),
}
# VASPsol README 的小节 → 目录名
VASPSOL_DIR_NAMES = {
    "General": ("general", "通用开关：是否开启溶剂化、溶剂化模型选择"),
    "Cavity definition": ("cavity", "空腔定义：vdW 空腔判据与空腔生成自由能"),
    "Solvent specification": ("solvent", "溶剂物性：介电常数、分子数密度、溶剂半径"),
    "Electrolyte specification": ("electrolyte", "电解质：离子浓度、价态、德拜屏蔽"),
    "Constant potential calculations": ("constant_potential", "恒电位（grand canonical）计算"),
}

SLEEP = 0.4
MAX_RETRY = 4


# --------------------------------------------------------------------------- #
# HTTP
# --------------------------------------------------------------------------- #


def http_get(url: str, tries: int = MAX_RETRY) -> str:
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


def cached_get(cache_name: str, url: str, refresh: bool, offline: bool) -> str:
    """带本地缓存的 GET。"""
    path = CACHE / cache_name
    if path.exists() and not refresh:
        return path.read_text(encoding="utf-8")
    if offline:
        return ""
    text = http_get(url)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")
    time.sleep(SLEEP)
    return text


# --------------------------------------------------------------------------- #
# 通用工具
# --------------------------------------------------------------------------- #


def strip_tags(text: str) -> str:
    text = re.sub(r"<[^>]+>", "", text)
    return html_mod.unescape(text).strip()


def clean_text(text: str) -> str:
    text = re.sub(r"\s+", " ", text)
    # 排版残留：标点前的空格、"&nbsp;" 解析出的空格、MkDocs 的 ¶ 锚点
    text = re.sub(r"\s+([,;\.\)\]])", r"\1", text)
    text = re.sub(r"\s+([：:])", r"\1", text)
    text = text.replace("&nbsp;", " ").replace("\xa0", " ")
    text = text.replace("&para;", "").replace("¶", "")
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def safe_name(name: str) -> str:
    """参数名 → 文件名主干（VASP 工具里出现过 EB_K / EFERMI_ref 这类混合大小写）。"""
    stem = re.sub(r"[^0-9A-Za-z_.-]+", "_", name.strip())
    return stem or "PARAM"


def slug(text: str) -> str:
    s = re.sub(r"[^0-9A-Za-z]+", "_", text.strip().lower()).strip("_")
    return s or "misc"


def first_sentence(text: str, limit: int = 200) -> str:
    text = clean_text(text)
    if len(text) <= limit:
        return text
    window = text[:limit]
    cut = max(window.rfind(". "), window.rfind("; "))
    return (window[: cut + 1] if cut > 60 else window.rstrip()) + " …"


# --------------------------------------------------------------------------- #
# Wannier90（MkDocs HTML）
# --------------------------------------------------------------------------- #


def w90_html_to_md(html: str) -> str:
    """把 MkDocs 渲染出来的一段 HTML 转成 Markdown。"""
    text = html
    # mkdocstrings 会把缩进列表拆成一堆 <p><strong>…</strong></p>，先归一化
    text = re.sub(r"<p>\s*<strong>(.*?)</strong>\s*</p>",
                  lambda m: "\n\n**" + re.sub(r"\s+", " ", m.group(1)).strip() + "**\n\n", text, flags=re.S)
    text = re.sub(r"</p>\s*<p>", "\n\n", text, flags=re.I)
    # 代码块（带行号 span）
    def _pre(m: re.Match) -> str:
        code = re.sub(r"<[^>]+>", "", m.group(1))
        return "\n\n```\n" + html_mod.unescape(code).strip("\n") + "\n```\n\n"

    text = re.sub(r"<pre[^>]*>(.*?)</pre>", _pre, text, flags=re.S | re.I)
    # 行间公式 / 行内公式
    text = re.sub(r'<div class="arithmatex">\\\[(.*?)\\\]</div>',
                  lambda m: "\n\n$$\n" + html_mod.unescape(m.group(1)).strip() + "\n$$\n\n", text, flags=re.S)
    text = re.sub(r'<span class="arithmatex">\\\((.*?)\\\)</span>',
                  lambda m: "$" + html_mod.unescape(m.group(1)).strip() + "$", text, flags=re.S)
    # 标题内的锚点标记
    text = re.sub(r'<a class="headerlink"[^>]*>.*?</a>', "", text, flags=re.S)
    # 结构：<li> 里常带 <p>，清单项不能因为 </p> 被拆成两段
    text = re.sub(r"<li[^>]*>\s*<p>(.*?)</p>\s*</li>", lambda m: "\n- " + m.group(1).strip(), text, flags=re.S | re.I)
    text = re.sub(r"<li[^>]*>", "\n- ", text, flags=re.I)
    text = re.sub(r"</li>", "\n", text, flags=re.I)
    text = re.sub(r"</p>", "\n\n", text, flags=re.I)
    text = re.sub(r"<p[^>]*>", "", text, flags=re.I)
    text = re.sub(r"<br\s*/?>", "\n", text, flags=re.I)
    text = re.sub(r"</?(ul|ol|div|dl|dd|dt|table|tbody|tr|td|th)[^>]*>", "\n", text, flags=re.I)
    # 行内样式
    text = re.sub(r"<code[^>]*>(.*?)</code>", r"`\1`", text, flags=re.S | re.I)
    text = re.sub(r"<(b|strong)[^>]*>(.*?)</\1>", r"**\2**", text, flags=re.S | re.I)
    text = re.sub(r"<(i|em)[^>]*>(.*?)</\1>", r"*\2*", text, flags=re.S | re.I)
    text = re.sub(r"<[^>]+>", "", text)
    text = html_mod.unescape(text)
    text = re.sub(r"[ \t]+\n", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def parse_w90_param_section(raw_html: str, label: str) -> dict:
    """解析一个 Wannier90 参数小节：``<h3><code>type :: name</code></h3>`` + 正文。"""
    md = w90_html_to_md(raw_html)
    # 标题是 <code>integer :: num_wann</code>：先把 code 转成反引号再去标签，
    # 否则 "integer :: num_wann" 会变成 "integer:: num_wann"，识别不出声明
    title = re.sub(r"<code[^>]*>(.*?)</code>", r"`\1`", label, flags=re.S | re.I)
    title = re.sub(r'<a class="headerlink".*?</a>', "", title, flags=re.S)
    decl = clean_text(html_mod.unescape(re.sub(r"<[^>]+>", "", title))).strip("` ").strip()
    m = re.match(r"^(.*?)\s*::\s*([A-Za-z_][A-Za-z0-9_]*)\s*(\(.*\))?$", decl)
    if m:
        type_raw = clean_text(m.group(1))
        name = m.group(2)
        dims = (m.group(3) or "").strip()
        ptype = (type_raw + dims).strip()
    else:
        name = decl
        ptype = ""
    # 默认值：官方正文里有几种写法
    default = ""
    for pattern in (
        r"No default\.?",
        r"[Tt]here is no default(?: value)?\.?",
        r"Default\s+`?([^`\n\.]+)`?",
        r"[Tt]he default value is\s+`?([^`\n\.]+)`?",
    ):
        dm = re.search(pattern, md)
        if dm:
            default = clean_text(dm.group(1)) if dm.groups() else "No default"
            break
    return {
        "name": name,
        "type": ptype,
        "default": default,
        "body_markdown": md,
    }


def fetch_wannier90(states: dict, refresh: bool, offline: bool) -> dict:
    """抓取 wannier90.x 与 postw90.x 的参数，按官方 Keyword List 分类。

    返回统一的 ``groups`` 结构（每个组带 ``dir``），另外把“页”信息放在 ``pages`` 里。
    """
    all_groups: list[dict] = []
    pages: list[dict] = []
    for label, (page_dir, rel, page_note) in W90_PAGES.items():
        url = urllib.parse.urljoin(W90_BASE, rel)
        html = cached_get(f"wannier90/{slug(label)}.html", url, refresh, offline)
        if not html:
            print(f"      [!] {label}: 无缓存，跳过")
            continue
        body_start = html.find('<article class="md-content__inner')
        body = html[body_start:] if body_start != -1 else html
        body = body.split('<footer class="md-footer">')[0]
        # postw90 的模块小节名和 wannier90.x 不同，合并两张映射表
        dir_names = {**W90_DIR_NAMES, **W90_POST_DIR_NAMES}

        # 切分：h2 = 组，h3 = 参数或子构造
        tokens = re.split(r"<h([23])\s+id=\"([^\"]+)\"[^>]*>(.*?)</h\1>", body, flags=re.S | re.I)
        intro = w90_html_to_md(tokens[0])[:2000]
        group: dict | None = None
        for i in range(1, len(tokens), 4):
            lvl, _hid, title, content = tokens[i], tokens[i + 1], tokens[i + 2], tokens[i + 3]
            # 标题里带 <a class="headerlink">&para;</a>，要清掉才能匹配组名
            title_plain = clean_text(strip_tags(re.sub(r'<a class="headerlink".*?</a>', "", title, flags=re.S)))
            if lvl == "2":
                if title_plain not in dir_names:
                    # Usage / seedname.win File / Keyword List / List of available modules
                    group = None
                    continue
                dir_name, note = dir_names[title_plain]
                group = {
                    "name": title_plain,
                    "dir": dir_name,
                    "page_dir": page_dir,
                    "page": label,
                    "note": note,
                    "params": [],
                    "constructs": [],
                }
                all_groups.append(group)
            elif lvl == "3" and group is not None:
                param = parse_w90_param_section(content, title)
                param["url"] = f"{url}#{_hid}"
                if param["type"]:
                    group["params"].append(param)
                else:
                    # 无 `类型 :: 名字` 声明的是“构造型”小节，如 Cell Lattice Vectors
                    param["body_markdown"] = (param["body_markdown"] or "")[:4000]
                    group["constructs"].append(param)
        pages.append({"name": label, "dir": page_dir, "note": page_note, "url": url, "intro_markdown": intro})

    all_groups = [g for g in all_groups if g["params"] or g["constructs"]]
    return {"tool": "wannier90", "groups": all_groups, "pages": pages}


# --------------------------------------------------------------------------- #
# VTST（Sphinx HTML 参数表）
# --------------------------------------------------------------------------- #


def parse_html_tables(html: str) -> list[dict]:
    """把页面里的所有表格解析成 {headers, rows}。"""
    tables = []
    for t in re.findall(r"<table.*?</table>", html, re.S | re.I):
        rows = []
        for r in re.findall(r"<tr[^>]*>(.*?)</tr>", t, re.S | re.I):
            cells = [clean_text(strip_tags(c)) for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S | re.I)]
            if cells:
                rows.append(cells)
        if rows:
            tables.append({"headers": rows[0], "rows": rows[1:]})
    return tables


# VTST 关键词表里首列是大写开头的短前缀，这里还原成实际写法
VTST_NAME_FIX = {
    "Sdr": "SdR",
    "For": "FOR",
    "Coo": "COO",
    "Low": "LOW",
    "eig": "EIG",
    "conv": "CONV",
}


def normalize_vtst_name(name: str) -> str:
    return VTST_NAME_FIX.get(name, name)


def parse_vtst_page(html: str, url: str) -> list[dict]:
    """从 VTST 页面里抽出参数。

    VTST 官网的表头不统一（Variable / Parameter / Keyword，默认值列有
    Default Value / Default / Value / Recommended），这里做兼容；
    另外区分两类表：
    * 参数表：给出了默认值/推荐值，取“说明”列作为描述；
    * 选项表（如 IOPT 取值一览、输出关键词一览）：只有单列或“关键词|说明”，
      当作枚举说明，不作为参数。
    """
    params: list[dict] = []
    for table in parse_html_tables(html):
        headers = [h.lower() for h in table["headers"]]
        has_param_col = any("variable" in h or "parameter" in h for h in headers)
        has_default_col = any(h.startswith("default") or h == "value" or h == "recommended" for h in headers)
        if not (has_param_col and has_default_col):
            continue
        idx = {name: i for i, name in enumerate(headers)}
        default_key = next(h for h in headers if h.startswith("default") or h in ("value", "recommended"))
        has_desc_col = "description" in idx
        for row in table["rows"]:
            raw_name = row[0] if row else ""
            m = re.match(r"^([A-Za-z][A-Za-z0-9_]*)", raw_name.replace(" ", ""))
            if not m:
                continue
            name = normalize_vtst_name(m.group(1))
            if name.lower() in {"variable", "parameter", "keyword", "option"}:
                continue
            default = row[idx[default_key]] if len(row) > idx[default_key] else ""
            ptype = row[idx["type"]] if "type" in idx and len(row) > idx["type"] else ""
            desc = row[idx["description"]] if has_desc_col and len(row) > idx["description"] else ""
            extra_desc = ""
            # 类型列若拿到的是一句话（该行少了一列的典型症状），挪到说明里
            if ptype and not re.fullmatch(r"[A-Za-z0-9_\(\)=,\s]{1,24}", ptype):
                extra_desc = clean_text(f"{ptype} {extra_desc}")
                ptype = ""
            if "|" in default:
                # 该行少了一列：默认值单元格里塞了 "值 | 类型 | 说明"
                cells = [c.strip() for c in default.split("|")]
                default = cells[0]
                rest = cells[1:]
                if rest and re.fullmatch(r"(int|integer|float|real|boolean|logical|string)", rest[0], re.I):
                    ptype = ptype or rest[0]
                    rest = rest[1:]
                if rest:
                    extra_desc = clean_text(f"{extra_desc} {' '.join(rest)}")
            if not desc:
                used = {0, idx.get(default_key, -1), idx.get("type", -1)}
                others = [cell for j, cell in enumerate(row) if j not in used]
                desc = others[-1] if others else ""
            desc = clean_text(f"{desc} {extra_desc}")
            params.append({
                "name": name,
                "default": clean_text(default),
                "type": clean_text(ptype),
                "description": desc,
                "url": url,
            })
    return params


def load_standard_vasp_tags() -> set[str]:
    """读取同仓库的 VASP 本体标签集，用来区分“VTST 新增”与“借用 VASP 标准标签”。"""
    f = HERE.parent / "vasp_incar_params" / "incar_params.json"
    if not f.exists():
        return set()
    try:
        data = json.loads(f.read_text(encoding="utf-8"))
        return {p["name"].upper() for p in data["params"]}
    except Exception:  # noqa: BLE001
        return set()


def classify_vtst(data: dict) -> dict:
    """给 VTST 的参数打标记：哪些是 VTST 自己新增的，哪些是 VASP 标准标签。"""
    standard = load_standard_vasp_tags()
    for group in data["groups"]:
        for p in group["params"]:
            p["is_standard_vasp"] = p["name"].upper() in standard
            p["kind"] = "VASP 标准标签（VTST 方法也会用到）" if p["is_standard_vasp"] else "VTST 参数"
            if p["is_standard_vasp"]:
                p["description"] = (
                    "（这是 VASP 标准标签，VTST 的方法也会用到它；"
                    "详细说明见 vasp_incar_params/tags/） " + (p.get("description") or "")
                ).strip()
    return data


# --------------------------------------------------------------------------- #
# 官方示例使用频率（用来生成“常用键清单”）
# --------------------------------------------------------------------------- #

W90_TARBALL = "https://codeload.github.com/wannier-developers/wannier90/tar.gz/refs/heads/develop"
# VTST 官网各方法页挂的示例 INCAR
VTST_EXAMPLE_INCARS = {
    "neb": "_static/neb/INCAR",
    "dimer": "_static/dimer/INCAR",
    "lanczos": "_static/lanczos/INCAR",
}
ASSIGN_RE = re.compile(r"(?m)^\s*([A-Za-z_][A-Za-z0-9_]*)\s*[=:]")


def count_keys_in_text(text: str) -> set[str]:
    """从一份输入文件文本里取出被赋值的键名（忽略注释行）。"""
    keys: set[str] = set()
    for line in text.split("\n"):
        s = line.strip()
        if not s or s.startswith(("!", "#", "//")):
            continue
        m = ASSIGN_RE.match(line)
        if m:
            keys.add(m.group(1))
    return keys


def w90_example_usage(refresh: bool, offline: bool) -> dict[str, int]:
    """统计 wannier90 官方仓库里所有 .win 文件的参数使用次数。"""
    cache = CACHE / "wannier90_examples.tar.gz"
    if not cache.exists() and not offline:
        print("      下载 wannier90 官方源码包（约 220 MB，只下一次）...")
        req = urllib.request.Request(W90_TARBALL, headers={"User-Agent": UA})
        with urllib.request.urlopen(req, timeout=900) as resp:
            cache.write_bytes(resp.read())
    if not cache.exists():
        return {}
    import io
    import tarfile
    counts: dict[str, int] = {}
    with tarfile.open(fileobj=io.BytesIO(cache.read_bytes()), mode="r:gz") as tf:
        for member in tf.getmembers():
            if not (member.isfile() and member.name.lower().endswith(".win")):
                continue
            try:
                text = tf.extractfile(member).read().decode("utf-8", "replace")
            except Exception:  # noqa: BLE001
                continue
            for key in count_keys_in_text(text):
                counts[key] = counts.get(key, 0) + 1
    return counts


def vtst_example_usage(refresh: bool, offline: bool) -> dict[str, int]:
    """统计 VTST 官网示例 INCAR 里各键的使用次数。"""
    counts: dict[str, int] = {}
    for page, rel in VTST_EXAMPLE_INCARS.items():
        url = urllib.parse.urljoin(VTST_BASE, rel)
        text = cached_get(f"vtst/example_{page}.INCAR", url, refresh, offline)
        if not text:
            continue
        for key in count_keys_in_text(text):
            counts[key] = counts.get(key, 0) + 1
    return counts


def vaspsol_example_usage(data: dict) -> dict[str, int]:
    """统计 VASPsol README 推荐 INCAR 片段里各键的出现次数。"""
    counts: dict[str, int] = {}
    for line in data.get("examples", []):
        m = ASSIGN_RE.match(line.strip())
        if m:
            counts[m.group(1)] = counts.get(m.group(1), 0) + 1
    return counts


def attach_usage(data: dict, counts: dict[str, int], scope: str) -> dict:
    """把使用次数挂到每个参数上（大小写不敏感）。"""
    lower = {k.lower(): v for k, v in counts.items()}
    for group in data["groups"]:
        for p in group["params"]:
            p["usage_count"] = lower.get(p["name"].lower(), 0)
    data["usage_scope"] = scope
    data["usage_total_files"] = max(counts.values()) if counts else 0
    return data


def brief_of(p: dict, limit: int = 90) -> str:
    """参数的一句话说明：优先用 description，否则从正文首句取。"""
    text = p.get("description") or ""
    if not text and p.get("body_markdown"):
        first = p["body_markdown"].split("\n\n")[0]
        first = re.sub(r"\s+", " ", re.sub(r"^[#>\-\*\s]+", "", first)).strip()
        text = first
    text = text.replace("|", "\\|")
    return text if len(text) <= limit else text[: limit - 1] + "…"


def write_common_keys(data: dict) -> None:
    """写出每套工具的常用键清单（COMMON_KEYS.md + common_keys.json）。

    注意：同一个键可能出现在多个层级目录里（VTST 的 ICHAIN、Wannier90 的
    ``num_bands`` 跨页），排名表按**键名**合并，次数取各层级中的最大值（这些
    统计都是"在多少份示例里出现过"，不是求和）。
    """
    tool = data["tool"]
    tool_dir = HERE / tool
    flat = [(g["name"], g["dir"], p) for g in data["groups"] for p in g["params"]]
    merged: dict[str, dict] = {}
    for g, p in [(g, p) for g in data["groups"] for p in g["params"]]:
        rel = str(group_dir_path(Path("."), g)).replace("\\", "/").lstrip("./")
        cur = merged.get(p["name"])
        if cur is None:
            merged[p["name"]] = {"name": p["name"], "group": g["name"], "dir": rel,
                                 "count": p.get("usage_count", 0), "default": p.get("default", ""),
                                 "file_key": p.get("file_key", p["name"]), "brief": brief_of(p),
                                 "groups": [g["name"]]}
        else:
            cur["count"] = max(cur["count"], p.get("usage_count", 0))
            if g["name"] not in cur["groups"]:
                cur["groups"].append(g["name"])
    ranked = sorted(merged.values(), key=lambda x: (-x["count"], x["name"].lower()))
    used = [x for x in ranked if x["count"] > 0]
    display = {"wannier90": "Wannier90", "vtst": "VTST", "vaspsol": "VASPsol"}[tool]

    lines = [f"# {display} 常用键清单", "",
             f"排序依据：**官方示例里的实际使用次数**（{data.get('usage_scope', '')}）。", "",
             f"- 在官方示例里出现过的键：**{len(used)}** 个（本目录共收录 {len(ranked)} 个）",
             f"- 其余 {len(ranked) - len(used)} 个没在官方示例里出现，多为专用/后处理键。", ""]
    if not used:
        lines.append("_没有统计到官方示例（可能未联网），请先联网运行一次 `fetch_tool_params.py`。_")
    else:
        lines += ["| 排名 | 键 | 使用次数 | 默认值 | 所属层级 | 说明 |",
                  "| --- | --- | --- | --- | --- | --- |"]
        for rank, x in enumerate(used, 1):
            lines.append(f"| {rank} | [`{x['name']}`]({x['dir']}/{safe_name(x['name'])}.md) "
                         f"| {x['count']} | {x['default'] or '—'} | {'/'.join(x['groups'])} "
                         f"| {x['brief']} |")
        lines.append("")
        # 再按官方层级列一遍（同一键可能出现在多个层级）
        for group in data["groups"]:
            got = [p for p in group["params"] if p.get("usage_count", 0) > 0]
            if not got:
                continue
            grel = str(group_dir_path(Path("."), group)).replace("\\", "/").lstrip("./")
            lines += [f"## {group['name']}（有使用的 {len(got)} 个）", "",
                      "| 键 | 使用次数 | 默认值 |", "| --- | --- | --- |"]
            for p in sorted(got, key=lambda x: -x["usage_count"]):
                lines.append(f"| [`{p['name']}`]({grel}/{safe_name(p['name'])}.md) "
                             f"| {p['usage_count']} | {p.get('default') or '—'} |")
            lines.append("")
    lines += ["---", "", "由 `fetch_tool_params.py` 自动生成。", ""]
    (tool_dir / "COMMON_KEYS.md").write_text("\n".join(lines), encoding="utf-8")

    (tool_dir / "common_keys.json").write_text(json.dumps({
        "tool": tool,
        "usage_scope": data.get("usage_scope", ""),
        "used": [{"name": x["name"], "count": x["count"], "groups": x["groups"],
                  "default": x["default"], "file_key": x["file_key"]} for x in used],
        "unused": [x["name"] for x in ranked if x["count"] == 0],
    }, ensure_ascii=False, indent=2), encoding="utf-8")


def fetch_vtst(refresh: bool, offline: bool) -> dict:
    """抓取 VTST 各方法页的参数表。"""
    groups = []
    for page, method, note in VTST_PAGES:
        url = f"{VTST_BASE}{page}.html"
        html = cached_get(f"vtst/{page}.html", url, refresh, offline)
        if not html:
            print(f"      [!] VTST {page}: 无缓存，跳过")
            continue
        params = parse_vtst_page(html, url)
        groups.append({
            "name": method,
            "dir": page,
            "page": page,
            "note": note,
            "url": url,
            "params": params,
        })
    return {"tool": "vtst", "groups": groups}


# --------------------------------------------------------------------------- #
# VASPsol（README / USAGE.md）
# --------------------------------------------------------------------------- #


def md_to_plain(md: str) -> str:
    text = re.sub(r"<[^>]+>", "", md)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = text.replace("**", "").replace("<b>", "").replace("</b>", "")
    # 行内 LaTeX 片段拍成可读符号（VASPsol README 里是 $\le$ / $^{5/6}$ 这种）
    text = re.sub(r"\$\s*\\(le|leq)\s*\$", "≤", text)
    text = re.sub(r"\$\s*\\(ge|geq)\s*\$", "≥", text)
    text = re.sub(r"\$\s*\\(lt|le)\s*\$", "<", text)
    text = re.sub(r"\$\s*\\(gt)\s*\$", ">", text)
    text = re.sub(r"\$\s*\\times\s*\$", "×", text)
    text = re.sub(r"\$\s*\^\{([^}]*)\}\s*\$", r"^\1", text)
    text = re.sub(r"\$\s*([^$]{0,20}?)\s*\$", r"\1", text)
    text = text.replace("\\", " ")
    text = html_mod.unescape(text)
    return clean_text(text)


def match_vaspsol_group(title: str) -> tuple[str, str] | None:
    """把 README 小节标题映射成目录名（标题可能带 "(<b>ISOL</b>=2 only)" 这类后缀）。"""
    cleaned = clean_text(re.sub(r"\(.*?\)", "", title))
    for key, value in VASPSOL_DIR_NAMES.items():
        if cleaned.lower() == key.lower():
            return value
    return None


def fetch_vaspsol(refresh: bool, offline: bool) -> dict:
    """解析 VASPsol++ README 与原始版 USAGE.md。

    README 的结构是：
    ``### 小节标题`` → ``Parameters available for …:``（适用条件）→
    ``* <b>NAME</b> = 默认值 (default) \\ 说明`` → 若干缩进续行。
    一个参数可能出现多行 ``= 值 (default)``（不同 ISOL 模型不同默认值）。
    """
    readme = cached_get("vaspsol/README.md", VASPSOL_PLUS_URL, refresh, offline)
    usage = cached_get("vaspsol/USAGE.md", VASPSOL_ORIG_URL, refresh, offline)

    groups: list[dict] = []
    current: dict | None = None
    condition = ""
    current_param: dict | None = None
    examples: list[str] = []
    in_code = False

    def flush_param() -> None:
        """把累积的多行内容整理成一个参数。"""
        nonlocal current_param
        if current_param is not None and current is not None:
            text = " ".join(current_param.pop("_lines")).strip()
            text = re.sub(r"\\\s*$", " ", text)
            text = clean_text(text)
            name = current_param["name"]
            # 去掉行首的 "NAME =" / "NAME" / "=" 前缀
            tail = re.sub(r"^" + re.escape(name) + r"\s*(=\s*)?", "", text, flags=re.I).strip()
            tail = re.sub(r"^=\s*", "", tail).strip()
            # 一个参数可能有多个 "(default…)" 分支（对应 ISOL=1 / ISOL=2），逐个摘出来
            variants = re.findall(r"([^=]+?)\s*\(default([^)]*)\)", tail)
            if variants:
                value, qualifier = variants[0][0], clean_text(variants[0][1])
                current_param["default"] = clean_text(value)
                qualifier = qualifier.lstrip(",，").strip()
                if qualifier and qualifier.lower() not in {"", "s"}:
                    current_param["default"] += f"（默认条件：{qualifier}）"
                if len(variants) > 1:
                    extra = "；".join(
                        f"{clean_text(v)}（{clean_text(q).lstrip(',，').strip()}）" for v, q in variants[1:]
                    )
                    current_param["default_alternatives"] = extra
            elif not re.search(r"\(default", tail):
                dm = re.match(r"^([^\s\\]+)", tail)
                if dm and re.match(r"^[\.\d\-+]", dm.group(1)):
                    current_param["default"] = dm.group(1)
            # 说明 = 去掉所有 "(default…)" 片段后剩下的文本
            rest = re.sub(r"[^=]*?\(default[^)]*\)", " ", tail)
            rest = re.sub(r"\s*[;；]\s*", "；", rest)
            current_param["description"] = clean_text(rest) or tail
            current["params"].append(current_param)
        current_param = None

    for raw_line in readme.split("\n"):
        line = raw_line.rstrip()
        # 小节标题（README 里是 ###）
        h = re.match(r"^(#{2,3})\s+(.*)$", line)
        if h:
            flush_param()
            title = clean_text(h.group(2))
            mapped = match_vaspsol_group(title)
            if mapped:
                dir_name, note = mapped
                current = {"name": clean_text(re.sub(r"\s*\(.*?\)\s*$", "", title)),
                           "dir": dir_name, "note": note, "params": []}
                groups.append(current)
            elif len(h.group(1)) == 2:
                current = None
            continue
        # 代码示例：``` 围栏里的 KEY = 值
        if re.match(r"^\s*```", line):
            in_code = not in_code
            continue
        if in_code and re.match(r"^\s*[A-Za-z_][A-Za-z0-9_]*\s*=", line):
            examples.append(line.strip())
            continue
        # 代码示例（缩进 4 空格）
        if re.match(r"^\s{2,}[A-Za-z_][A-Za-z0-9_]*\s*=", line) and not line.startswith("    *"):
            examples.append(line.strip())
            continue
        # 适用条件
        cm = re.match(r"^\s*Parameters (?:only )?available for (.*?):\s*$", line)
        if cm:
            flush_param()
            condition = clean_text(re.sub(r"<[^>]+>", "", cm.group(1)).replace("**", ""))
            continue
        # 参数起始行
        pm = re.match(r"^\*\s*<b>([A-Za-z_][A-Za-z0-9_]*)</b>\s*(.*)$", line)
        if pm and current is not None:
            flush_param()
            name, rest = pm.group(1), pm.group(2)
            default = ""
            dm = re.search(r"=\s*(.+?)\s*(?:\(default|\\|$)", md_to_plain(rest))
            if dm:
                default = clean_text(dm.group(1))
            current_param = {
                "name": name,
                "default": default,
                "type": "",
                "condition": condition,
                "description": "",
                "_lines": [f"{name} = {md_to_plain(rest)}" if rest.strip() else name],
                "url": "https://github.com/VASPsol/VASPsol",
            }
            continue
        # 续行
        if current is not None and current_param is not None and line.strip():
            plain = clean_text(md_to_plain(line))
            if plain:
                current_param["_lines"].append(plain)
    flush_param()
    groups = [g for g in groups if g["params"]]

    # 原始版 VASPsol（USAGE.md）里提到、而 VASPsol++ README 没写的参数
    # 原始版 VASPsol（USAGE.md）提到、但 VASPsol++ README 未列的参数。
    # 这些是文档里的固定事实，直接标注，避免用正则去猜英文句子。
    legacy_note = "https://github.com/henniggroup/VASPsol/blob/master/docs/USAGE.md"
    legacy = [
        {
            "name": "LRHOB",
            "type": "logical",
            "default": ".FALSE.",
            "description": "把束缚电荷密度按 CHGCAR 格式写成 RHOB 文件（原始版 VASPsol 文档；"
                           "VASPsol++ 里对应功能由 LVHAR/LVTOT 触发写出 RHOB 等文件）。",
            "url": legacy_note,
        },
        {
            "name": "EB_k",
            "type": "real",
            "default": "78.4",
            "description": "溶剂的相对介电常数（原始版 VASPsol 文档里的写法，VASPsol++ 中写作 EB_K）。",
            "url": legacy_note,
        },
    ]

    return {
        "tool": "vaspsol",
        "groups": groups,
        "legacy_params": legacy,
        "examples": examples,
        "intro_markdown": "",
    }


# --------------------------------------------------------------------------- #
# 写文件
# --------------------------------------------------------------------------- #


def attach_file_names(data: dict) -> dict:
    """补上“在输入文件里的实际写法”。

    * VTST / VASPsol 的参数是 INCAR 标签：文档里可能写作 `SdR`、`EB_k`，
      实际写进 INCAR 时用对应的写法（http 文档与代码之间常有大小写差异）；
    * Wannier90 的键写在 `seedname.win` 里，文档标题用 `num_wann` 这种小写形式，
      实际文件里大小写不敏感。
    """
    for group in data["groups"]:
        for p in group["params"]:
            if data["tool"] == "wannier90":
                p["file_key"] = p["name"]
            else:
                # INCAR 标签不区分大小写，惯例是全大写（文档里 SdR/EB_k 这类写法统一成 SDR/EB_K）
                p["file_key"] = p["name"].upper()
    return data


def param_markdown(param: dict, tool: str, group: str) -> str:
    lines = [f"# {param['name']}", ""]
    if param.get("url"):
        lines.append(f"> 来源：[{tool} · {group}]({param['url']})")
        lines.append("")
    if param.get("description"):
        lines.append(f"**说明**：{param['description']}")
        lines.append("")
    lines.append("| 字段 | 值 |")
    lines.append("| --- | --- |")
    lines.append(f"| 参数 | `{param['name']}` |")
    if param.get("file_key") and param["file_key"] != param["name"]:
        lines.append(f"| 写进文件时用 | `{param['file_key']}` |")
    if param.get("kind"):
        lines.append(f"| 归属 | {param['kind']} |")
    if param.get("type"):
        lines.append(f"| 类型 | {param['type']} |")
    if param.get("default"):
        lines.append(f"| 默认值 | {param['default']} |")
    else:
        lines.append("| 默认值 | — |")
    if param.get("default_alternatives"):
        lines.append(f"| 其他默认值 | {param['default_alternatives']} |")
    if param.get("condition"):
        lines.append(f"| 适用条件 | {param['condition']} |")
    lines.append("")
    body = param.get("body_markdown") or ""
    if body:
        lines.append("## 官方文档")
        lines.append("")
        lines.append(body)
        lines.append("")
    elif param.get("description"):
        lines.append("## 官方说明")
        lines.append("")
        lines.append(param["description"])
        lines.append("")
    return "\n".join(lines)


def write_group_index(dir_path: Path, tool: str, group: dict) -> None:
    lines = [f"# {group['name']}", ""]
    if group.get("note"):
        lines.append(group["note"])
        lines.append("")
    if group.get("url"):
        lines.append(f"来源：{group['url']}")
        lines.append("")
    if group.get("params"):
        lines.append(f"共 {len(group['params'])} 个参数：")
        lines.append("")
        lines.append("| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |")
        lines.append("| --- | --- | --- | --- | --- |")
        for p in group["params"]:
            desc = (p.get("description") or "").replace("|", "\\|")[:150]
            usage = p.get("usage_count")
            lines.append(
                f"| [`{p['name']}`]({safe_name(p['name'])}.md) | {(p.get('default') or '—')} "
                f"| {(p.get('type') or '—')} | {usage if usage else '—'} | {desc} |"
            )
        lines.append("")
    if group.get("constructs"):
        lines.append("## 非键值型构造")
        lines.append("")
        for c in group["constructs"]:
            lines.append(f"- **{c['name']}** → [`{safe_name(c['name'])}.md`]({safe_name(c['name'])}.md)")
        lines.append("")
    lines.append("---")
    lines.append("")
    lines.append(f"由 `fetch_tool_params.py` 自动生成；上游：[{tool}]({group.get('url', '')})。")
    lines.append("")
    (dir_path / "_INDEX.md").write_text("\n".join(lines), encoding="utf-8")


def write_construct_file(dir_path: Path, c: dict, tool: str, group: str) -> None:
    body = [f"# {c['name']}", ""]
    if c.get("url"):
        body.append(f"> 来源：{c['url']}")
        body.append("")
    body.append("_这里描述的是输入文件里的一个“构造块”，不是 `键=值` 形式的参数。_")
    body.append("")
    if c.get("body_markdown"):
        body.append(c["body_markdown"])
        body.append("")
    (dir_path / f"{safe_name(c['name'])}.md").write_text("\n".join(body), encoding="utf-8")


def group_dir_path(tool_dir: Path, group: dict) -> Path:
    """层级目录：Wannier90 有“页 → 小节”两级，其余工具一级。"""
    if group.get("page_dir"):
        return tool_dir / group["page_dir"] / group["dir"]
    return tool_dir / group["dir"]


def emit_tool(tool: str, data: dict, index_lines: list[str], summary: dict) -> None:
    """写出一个工具的全部产物（JSON / 总表 / 分层目录）。"""
    tool_dir = HERE / tool
    tool_dir.mkdir(parents=True, exist_ok=True)
    table: list[str] = []
    page_intro: list[str] = []

    for page in data.get("pages", []):
        if page.get("intro_markdown"):
            page_intro.append(f"- **{page['name']}**（`{page['dir']}/`）：{page.get('note', '')}")
    if page_intro:
        table.append("本工具的参数分属两个程序，各自读取同一个 `seedname.win` 的不同部分：")
        table.append("")
        table += page_intro
        table.append("")

    current_page = None
    for group in data["groups"]:
        if group.get("page") and group["page"] != current_page:
            current_page = group["page"]
            table.append(f"## {current_page}" + (f"（`{group['page_dir']}/`）" if group.get("page_dir") else ""))
            table.append("")
        group_dir = group_dir_path(tool_dir, group)
        group_dir.mkdir(parents=True, exist_ok=True)
        for p in group["params"]:
            (group_dir / f"{safe_name(p['name'])}.md").write_text(
                param_markdown(p, tool, group["name"]), encoding="utf-8"
            )
        for c in group.get("constructs", []):
            write_construct_file(group_dir, c, tool, group["name"])
        write_group_index(group_dir, tool, group)

        rel = str(group_dir.relative_to(tool_dir)).replace("\\", "/")
        table.append(f"### {group['name']}（{len(group['params'])} 个参数）")
        table.append("")
        if group.get("note"):
            table.append(group["note"])
            table.append("")
        table.append("| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |")
        table.append("| --- | --- | --- | --- | --- |")
        for p in group["params"]:
            desc = (p.get("description") or "").replace("|", "\\|")[:160]
            hint = " ⚠️VASP" if p.get("is_standard_vasp") else ""
            usage = p.get("usage_count")
            table.append(
                f"| [`{p['name']}`]({rel}/{safe_name(p['name'])}.md){hint} "
                f"| {(p.get('default') or '—')} | {(p.get('type') or '—')} "
                f"| {usage if usage else '—'} | {desc} |"
            )
        table.append("")
        if group.get("constructs"):
            table.append("非键值型构造：" + "、".join(f"`{c['name']}`" for c in group["constructs"]))
            table.append("")

    # 每工具一份 JSON + 一份总表
    payload = {"tool": tool, "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), **data}
    (tool_dir / f"{tool}_params.json").write_text(
        json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    # 统计：参数条目数（含跨方法重复）与唯一参数名数（去重）
    entries = 0
    unique_names: set[str] = set()
    groups_meta = []
    current_page = None
    for group in data["groups"]:
        groups_meta.append({
            "name": group["name"],
            "dir": str(group_dir_path(Path("."), group)).replace("\\", "/").lstrip("./"),
            "count": len(group["params"]),
            "note": group.get("note", ""),
            "page": group.get("page", ""),
        })
        entries += len(group["params"])
        unique_names |= {p["name"] for p in group["params"]}
    duplicate_names = sorted(
        n for n in unique_names
        if sum(1 for g in data["groups"] for p in g["params"] if p["name"] == n) > 1
    )

    title = {"wannier90": "Wannier90", "vtst": "VTST", "vaspsol": "VASPsol"}[tool]
    md = [f"# {title} 参数总表", ""]
    md.append(
        f"共 **{len(unique_names)}** 个参数（{entries} 条参数条目，按官方层级分组；"
        + (f"其中 {len(duplicate_names)} 个参数被多个层级共用，会在各自层级下各出现一次。" if duplicate_names else "无跨层级重复。")
        + "）"
    )
    md.append("")
    md.append("详细说明见各子目录。")
    md.append("")
    for page in data.get("pages", []):
        if page.get("intro_markdown"):
            md.append(f"> **{page['name']}**（[上游文档]({page['url']})）")
            md.append(">")
            for line in page["intro_markdown"].split("\n"):
                if line.strip():
                    md.append("> " + line.strip())
            md.append("")
    md += table

    if data.get("groups") and data["groups"][0].get("page"):
        md.append("## 数据来源")
        md.append("")
        for g in data.get("pages") or []:
            md.append(f"- {g['name']}：{g['url']}")
        md.append("")
    if data.get("legacy_params"):
        md.append(f"## 原始版 VASPsol 增量参数（{len(data['legacy_params'])} 个）")
        md.append("")
        md.append("| 参数 | 说明 |")
        md.append("| --- | --- |")
        for p in data["legacy_params"]:
            md.append(f"| `{p['name']}` | {p['description']} |")
        md.append("")
    if data.get("examples"):
        md.append("## 官方推荐的 INCAR 片段")
        md.append("")
        md.append("```text")
        md += data["examples"]
        md.append("```")
        md.append("")
    md.append("---")
    md.append("")
    md.append("由 `fetch_tool_params.py` 自动生成。")
    md.append("")
    (tool_dir / f"{tool.upper()}.md").write_text("\n".join(md), encoding="utf-8")

    index_lines.append(f"| [{title}]({tool}/{tool.upper()}.md) | {len(unique_names)} | "
                       f"{len(data['groups'])} | [{tool}/{tool}_params.json]({tool}/{tool}_params.json) |")
    summary[tool] = {
        "display": title,
        "param_count": len(unique_names),
        "entry_count": entries,
        "group_count": len(data["groups"]),
        "groups": groups_meta,
        "used_keys": len([x for x in set(p["name"] for g in data["groups"] for p in g["params"])
                          if any(p.get("usage_count", 0) > 0 for g in data["groups"]
                                 for p in g["params"] if p["name"] == x)]),
        "top_keys": sorted(
            {(p["name"], p.get("usage_count", 0)) for g in data["groups"] for p in g["params"]
             if p.get("usage_count", 0) > 0},
            key=lambda t: (-t[1], t[0]),
        )[:12],
        "usage_scope": data.get("usage_scope", ""),
    }


def write_readme(summary: dict) -> None:
    lines = [
        "# VASP 生态工具参数集（Wannier90 / VTST / VASPsol / LOBSTER）",
        "",
        "把四套常用 VASP 工具（及插件）的**官方参数文档**整理成离线数据集，"
        "按各自官方文档的层级结构分目录存放；并额外提供**按官方示例使用频率排序的常用键清单**。",
        "",
        "| 工具 | 参数数 | 层级组数 | 数据 | 常用键清单 |",
        "| --- | --- | --- | --- | --- |",
    ]
    summary.pop("_lines", None)
    for tool, info in summary.items():
        lines.append(f"| [{info['display']}]({tool}/{tool.upper()}.md) | {info['param_count']} "
                     f"| {info['group_count']} | [{tool}/{tool}_params.json]({tool}/{tool}_params.json) "
                     f"| [{tool}/COMMON_KEYS.md]({tool}/COMMON_KEYS.md) |")
    lines.append("| [LOBSTER](lobster/LOBSTER.md) | 61 | 2 | "
                 "[lobster/lobster_params.json](lobster/lobster_params.json) | "
                 "[lobster/COMMON_KEYS.md](lobster/COMMON_KEYS.md) |")
    lines += [
        "",
        "LOBSTER 的资料来自官方 PDF（用户手册 / FAQ / CHANGELOG / 论文），"
        "由 `fetch_lobster.py` 生成，见 [`lobster/README.md`](lobster/README.md)。",
        "",
        "## 先用哪个文件",
        "",
        "| 你想做什么 | 打开 |",
        "| --- | --- |",
        "| 先搞清“我到底要写哪几个键” | [`COMMON_KEYS.md`](COMMON_KEYS.md)（总览）或各工具的 `COMMON_KEYS.md` |",
        "| 查某个键的默认值/类型/官方说明 | 各工具的 `*_params.json` 或对应层级目录下的 `<键名>.md` |",
        "| 看完整参数表（按官方层级分组） | [`ALL_TOOLS.md`](ALL_TOOLS.md) |",
        "| 查 LOBSTER 的 `lobsterin` 关键词 | [`lobster/lobsterin/`](lobster/lobsterin/) |",
        "",
        "## 目录结构",
        "",
        "每个工具一个子目录，内部按官方文档的层级再分一级目录，每个参数一份 Markdown：",
        "",
        "```text",
        "vasp_tools_params/",
        "├── wannier90/                # wannier90.x 的 seedname.win + postw90.x",
        "│   ├── WANNIER90.md          # 参数总表（按官方 Keyword List 分组）",
        "│   ├── wannier90_params.json # 全量数据（含正文）",
        "│   ├── seedname_win/…        # System / Job Control / Disentanglement …",
        "│   └── postw90/",
        "├── vtst/                     # 过渡态工具",
        "│   ├── VTST.md",
        "│   ├── neb/…  dimer/…  lanczos/…  optimizers/…  dymmat/…",
        "└── vaspsol/                  # 隐式溶剂化 / 电解质",
        "    ├── VASPSOL.md",
        "    ├── general/…  cavity/…  solvent/…  electrolyte/…  constant_potential/…",
        "```",
        "",
        "每个层级目录里的 `_INDEX.md` 列出该层所有参数（含默认值/类型/一句话说明）。",
        "",
        "## 背景：为什么是这些层级",
        "",
        "- **Wannier90** 的 `seedname.win` 参数在官方文档里分成两类：`wannier90.x` 按 Keyword List 划分为 "
        "System / Projection / Job Control / Disentanglement / Wannierise / Post-Processing，"
        "`postw90.x` 按功能模块划分为 Global variables / DOS / kpath / kslice / berry / Gyrotropic / "
        "BoltzWann / Generic Band Interpolation，目录即照此划分（因此是「程序 → 小节」两级）。",
        "- **VTST** 的 INCAR 参数按“方法族”组织：NEB、Dimer、Lanczos、Optimizers、"
        "Dynamical Matrix；`ICHAIN` 等参数被多个方法共用，会在每个用到它的方法目录里各出现一次，"
        "条目里标了 `归属`（VTST 参数 / VASP 标准标签）。",
        "- **VASPsol** 的 INCAR 参数按官方 README 的五个小节组织：General、Cavity definition、"
        "Solvent specification、Electrolyte specification、Constant potential calculations；"
        "部分参数只在 `ISOL=1`（线性局部模型）或 `ISOL=2`（非线性非局部模型）下有效，"
        "已记录在各自的“适用条件”里。",
        "- **LOBSTER**（另一个后处理程序，资料来自官方 PDF）按用户手册的层级："
        "`lobsterin` 关键词分 Standard commands / For experts only，另有输出文件、FAQ、"
        "CHANGELOG 与论文；见 [`lobster/README.md`](lobster/README.md)。",
        "",
        "## 常用键清单是怎么来的",
        "",
        "不是按“文档里被提到几次”，而是统计**官方示例文件里是否真的写了它**：",
        "",
        "- Wannier90：官方仓库里全部 `.win` 文件（examples + test-suite，共 170 个）",
        "- VTST：官网挂出的示例 INCAR（NEB / Dimer / Lanczos）",
        "- VASPsol：README 推荐的 INCAR 片段",
        "",
        "次数 = 该键出现在多少份示例文件里。这样得到的清单直接回答"
        "“想跑一次典型计算，最少要写哪几个键”。",
        "",
        "## 与 vasp_incar_params 的关系",
        "",
        "- [`../vasp_incar_params/`](../vasp_incar_params/) 是 **VASP 本体**的 INCAR 标签全集（613 个），"
        "例如接口开关 `LWANNIER90`、`LWANNIER90_RUN`、`KPAR`、`SPRING` 都在那里。",
        "- 本目录是**外挂工具自己的**参数：`LCLIMB`、`LSOL`、`EB_K`、`ICHAIN` 这类在 VASP Wiki 分类里"
        "查不到（已用 API 逐条核对过），只有工具官网/README 才有。",
        "- 两者配合使用：VASP 侧用 `LWANNIER90`/`LWANNIER90_RUN` 触发接口，工具侧用 `seedname.win` 里的 "
        "`num_wann`/`dis_win_min` 等控制行为；VTST 的 NEB 也是 VASP 侧 `IMAGES`/`IBRION` 配合 VTST 的 "
        "`LCLIMB`/`IOPT`。仓库现有代码里出现的标签都能在本目录或 `vasp_incar_params/` 里查到。",
        "",
        "## 更新",
        "",
        "```pwsh",
        "python fetch_tool_params.py              # 增量更新（含官方示例使用频率统计）",
        "python fetch_tool_params.py --refresh    # 全部重抓",
        "python fetch_tool_params.py --offline    # 不联网，用 .cache/ 重建",
        "python fetch_tool_params.py --tool vtst  # 只更新某一个工具",
        "",
        "python fetch_lobster.py                  # LOBSTER：读官方 PDF → 生成 lobster/",
        "python fetch_lobster.py --offline        # 用已缓存的 PDF 文本重建",
        "python fetch_lobster.py --pdf-dir DIR    # 指定 PDF 目录",
        "```",
        "",
        "`fetch_tool_params.py` 会下载 wannier90 官方源码包（约 220 MB）统计示例使用频率，"
        "缓存为 `.cache/wannier90_examples.tar.gz`，之后 `--offline` 可复用。",
        "`fetch_lobster.py` 依赖同目录的 `pdf_text.py`（纯标准库 PDF 文本提取）。",
        "",
        "## 注意",
        "",
        "- 内容版权归各项目所有：Wannier90（GPL）、VTST（见官网）、VASPsol（Apache-2.0）。"
        "本目录是本地检索副本，请以官方页面为准并引用原文。",
        "- 参数值是抓取时点的快照；工具版本升级后请用 `--refresh` 更新。",
        "- Wannier90 正文里的公式保留为 `$...$` / `$$...$$`（原始 LaTeX）。",
        "- **字段缺失说明**：VTST 与 VASPsol 的官方文档没有给出参数“类型”，因此这两套的 `类型` 字段"
        "大多为空（VTST 的 NEB 表有类型，已填上）；Wannier90 官方文档对“无默认值”的参数写作 "
        "`No default`，也照原样保留。空值不代表抓取失败。",
        "",
    ]
    (HERE / "README.md").write_text("\n".join(lines), encoding="utf-8")


# --------------------------------------------------------------------------- #
# 主流程
# --------------------------------------------------------------------------- #


def main() -> int:
    ap = argparse.ArgumentParser(description="抓取 Wannier90 / VTST / VASPsol 参数并整理为分层数据集")
    ap.add_argument("--refresh", action="store_true", help="忽略缓存，全部重新抓取")
    ap.add_argument("--offline", action="store_true", help="不联网，只用本地缓存重建产物")
    ap.add_argument("--tool", choices=["wannier90", "vtst", "vaspsol", "all"], default="all",
                    help="只处理某个工具")
    args = ap.parse_args()

    try:
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
        sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except Exception:  # noqa: BLE001
        pass

    CACHE.mkdir(parents=True, exist_ok=True)
    want = {"wannier90", "vtst", "vaspsol"} if args.tool == "all" else {args.tool}

    datas: list[dict] = []
    if "wannier90" in want:
        print("[1/3] 抓取 Wannier90 参数（wannier90.x / postw90.x）...")
        datas.append(attach_file_names(fetch_wannier90({}, args.refresh, args.offline)))
    if "vtst" in want:
        print("[2/3] 抓取 VTST 参数（NEB / Dimer / Lanczos / Optimizers / Dynamical Matrix）...")
        datas.append(attach_file_names(classify_vtst(fetch_vtst(args.refresh, args.offline))))
    if "vaspsol" in want:
        print("[3/3] 抓取 VASPsol 参数（README / USAGE.md）...")
        datas.append(attach_file_names(fetch_vaspsol(args.refresh, args.offline)))

    index_lines: list[str] = []
    summary: dict = {"_lines": index_lines}
    print("[写盘] 生成分层文档与索引 ...")
    usage_scope = {
        "wannier90": "wannier90 官方仓库里全部 .win 文件（examples + test-suite）",
        "vtst": "VTST 官网提供的示例 INCAR（NEB / Dimer / Lanczos）",
        "vaspsol": "VASPsol++ README 推荐的 INCAR 片段",
    }
    for data in datas:
        tool = data["tool"]
        print(f"      统计 {tool} 的官方示例使用频率 ...")
        try:
            if tool == "wannier90":
                counts = w90_example_usage(args.refresh, args.offline)
            elif tool == "vtst":
                counts = vtst_example_usage(args.refresh, args.offline)
            else:
                counts = vaspsol_example_usage(data)
        except Exception as exc:  # noqa: BLE001
            print(f"      [!] {tool} 使用频率统计失败：{exc}")
            counts = {}
        attach_usage(data, counts, usage_scope[tool])
        write_common_keys(data)
        if counts:
            n_used = sum(1 for g in data["groups"] for p in g["params"] if p["usage_count"] > 0)
            print(f"      {tool}: 官方示例里出现过 {n_used} 个键")
        emit_tool(tool, data, index_lines, summary)

    # 汇总 JSON + 总表
    all_json = {
        "fetched_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "tools": {
            tool: {
                "display": info["display"],
                "param_count": info["param_count"],
                "entry_count": info.get("entry_count", info["param_count"]),
                "groups": info["groups"],
            }
            for tool, info in summary.items() if tool != "_lines"
        },
    }
    (HERE / "all_tools_params.json").write_text(
        json.dumps(all_json, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    all_md = ["# VASP 生态工具参数总表", "", "| 工具 | 参数数 | 层级组数 | 数据文件 |", "| --- | --- | --- | --- |"]
    all_md += index_lines
    all_md += [""]
    for tool, info in summary.items():
        if tool == "_lines":
            continue
        all_md.append(f"## {info['display']}（{info['param_count']} 个参数）")
        all_md.append("")
        all_md.append("| 层级 | 参数数 | 说明 |")
        all_md.append("| --- | --- | --- |")
        for g in info["groups"]:
            all_md.append(f"| [{g['name']}]({tool}/{g['dir']}/_INDEX.md) | {g['count']} | {g.get('note', '')} |")
        all_md.append("")
        used = info.get("used_keys")
        if used:
            all_md.append(f"其中在官方示例里出现过的键 **{used}** 个，"
                          f"见 [`{tool}/COMMON_KEYS.md`]({tool}/COMMON_KEYS.md)。")
            all_md.append("")
    all_md.append("---")
    all_md.append("")
    all_md.append("由 `fetch_tool_params.py` 自动生成；每个参数的详细文档在其所属层级目录下。")
    all_md.append("LOBSTER 的资料由 `fetch_lobster.py` 生成，见 [`lobster/`](lobster/README.md)。")
    all_md.append("")
    (HERE / "ALL_TOOLS.md").write_text("\n".join(all_md), encoding="utf-8")

    # 顶层常用键总览
    common = ["# 常用键清单（按官方示例使用频率）", "",
              "三套工具的完整清单在各自目录里；这里是总览与结论。", "",
              "| 工具 | 收录键数 | 官方示例里出现过的 | 清单 |", "| --- | --- | --- | --- |"]
    for tool, info in summary.items():
        if tool == "_lines":
            continue
        common.append(f"| {info['display']} | {info['param_count']} | {info.get('used_keys', '—')} "
                      f"| [`{tool}/COMMON_KEYS.md`]({tool}/COMMON_KEYS.md) · "
                      f"[`common_keys.json`]({tool}/common_keys.json) |")
    common += ["", "## 最常用的几个", ""]
    for tool, info in summary.items():
        if tool == "_lines":
            continue
        keys = info.get("top_keys") or []
        if keys:
            common.append(f"- **{info['display']}**：" + "、".join(f"`{k[0]}`({k[1]})" for k in keys[:10]))
    common += ["", "## 统计口径", ""]
    for tool, info in summary.items():
        if tool == "_lines":
            continue
        common.append(f"- **{info['display']}**：{info.get('usage_scope', '')}")
    common += ["", "次数 = 该键在官方示例文件里出现的份数（最大值为示例总数）；"
                   "只反映官方文档的使用习惯，不代表对某个具体计算的必要性。", "",
               "由 `fetch_tool_params.py` 自动生成。", ""]
    (HERE / "COMMON_KEYS.md").write_text("\n".join(common), encoding="utf-8")
    write_readme(summary)

    print("完成：", ", ".join(f"{k}={v['param_count']}" for k, v in summary.items() if k != "_lines"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
