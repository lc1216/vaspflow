# -*- coding: utf-8 -*-
"""CP2KFLOW 共享内核 (Level 0 基础设施层)。

对应 vaspflow-ui 的 core.py：那里放 POSCAR 解析 / INCAR 智能改写 / OUTCAR 参数反演，
这里放 CP2K 侧的等价物，并且是全仓**唯一允许改写原始输入文件**的地方：

    parse_xyz / parse_cell        <- 结构资产解析 (对应 parse_poscar)
    Cp2kInput                     <- 层级化输入编辑器 (路径寻址 + 幂等 + 非破坏性)
    smart_modify_cp2k()           <- 顶层契约函数 (对应 smart_modify_incar)
    read_cp2k_out()               <- 输出反演 (对应 get_fft_grid_from_outcar)

核心差异（见技能 REFERENCE §5）：CP2K 输入是 &SECTION 嵌套树而非扁平 key=value，
全局键名替换会把不同节下的同名键一起改掉，因此这里按**节路径寻址**改写。
"""

import re
import shutil
from pathlib import Path

# ===========================================================================
# 母版资产清单 —— 换体系/换赝势只需改这里
# ===========================================================================
INPUT_CANDIDATES = ["cp2k.inp", "cp2k.in", "input.inp"]
COORD_CANDIDATES = ["cp2k.xyz", "coord.xyz", "structure.xyz", "cp2k.cell", "coord.cell"]
DATA_FILES = [
    "BASIS_MOLOPT", "BASIS_MOLOPT_UCL", "BASIS_SET", "GTH_POTENTIALS",
    "POTENTIAL", "MM_POTENTIAL", "basis_set", "potential",
]
# 续算/热启动资产
RESTART_COORD_CANDIDATES = ["geo_opt-pos-1.xyz", "md-pos-1.xyz", "cp2k-pos-1.xyz"]
WAVEFUNCTION_CANDIDATES = ["cp2k-RESTART.wfn", "RESTART.wfn"]
RESTART_FILE_CANDIDATES = ["cp2k-RESTART.wfn", "cp2k-restart.wfn", "RESTART"]

# CP2K 输出里的收敛/结束标记（用于离线判定"算完了没"）
OUT_END_MARKER = "PROGRAM ENDED AT"
OUT_FAIL_MARKERS = ("ABORT", "ERROR", "EXIT CODE: 1")


# ===========================================================================
# 结构资产解析
# ===========================================================================
def read_text(path):
    """稳健读取文本：容忍非 UTF-8 的赝势文件与 \\xa0 等脏字符。"""
    return Path(path).read_text(encoding="utf-8", errors="ignore").replace("\xa0", " ")


def write_text(path, text):
    Path(path).write_text(text, encoding="utf-8")


def _count_symbol(symbols, counts, sym):
    if sym in symbols:
        counts[symbols.index(sym)] += 1
    else:
        symbols.append(sym)
        counts.append(1)


def parse_xyz(xyz_path):
    """解析 XYZ 结构文件，返回 (symbols, counts)。

    与 parse_poscar 一样，解析失败显式抛 ValueError，而不是返回半成品。
    """
    path = Path(xyz_path)
    if not path.exists() or path.stat().st_size == 0:
        raise ValueError(f"未找到有效结构文件: {xyz_path}")

    lines = [l.strip() for l in read_text(path).splitlines() if l.strip()]
    if not lines:
        raise ValueError(f"{xyz_path} 为空文件！")

    try:
        n_atoms = int(lines[0].split()[0])
    except (ValueError, IndexError):
        raise ValueError(f"{xyz_path} 首行不是合法的原子数: {lines[0]!r}")

    body = lines[2:2 + n_atoms]
    if len(body) < n_atoms:
        raise ValueError(f"{xyz_path} 声明 {n_atoms} 个原子，实际只解析到 {len(body)} 行坐标！")

    symbols, counts = [], []
    for row in body:
        tokens = row.split()
        if len(tokens) < 4:
            raise ValueError(f"{xyz_path} 坐标行字段不足 (需要 元素 x y z): {row!r}")
        sym = re.sub(r"[^A-Za-z]", "", tokens[0]) or tokens[0]
        _count_symbol(symbols, counts, sym)
    return symbols, counts


def parse_cell(cell_path):
    """解析 CP2K 原生 .cell 结构 (CELLGEN/TOPOLOGY 文本块)，返回 (symbols, counts)。

    只做"读"：本工具不重写 .cell，需要改结构请交付 .xyz。
    """
    path = Path(cell_path)
    if not path.exists() or path.stat().st_size == 0:
        raise ValueError(f"未找到有效结构文件: {cell_path}")

    symbols, counts, in_atoms = [], [], False
    for line in read_text(path).splitlines():
        stripped = line.strip()
        if not stripped or stripped.startswith("#"):
            continue
        upper = stripped.upper()
        if upper.startswith("SCALED_POSITIONS") or upper.startswith("POSITIONS"):
            in_atoms = True
            continue
        if in_atoms:
            tokens = stripped.split()
            # 原子行以元素符号开头；全数字行是晶胞向量，标志该块结束
            if not tokens or not tokens[0][0].isalpha():
                in_atoms = False
                continue
            sym = re.sub(r"[^A-Za-z]", "", tokens[0])
            if sym:
                _count_symbol(symbols, counts, sym)

    if not symbols:
        raise ValueError(f"{cell_path} 中未解析到任何原子坐标！")
    return symbols, counts


def parse_structure(path):
    """按后缀自动选择解析器，返回 (symbols, counts)。"""
    path = Path(path)
    if path.suffix.lower() == ".cell":
        return parse_cell(path)
    return parse_xyz(path)


def summarize_structure(work_dir, coords_name="cp2k.xyz", context="体系"):
    """打印体系摘要（元素与原子数），对应 parse_poscar 在 vaspflow 里的角色。"""
    coords_path = Path(work_dir) / coords_name
    if not coords_path.exists():
        print("  [-] 警告: 未找到坐标文件，跳过体系拓扑摘要。")
        return None
    try:
        symbols, counts = parse_structure(coords_path)
    except ValueError as e:
        print(f"  [-] 警告: 结构解析失败 ({e})，跳过体系拓扑摘要。")
        return None
    formula = " ".join(f"{s}{c}" for s, c in zip(symbols, counts))
    print(f"  [√] [{context}] 结构拓扑确认: {formula} (共 {sum(counts)} 个原子)")
    return symbols, counts


# ===========================================================================
# 母版资产交割
# ===========================================================================
def resolve_master_input(base_dir):
    base_dir = Path(base_dir)
    for name in INPUT_CANDIDATES:
        candidate = base_dir / name
        if candidate.exists() and candidate.stat().st_size > 0:
            return candidate
    return None


def resolve_master_coords(base_dir):
    base_dir = Path(base_dir)
    for name in COORD_CANDIDATES:
        candidate = base_dir / name
        if candidate.exists() and candidate.stat().st_size > 0:
            return candidate
    return None


def copy_master_assets(target_dir, base_dir, inp_src, coord_src, include_data=True):
    """把母版环境平移进目标工作区，返回实际平移的文件名列表。

    与 vaspflow 各工作流的 `shutil.copy2` 段落位置一致，但集中实现一次。
    """
    target_dir, base_dir = Path(target_dir), Path(base_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    copied = []

    if inp_src and Path(inp_src).exists():
        shutil.copy2(inp_src, target_dir / "cp2k.inp")
        copied.append("cp2k.inp")
    if coord_src and Path(coord_src).exists():
        suffix = Path(coord_src).suffix.lower() or ".xyz"
        shutil.copy2(coord_src, target_dir / f"cp2k{suffix}")
        copied.append(f"cp2k{suffix}")

    if include_data:
        for name in DATA_FILES:
            src = base_dir / name
            if src.exists() and src.stat().st_size > 0:
                dst = target_dir / name
                # 大文件只在目标缺失/尺寸不一致时拷贝，重复装配不浪费 IO
                if not dst.exists() or dst.stat().st_size != src.stat().st_size:
                    shutil.copy2(src, dst)
                    copied.append(name)

    script_src = base_dir / "cp2k.slurm"
    if script_src.exists() and base_dir.resolve() != target_dir.resolve():
        shutil.copy2(script_src, target_dir / "cp2k.slurm")
        copied.append("cp2k.slurm")

    return copied


def detect_restart_assets(work_dir="."):
    """探测续算资产（波函数 / 上一步优化坐标），对应 get_fft_grid_from_outcar 的角色。"""
    work_dir = Path(work_dir)
    assets = {"coords": None, "wfn": None, "restart": None}
    for key, candidates in (("coords", RESTART_COORD_CANDIDATES),
                            ("wfn", WAVEFUNCTION_CANDIDATES),
                            ("restart", RESTART_FILE_CANDIDATES)):
        for name in candidates:
            candidate = work_dir / name
            if candidate.exists() and candidate.stat().st_size > 0:
                assets[key] = candidate
                break
    return assets


def last_frame_xyz(traj_path):
    """从 CP2K 多帧轨迹里切出最后一帧的 XYZ 文本。

    对应 vaspflow 的 CONTCAR 语义（上一轮算完的最终结构）。VASP 的 CONTCAR 天生单帧，
    CP2K 的 *-pos-1.xyz 是多帧轨迹，必须显式切最后一帧才等价。
    """
    lines = read_text(traj_path).splitlines()
    frames, idx = [], 0
    while idx < len(lines):
        stripped = lines[idx].strip()
        if not stripped:
            idx += 1
            continue
        try:
            n_atoms = int(stripped.split()[0])
        except ValueError:
            idx += 1
            continue
        end = idx + 2 + n_atoms
        if end > len(lines):
            break
        frames.append(lines[idx:end])
        idx = end
    if not frames:
        raise ValueError(f"{traj_path} 中未解析到任何完整帧！")
    return "\n".join(frames[-1]) + "\n"


def write_last_frame_snapshot(traj_path, dest_path):
    """把轨迹末帧写成单帧 XYZ（CONTCAR 的 CP2K 等价物），返回目标路径。"""
    dest = Path(dest_path)
    dest.write_text(last_frame_xyz(traj_path), encoding="utf-8")
    return dest


# ===========================================================================
# CP2K 输入文件：层级化、路径寻址编辑器
# ===========================================================================
_SECTION_RE = re.compile(r"^(?P<indent>\s*)(?P<name>&+[A-Za-z_][A-Za-z0-9_]*)")
_KEYWORD_RE = re.compile(
    r"^(?P<indent>\s*)(?P<key>[A-Za-z_][A-Za-z0-9_\-\.\[\]]*)"
    r"(?:\s+(?P<value>.*?))?\s*$"
)
_VAR_RE = re.compile(r"\{?\$\{?([A-Za-z_][A-Za-z0-9_]*)\}?\}?")


def _clean_value(value):
    """运行期比较用：剥引号与行尾注释、压缩空白。"""
    text = re.sub(r"\s+#.*$", "", (value or "").strip()).strip()
    if len(text) >= 2 and text[0] == text[-1] and text[0] in "\"'":
        text = text[1:-1]
    return text


def _format_value(value):
    """把 Python 值渲染成 CP2K 右侧字面量。

    含 `$`/`{` 的值视为 CP2K 变量引用不加引号；含空白的其它字符串自动加引号。
    """
    if isinstance(value, bool):
        return ".TRUE." if value else ".FALSE."
    if isinstance(value, (int, float)):
        return str(value)
    text = str(value)
    if any(ch in text for ch in "${\\"):
        return text
    if any(ch.isspace() for ch in text):
        return f'"{text}"'
    return text


def normalize_path(path):
    """统一寻址语法，返回 (节路径, 关键词)。

    支持：
        "GLOBAL/RUN_TYPE"                -> ("&GLOBAL", "RUN_TYPE")
        ("MOTION", "GEO_OPT", "MAX_ITER")-> ("&MOTION/&GEO_OPT", "MAX_ITER")
        "&MOTION &MD STEPS"              -> ("&MOTION/&MD", "STEPS")
        "RUN_TYPE"                       -> ("", "RUN_TYPE")   # 顶层关键词
    """
    if isinstance(path, (tuple, list)):
        tokens = [str(t) for t in path]
    else:
        tokens = [t for t in re.split(r"[/\s]+", str(path).strip()) if t]
    tokens = [t for t in tokens if t]
    if not tokens:
        raise ValueError("空的关键词路径！")
    keyword = tokens[-1]
    if keyword.startswith("&"):
        raise ValueError(f"关键词路径必须以关键词结尾，而不是节名: {path!r}")
    sections = [("&" + t.lstrip("&")).upper() for t in tokens[:-1]]
    return "/".join(sections), keyword.upper()


def normalize_section(section):
    """统一节寻址语法，返回 '&A/&B' 形式的规范节路径。"""
    if isinstance(section, (tuple, list)):
        tokens = [str(t) for t in section]
    else:
        tokens = [t for t in re.split(r"[/\s]+", str(section).strip()) if t]
    tokens = [t for t in tokens if t]
    if not tokens:
        raise ValueError("空的节路径！")
    return "/".join(("&" + t.lstrip("&")).upper() for t in tokens)


class Cp2kInput:
    """CP2K 输入文件的层级化编辑器。

    对齐 smart_modify_incar 的三条硬契约：
      1. **非破坏性**：只改动被点名的键/节所在行，其余行（含重复键与被注释的参考行）原样保留；
      2. **幂等**：连续改两次，第二次行为与第一次一致，文件 diff 只剩第一个改动；
      3. **可 diff 审查**：整行替换，保留缩进与行尾注释。
    外加 CP2K 必需的能力：按路径**整段剥离**（&MD … &END MD），不能只注释一行，
    否则 CP2K 会报 "section not allowed here"。
    """

    def __init__(self, path, encoding="utf-8", variables=None):
        self.path = Path(path)
        self.encoding = encoding
        self.variables = dict(variables or {})   # 让 {VAR} / ${VAR} 能被解析比较
        self.lines = self.path.read_text(encoding=encoding, errors="ignore").replace("\xa0", " ").splitlines()
        # 去掉 BOM：否则首行 "&GLOBAL" 会被当成普通关键词，路径寻址整体错位
        if self.lines:
            self.lines[0] = self.lines[0].lstrip("\ufeff")
        self.sections = []
        self.keywords = []
        # 待落盘的改动意向：整行替换 / 删除行号 / 在某行前插入
        self._replace = {}
        self._deletions = set()
        self._inserts = {}
        self._index()

    # -- 解析 -------------------------------------------------------------
    def _index(self):
        self.sections, self.keywords = [], []
        path_stack, open_stack = [], []
        for idx, line in enumerate(self.lines):
            stripped = line.strip()
            if not stripped or stripped.startswith("#"):
                continue
            if stripped.startswith("&"):
                match = _SECTION_RE.match(line)
                raw = match.group("name") if match else stripped.split()[0]
                name = ("&" + raw.lstrip("&")).upper()
                indent = line[:len(line) - len(line.lstrip())]
                if name == "&END":
                    if open_stack:
                        open_stack.pop()
                        path_stack.pop()
                    continue
                path_stack.append(name)
                open_stack.append(idx)
                self.sections.append({
                    "path": "/".join(path_stack),
                    "depth": len(path_stack) - 1,
                    "name": name,
                    "open": idx,
                    "close": None,
                })
                continue
            match = _KEYWORD_RE.match(line)
            if match and match.group("value") is not None:
                self.keywords.append({
                    "section": "/".join(path_stack),
                    "key": match.group("key").upper(),
                    "line": idx,
                    "value": _clean_value(match.group("value")),
                })
        for order, section in enumerate(self.sections):
            later = [s for s in self.sections[order + 1:] if s["depth"] <= section["depth"]]
            section["close"] = later[0]["open"] if later else len(self.lines)

    # -- 查询 -------------------------------------------------------------
    def find_section(self, section):
        target = normalize_section(section) if section else ""
        hits = [s for s in self.sections if s["path"] == target]
        return hits[-1] if hits else None

    def has_section(self, section):
        return self.find_section(section) is not None

    def find_keyword(self, section_path, key):
        key = key.upper()
        hits = [k for k in self.keywords if k["section"] == section_path and k["key"] == key]
        return hits[-1] if hits else None

    def resolve_variables(self, value):
        """把 {VAR} / ${VAR} 归一成实际值，用于"值有没有变"的判断。"""
        text = str(value)
        for _ in range(4):
            match = _VAR_RE.search(text)
            if not match:
                break
            name = match.group(1)
            if name not in self.variables:
                break
            text = text[:match.start()] + str(self.variables[name]) + text[match.end():]
        return _clean_value(text)

    def get(self, path, default=None):
        section, key = normalize_path(path)
        hit = self.find_keyword(section, key)
        return hit["value"] if hit else default

    def list_keywords(self, section=None):
        target = normalize_section(section) if section else None
        return [(k["section"], k["key"], k["value"]) for k in self.keywords
                if target is None or k["section"] == target]

    def summary(self):
        return {
            "sections": len(self.sections),
            "keywords": len(self.keywords),
            "top_level": [s["path"] for s in self.sections if s["depth"] == 0],
        }

    # -- 改写（全部只记意向，save() 时一次性落盘） --------------------------
    def set(self, path, value):
        """按路径写入关键词。返回 'updated' / 'inserted' / 'unchanged'。"""
        section, key = normalize_path(path)
        hit = self.find_keyword(section, key)
        literal = _format_value(value)

        if hit is not None:
            if self.resolve_variables(hit["value"]) == self.resolve_variables(literal):
                return "unchanged"
            old = self.lines[hit["line"]]
            indent = old[:len(old) - len(old.lstrip())]
            comment = re.search(r"\s+#.*$", old)
            self._replace[hit["line"]] = f"{indent}{key} {literal}{comment.group(0) if comment else ''}"
            hit["value"] = _clean_value(literal)
            return "updated"

        anchor, indent = self._insert_anchor(section)
        if anchor is None:
            # 目标节根本不存在：在文件末尾补一个最小节骨架
            name = section.split("/")[-1].lstrip("&")
            self._inserts.setdefault(len(self.lines), []).extend(
                ["", section, f"  {key} {literal}", f"&END {name}"])
            self.lines.append("")            # 占位：让后续追加插到骨架之后
            self._index()
            return "inserted"
        # 插到所属节的**开头**，而不是文件尾，避免掉出该节
        self._inserts.setdefault(anchor, []).append(f"{indent}{key} {literal}")
        return "inserted"

    def _insert_anchor(self, section_path):
        """新增关键词的插入位置（节内第一行）与缩进。"""
        if not section_path:
            return len(self.lines) - 1 if self.lines else 0, ""
        section = self.find_section(section_path)
        if section is None:
            return None, "  "
        anchor = section["open"] + 1
        indent = None
        for line in self.lines[section["open"] + 1:section["close"]]:
            if line.strip():
                indent = line[:len(line) - len(line.lstrip())]
                break
        if indent is None:
            parent = self.lines[section["open"]]
            indent = parent[:len(parent) - len(parent.lstrip())] + "  "
        return anchor, indent

    def ensure_section(self, section):
        """确保节存在（不存在则在文件末尾补一个空节）。返回 'present' / 'created'。"""
        if self.has_section(section):
            return "present"
        target = normalize_section(section)
        name = target.split("/")[-1].lstrip("&")
        self._inserts.setdefault(len(self.lines), []).extend(["", target, f"&END {name}"])
        self.lines.append("")
        self._index()
        return "created"

    def remove_keyword(self, path):
        """注释掉一个关键词（可逆，带 CP2KFLOW 标记）。返回 'disabled' / 'missing'。"""
        section, key = normalize_path(path)
        hit = self.find_keyword(section, key)
        if hit is None:
            return "missing"
        old = self.lines[hit["line"]]
        indent = old[:len(old) - len(old.lstrip())]
        self._replace[hit["line"]] = f"{indent}# {key} {hit['value']}  # Disabled by CP2KFLOW"
        return "disabled"

    def remove_section(self, section):
        """整段剥离一个节（含其所有子节），返回被删除的行数。

        任务切换时必须整段删：只注释 &MD 的开头，CP2K 仍会读到段内键并报错。
        """
        target = normalize_section(section)
        victims = [s for s in self.sections if s["path"] == target or s["path"].startswith(target + "/")]
        if not victims:
            return 0
        lines = set()
        for victim in victims:
            close = min(victim["close"], len(self.lines))
            lines.update(range(victim["open"], close))
            # 连 &END 行一起删掉（它位于 close 之前或就是 close 前一行的兄弟边界）
            for idx in range(victim["open"], min(close + 1, len(self.lines))):
                if self.lines[idx].strip().upper().startswith("&END"):
                    lines.add(idx)
                    break
        self._deletions |= lines
        for idx in sorted(lines):
            self._replace.pop(idx, None)
        return len(lines)

    # -- 落盘 -------------------------------------------------------------
    def render(self):
        """产出改后的全文（不写盘），供 diff 与测试使用。"""
        out = []
        for idx, line in enumerate(self.lines):
            if idx in self._deletions:
                continue
            for new_line in self._inserts.get(idx, []):
                out.append(new_line)
            out.append(self._replace.get(idx, line))
        for new_line in self._inserts.get(len(self.lines), []):
            out.append(new_line)
        return "\n".join(out).rstrip("\n") + "\n"

    def save(self, path=None):
        dest = Path(path) if path else self.path
        dest.write_text(self.render(), encoding=self.encoding)
        self._replace, self._deletions, self._inserts = {}, set(), {}
        self.lines = dest.read_text(encoding=self.encoding, errors="ignore").splitlines()
        self._index()
        return dest


def smart_modify_cp2k(inp_path, set_values=None, set_flags=None, remove_paths=None,
                      variables=None, append_missing=True, dry_run=False):
    """CP2K 输入改写契约函数（对应 smart_modify_incar）。

    参数
    ----
    set_values : {路径: 值}；路径可以是 "GLOBAL/RUN_TYPE"、("MOTION","MD","STEPS")
                 或 "&MOTION/&MD/TEMPERATURE"。值不存在时插入到所属节开头
                 （append_missing=False 则跳过）。
    set_flags  : {节路径: True} —— 只关心"该节是否存在"（如 &OT）。
    remove_paths : [路径] —— 以 & 结尾的项按**整段剥离**，否则注释掉该关键词。
    dry_run    : True 时只返回新文本，不落盘。

    返回执行报告 [(路径, 动作)]，动作取 updated/inserted/unchanged/disabled/
    created/present/missing/removed。
    """
    editor = Cp2kInput(inp_path, variables=variables)
    report = []

    for path, value in (set_values or {}).items():
        section, key = normalize_path(path)
        if not append_missing and editor.find_keyword(section, key) is None:
            report.append((path, "missing"))
            continue
        report.append((path, editor.set(path, value)))

    for section, wanted in (set_flags or {}).items():
        if not wanted:
            continue
        report.append((section, editor.ensure_section(section)))

    for path in (remove_paths or []):
        # 判定：以节名结尾（&MD）-> 整段剥离；以关键词结尾（STEPS）-> 只注释该行
        if isinstance(path, (tuple, list)):
            last = str(path[-1])
        else:
            tokens = [t for t in re.split(r"[/\s]+", str(path).strip()) if t]
            last = tokens[-1] if tokens else ""
        if last.startswith("&"):
            removed = editor.remove_section(path)
            report.append((path, "removed" if removed else "missing"))
        else:
            report.append((path, editor.remove_keyword(path)))

    if dry_run:
        return report, editor.render()
    editor.save()
    return report


# ===========================================================================
# CP2K 输出反演（离线可测：只吃一个文本文件）
# ===========================================================================
def read_cp2k_out(out_path):
    """解析 cp2k.out，返回状态摘要 dict。

    对应 get_fft_grid_from_outcar 的"从输出反演事实"角色，也是离线回归的判定入口：
    不依赖 Slurm，只依赖一个输出文件。

    返回 {'finished','failed','run_type','final_energy','scf_converged',
          'geo_steps','md_steps','errors'}
    """
    path = Path(out_path)
    if not path.exists():
        return {"finished": False, "failed": False, "run_type": None, "final_energy": None,
                "scf_converged": False, "geo_steps": 0, "md_steps": 0, "errors": ["输出文件不存在"]}

    text = read_text(path)
    info = {
        "finished": OUT_END_MARKER in text.upper(),
        "failed": False,
        "run_type": None,
        "final_energy": None,
        "scf_converged": "SCF run converged" in text,
        "geo_steps": 0,
        "md_steps": 0,
        "errors": [],
    }

    match = re.search(r"^\s*GLOBAL\|\s*Run type\s*\.*\s*(\S+)\s*$", text, re.M | re.I)
    if not match:
        match = re.search(r"RUN_TYPE\s+(\S+)", text)
    if match:
        info["run_type"] = match.group(1).strip(".").upper()

    energies = re.findall(r"^\s*ENERGY\|\s+Total FORCE_EVAL.*?:\s*([-+0-9.Eed]+)", text, re.M)
    if energies:
        try:
            info["final_energy"] = float(energies[-1].replace("D", "E"))
        except ValueError:
            pass
    info["geo_steps"] = len(re.findall(r"^\s*GEO_OPT\|", text, re.M))
    info["md_steps"] = len(re.findall(r"^\s*MD\|\s+Step number", text, re.M))

    for marker in OUT_FAIL_MARKERS:
        if marker in text.upper():
            info["errors"].append(marker)
    info["failed"] = bool(info["errors"])
    return info


def cp2k_job_finished(out_path):
    """离线收敛判定：喂一个 cp2k.out 就能回答"算完了没"（不依赖守护循环）。"""
    info = read_cp2k_out(out_path)
    return bool(info["finished"]) and not info["failed"]
