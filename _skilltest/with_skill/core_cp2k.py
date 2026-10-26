# -*- coding: utf-8 -*-
"""Level 0 基础设施层 —— CP2K 纯计算内核 (core)。

职责（与 Slurm / 提交完全无关）：

* 结构解析    ``parse_xyz`` / ``parse_cell`` / ``find_coord_source`` / ``detect_tm``
* 参数表      ``TM_DATA`` / ``TRANSITION_METALS`` / ``kind_magnetization``
* 输入读取    ``read_cp2k_inp`` / ``inherit_numerics``
* 输入改写    ``smart_modify_cp2k``   <-- 全仓唯一被允许改写 cp2k.inp 的地方
* 输出反演    ``read_cp2k_out`` / ``scf_run_converged`` / ``geo_opt_converged`` / ``md_completed``
* 磁盘判定    ``has_output`` / ``is_calc_finished``（双模式入口只看磁盘状态）
* 落盘与归集  ``stage_assets`` / ``write_report`` / ``collect_dir_for`` / ``pack_and_clean``

红线自检：本文件里既没有调度器命令字样，也不 import ``ui``、不 import 任何领域包。
"""

from __future__ import annotations

import re
import shutil
import tarfile
from pathlib import Path

# ---------------------------------------------------------------------------
# 0. 异常
# ---------------------------------------------------------------------------


class Cp2kInputError(Exception):
    """输入缺失/格式非法。

    与 vaspflow-ui 的 ``sys.exit(1)`` 不同：core 只负责抛，入口层统一兜底打印。
    这样 core 可以被离线样例直接 import 断言，而不会把测试进程一起杀掉。
    """


# ---------------------------------------------------------------------------
# 1. 参数表（与代码无关的化学常量，可直接复用）
# ---------------------------------------------------------------------------

TM_DATA = {
    # 3d
    "Sc": {"mag": 1.0, "u_default": 2.0, "u_range": (1.0, 3.0)},
    "Ti": {"mag": 2.0, "u_default": 3.0, "u_range": (2.0, 5.0)},
    "V": {"mag": 3.0, "u_default": 3.0, "u_range": (2.0, 5.0)},
    "Cr": {"mag": 4.0, "u_default": 3.5, "u_range": (2.0, 5.0)},
    "Mn": {"mag": 5.0, "u_default": 4.0, "u_range": (2.0, 6.0)},
    "Fe": {"mag": 4.0, "u_default": 4.0, "u_range": (2.0, 6.0)},
    "Co": {"mag": 3.0, "u_default": 3.5, "u_range": (2.0, 5.0)},
    "Ni": {"mag": 2.0, "u_default": 3.0, "u_range": (2.0, 5.0)},
    "Cu": {"mag": 1.0, "u_default": 3.0, "u_range": (2.0, 5.0)},
    "Zn": {"mag": 0.0, "u_default": 0.0, "u_range": (0.0, 0.0)},
    # 4d
    "Y": {"mag": 1.0, "u_default": 2.0, "u_range": (1.0, 3.0)},
    "Zr": {"mag": 2.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Nb": {"mag": 3.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Mo": {"mag": 4.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Tc": {"mag": 5.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Ru": {"mag": 4.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Rh": {"mag": 3.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Pd": {"mag": 2.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Ag": {"mag": 1.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Cd": {"mag": 0.0, "u_default": 0.0, "u_range": (0.0, 0.0)},
    # 5d（不含 La：La 的 4f 空壳不属于本表的高自旋序列）
    "Hf": {"mag": 2.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Ta": {"mag": 3.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "W": {"mag": 4.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Re": {"mag": 5.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Os": {"mag": 4.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Ir": {"mag": 3.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Pt": {"mag": 2.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Au": {"mag": 1.0, "u_default": 2.0, "u_range": (1.0, 4.0)},
    "Hg": {"mag": 0.0, "u_default": 0.0, "u_range": (0.0, 0.0)},
}
TRANSITION_METALS = tuple(TM_DATA)

#: 与母版互锁的数值参数（对应 VASP 侧的 "FFT 网格互锁"）。
#: CP2K 用 CUTOFF/REL_CUTOFF/NGRIDS 决定网格，换体系时若不同步会静默降精度。
INTERLOCK_KEYS = (
    ("FORCE_EVAL", "DFT", "MGRID", "CUTOFF"),
    ("FORCE_EVAL", "DFT", "MGRID", "REL_CUTOFF"),
    ("FORCE_EVAL", "DFT", "MGRID", "NGRIDS"),
    ("FORCE_EVAL", "DFT", "QS", "EPS_DEFAULT"),
    ("FORCE_EVAL", "DFT", "SCF", "EPS_SCF"),
    ("FORCE_EVAL", "DFT", "SCF", "MAX_SCF"),
)

#: 收敛/完成判据的字符串标记 —— 集中一处，便于按 CP2K 版本增补。
SCF_CONVERGED_MARKERS = ("SCF run converged in",)
SCF_FAILED_MARKERS = ("SCF run NOT converged", "SCF run did not converge")
GEO_OPT_DONE_MARKERS = (
    "GEOMETRY OPTIMIZATION COMPLETED",
    "Reached convergence in",
    "GEO_OPT| Convergence",
)
CELL_OPT_DONE_MARKERS = (
    "CELL OPTIMIZATION COMPLETED",
    "Reached convergence in",
    "CELL_OPT| Convergence",
)
PROGRAM_ENDED_MARKERS = ("PROGRAM ENDED AT", "PROGRAM ENDED")
#: CP2K 异常终止标记。注意 ``EXIT CODE: 0`` 是**正常**收尾（cp2k.popt 照例打印），
#: 所以这里只认显式 ``ABORT``，非零退出码另用正则判定。
ABORT_MARKERS = ("ABORT",)


# ---------------------------------------------------------------------------
# 2. 路径规范化 & 结构解析
# ---------------------------------------------------------------------------


def norm_path(path) -> tuple:
    """把 ``"FORCE_EVAL/DFT/MGRID/CUTOFF"`` 或 ``("FORCE_EVAL","DFT")`` 规范成大写元组。

    节元素可带标签选择器：``"FORCE_EVAL/SUBSYS/KIND:H"`` 只匹配 ``&KIND H``。
    """
    if isinstance(path, str):
        parts = [p for p in re.split(r"[/>]", path.strip()) if p.strip()]
    else:
        parts = list(path)
    out = []
    for p in parts:
        if isinstance(p, (tuple, list)):
            name = p[0] if len(p) > 0 else ""
            label = p[1] if len(p) > 1 else None
            out.append((str(name).strip().upper(), str(label).strip().upper() if label else None))
            continue
        name, _, label = str(p).partition(":")
        out.append((name.strip().upper(), label.strip().upper() or None))
    if not out:
        raise ValueError("空路径")
    return tuple(out)


def _is_empty(path: Path) -> bool:
    return (not path.exists()) or path.stat().st_size == 0


def parse_xyz(xyz_path="cp2k.xyz"):
    """读 CP2K/标准 XYZ：返回 ``(elements, counts, has_tm, total_atoms, only_metals)``。

    ``elements`` 是出现顺序去重后的符号列表，``counts`` 是 {符号: 个数}。
    """
    p = Path(xyz_path)
    if not p.exists():
        raise Cp2kInputError(f"坐标文件不存在: {p}")
    lines = p.read_text(encoding="utf-8", errors="replace").splitlines()
    if not lines or not lines[0].strip():
        raise Cp2kInputError(f"{p}: 首行缺少原子数")
    try:
        n = int(lines[0].split()[0])
    except ValueError as exc:
        raise Cp2kInputError(f"{p}: 首行原子数无法解析: {lines[0]!r}") from exc
    if len(lines) < 2 + n:
        raise Cp2kInputError(f"{p}: 声明 {n} 个原子但只找到 {max(0, len(lines) - 2)} 行坐标")

    elements, counts = [], {}
    for raw in lines[2 : 2 + n]:
        tok = raw.split()
        if not tok:
            raise Cp2kInputError(f"{p}: 坐标行缺少元素符号")
        sym = tok[0]
        if sym not in counts:
            elements.append(sym)
            counts[sym] = 0
        counts[sym] += 1
    total = sum(counts.values())
    has_tm = any(el in TM_DATA for el in elements)
    only_metals = bool(elements) and all(el in TM_DATA for el in elements)
    return elements, counts, has_tm, total, only_metals


def detect_tm(elements):
    """返回 elements 里属于过渡金属的子列表（保持原顺序）。"""
    return [el for el in elements if el in TM_DATA]


def parse_cell(cell_path="cp2k.cell"):
    """解析 CP2K ``.cell``：支持 ``A/B/C`` 向量式与 ``ABC``/``ALPHA_BETA_GMAMMA`` 标量式。

    返回 dict：``vectors``(3x3) / ``a,b,c`` / ``alpha,beta,gamma`` / ``volume``。
    """
    p = Path(cell_path)
    if not p.exists():
        raise Cp2kInputError(f"晶胞文件不存在: {p}")
    vecs = {}
    abc = None
    angles = None
    for raw in p.read_text(encoding="utf-8", errors="replace").splitlines():
        line = raw.split("!")[0].split("#")[0].strip()
        if not line:
            continue
        tok = line.split()
        head = tok[0].upper()
        if head in ("A", "B", "C") and len(tok) >= 4:
            try:
                vecs[head] = [float(x) for x in tok[1:4]]
            except ValueError as exc:
                raise Cp2kInputError(f"{p}: {head} 向量无法解析: {line!r}") from exc
        elif head == "ABC" and len(tok) >= 4:
            abc = [float(x) for x in tok[1:4]]
        elif head == "ALPHA_BETA_GAMMA" and len(tok) >= 4:
            angles = [float(x) for x in tok[1:4]]
    if len(vecs) != 3:
        raise Cp2kInputError(f"{p}: 需要 A/B/C 三条向量（找到 {sorted(vecs)}）")
    a_vec, b_vec, c_vec = vecs["A"], vecs["B"], vecs["C"]
    if abc is None:
        abc = [_norm(v) for v in (a_vec, b_vec, c_vec)]
    if angles is None:
        angles = [
            _angle(b_vec, c_vec),
            _angle(a_vec, c_vec),
            _angle(a_vec, b_vec),
        ]
    return {
        "vectors": [a_vec, b_vec, c_vec],
        "a": abc[0],
        "b": abc[1],
        "c": abc[2],
        "alpha": angles[0],
        "beta": angles[1],
        "gamma": angles[2],
        "volume": abs(_dot(a_vec, _cross(b_vec, c_vec))),
    }


def _dot(u, v):
    return sum(x * y for x, y in zip(u, v))


def _cross(u, v):
    return [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]]


def _norm(v):
    return _dot(v, v) ** 0.5


def _angle(u, v):
    import math

    nu, nv = _norm(u), _norm(v)
    if nu == 0 or nv == 0:
        return 0.0
    return math.degrees(math.acos(max(-1.0, min(1.0, _dot(u, v) / (nu * nv)))))


def find_coord_source(base_dir="."):
    """按 CP2K 惯例找结构来源：``cp2k.xyz`` → ``*.cell`` → 内嵌 ``&COORD`` 的 ``cp2k.inp``。

    返回 ``(path, kind)``；kind ∈ {"xyz","cell","inp"}；找不到返回 ``(None, None)``。
    """
    base = Path(base_dir)
    for name in ("cp2k.xyz", "coord.xyz", "structure.xyz"):
        cand = base / name
        if cand.exists() and cand.stat().st_size > 0:
            return cand, "xyz"
    for cand in sorted(base.glob("*.cell")):
        if cand.stat().st_size > 0:
            return cand, "cell"
    inp = base / "cp2k.inp"
    if not _is_empty(inp) and re.search(r"^\s*&COORD\b", inp.read_text(encoding="utf-8"), re.M | re.I):
        return inp, "inp"
    return None, None


# ---------------------------------------------------------------------------
# 3. 结构 → cp2k.inp 片段（建模类任务复用；本文件仍是唯一写输入的地方）
# ---------------------------------------------------------------------------


def kind_magnetization(elements, u_dict=None, context_name="体系"):
    """为过渡金属生成 ``&KIND`` 级磁矩建议。

    返回 ``{symbol: {"mag": float, "u": float}}``；无过渡金属时返回 ``{}``
    （调用方依赖该语义：**绝不能写出无值的 MAGNETIZATION 行**）。
    """
    u_dict = dict(u_dict or {})
    out = {}
    tms = detect_tm(elements)
    if not tms:
        return out
    for el in tms:
        entry = TM_DATA[el]
        if el in u_dict:
            u_val = float(u_dict[el])
        else:
            u_val = float(entry["u_default"])
        out[el] = {"mag": float(entry["mag"]), "u": u_val}
    if out:
        print(f"[*] {context_name}: 过渡金属 {list(out)} → 已给出 &KIND MAGNETIZATION / +U 建议")
    return out


def magnetization_overrides(mags):
    """把 ``kind_magnetization`` 的输出转成 ``smart_modify_cp2k`` 的 set_values。

    ``&KIND H`` 这样的带标签节用 ``KIND:H`` 选择器寻址；MAGNETIZATION 是
    ``&KIND`` 下的三级键，路径为 ``FORCE_EVAL/SUBSYS/KIND:H/MAGNETIZATION``。
    """
    sets = {}
    for sym, info in (mags or {}).items():
        sets[f"FORCE_EVAL/SUBSYS/KIND:{sym}/MAGNETIZATION"] = f"{info['mag']:.1f}"
    return sets


# ---------------------------------------------------------------------------
# 4. cp2k.inp 的读取与「按路径寻址」改写
# ---------------------------------------------------------------------------


class _Node:
    __slots__ = ("kind", "name", "label", "value", "comment", "indent", "raw", "end_raw", "children")

    def __init__(self, kind, raw="", indent="", name=None, label=None, value=None, comment=None):
        self.kind = kind  # root | section | keyword | raw
        self.raw = raw
        self.indent = indent
        self.name = name
        self.label = label
        self.value = value
        self.comment = comment
        self.end_raw = None
        self.children = []


_SEC_HEAD = re.compile(r"^\s*&([A-Za-z_][A-Za-z0-9_]*)\s*(.*?)\s*$")
_KEYWORD = re.compile(r"^(\s*)([A-Za-z_][A-Za-z0-9_]*)\s*(.*?)\s*$")
_COMMENT = re.compile(r"(?:^|\s)([!#].*)$")


def _split_comment(rest: str):
    m = _COMMENT.search(rest)
    if not m:
        return rest.strip(), None
    return rest[: m.start()].strip(), m.group(1).strip()


def _parse_tree(text: str) -> _Node:
    root = _Node("root")
    stack = [root]
    for raw in text.splitlines():
        stripped = raw.strip()
        if not stripped or stripped[0] in "!#":
            stack[-1].children.append(_Node("raw", raw))
            continue
        m = _SEC_HEAD.match(raw)
        if m:
            name, rest = m.group(1), m.group(2)
            if name.upper() == "END":
                if len(stack) > 1:
                    stack.pop().end_raw = raw
                else:
                    stack[-1].children.append(_Node("raw", raw))
                continue
            indent = raw[: len(raw) - len(raw.lstrip())]
            node = _Node("section", raw, indent, name=name, label=rest or None)
            stack[-1].children.append(node)
            stack.append(node)
            continue
        mk = _KEYWORD.match(raw)
        if mk:
            indent, key, rest = mk.group(1), mk.group(2), mk.group(3)
            value, comment = _split_comment(rest)
            stack[-1].children.append(_Node("keyword", raw, indent, name=key, value=value, comment=comment))
        else:
            stack[-1].children.append(_Node("raw", raw))
    return root


def _render_node(node: _Node, out: list):
    if node.kind == "root":
        for child in node.children:
            _render_node(child, out)
    elif node.kind == "raw":
        out.append(node.raw)
    elif node.kind == "keyword":
        out.append(node.raw if node.raw is not None else _keyword_line(node))
    else:  # section
        if node.raw is not None:
            out.append(node.raw)
        else:
            head = f"{node.indent}&{node.name}" + (f" {node.label}" if node.label else "")
            out.append(head)
        for child in node.children:
            _render_node(child, out)
        if node.end_raw is not None:
            out.append(node.end_raw)
        else:
            out.append(f"{node.indent}&END {node.name}")


def _keyword_line(node: _Node) -> str:
    line = f"{node.indent}{node.name} {node.value}"
    if node.comment:
        line += f" {node.comment}"
    return line


def _match(node: _Node, name: str, label):
    if node.kind != "section" or node.name.upper() != name:
        return False
    if label is None:
        return True
    return (node.label or "").strip().upper() == label


def _find_all(root: _Node, parts, leaf_keyword=False):
    """返回路径命中的节点列表。中间元素必须是节；末元素可为节或关键词。"""
    current = [root]
    for idx, (name, label) in enumerate(parts):
        last = idx == len(parts) - 1
        nxt = []
        for parent in current:
            for child in parent.children:
                if _match(child, name, label):
                    nxt.append(child)
                elif last and leaf_keyword and label is None and child.kind == "keyword" and child.name.upper() == name:
                    nxt.append(child)
        current = nxt
    return current


def _ensure_section(root: _Node, parts) -> _Node:
    """按路径建出缺失的节（幂等：已存在就直接复用）。"""
    current = root
    for depth, (name, label) in enumerate(parts):
        found = None
        for child in current.children:
            if _match(child, name, label):
                found = child
                break
        if found is None:
            found = _Node("section", None, "  " * depth, name=name, label=label)
            current.children.append(found)
        current = found
    return current


def _detach(root: _Node, target: _Node) -> bool:
    for child in list(root.children):
        if child is target:
            root.children.remove(child)
            return True
        if child.kind == "section" and _detach(child, target):
            return True
    return False


def read_cp2k_inp(inp_path, paths=None):
    """按路径读回 ``cp2k.inp`` 里的键值。

    返回 ``{规范路径元组: (值字符串, 行号)}``；未命中的路径不出现在结果里。
    """
    p = Path(inp_path)
    if _is_empty(p):
        raise Cp2kInputError(f"输入文件不存在或为空: {p}")
    text = p.read_text(encoding="utf-8", errors="replace")
    root = _parse_tree(text)
    line_of = _line_index(root)
    wanted = [norm_path(x) for x in paths] if paths else None
    result = {}

    def walk(node: _Node, prefix):
        for child in node.children:
            if child.kind == "section":
                walk(child, prefix + ((child.name.upper(), (child.label or "").strip().upper() or None),))
            elif child.kind == "keyword":
                key = prefix + ((child.name.upper(), None),)
                if wanted is None or key in wanted:
                    result.setdefault(key, (child.value, line_of.get(id(child), 0)))

    walk(root, ())
    return result


def _line_index(root: _Node):
    """按源码顺序给每个节点标行号（树序 == 原文顺序）。"""
    mapping = {}
    counter = 0

    def walk(node: _Node):
        nonlocal counter
        for child in node.children:
            counter += 1
            mapping[id(child)] = counter
            if child.kind == "section":
                walk(child)
                counter += 1  # &END 行

    walk(root)
    return mapping


def smart_modify_cp2k(inp_path, set_values=None, set_flags=None, remove_paths=None, append_missing=True):
    """**按路径寻址**改写 CP2K 输入（``&SECTION ... &END`` 嵌套格式）。

    参数
    ----
    set_values : ``{路径: 值}``      路径如 ``("GLOBAL","RUN_TYPE")`` / ``"MOTION/GEO_OPT/MAX_ITER"``
    set_flags  : ``{路径: True/False}``  True=确保该节存在；False=整段删除
    remove_paths : ``[路径, ...]``   整段/整键删除（切任务时剥离上一阶段的专属段）
    append_missing : 路径不存在时是否补建（含按需补建父节）

    与 ``smart_modify_incar`` 同构的三条契约：

    1. **非破坏性**：只动被点名的路径，其余行原样保留（含缩进、注释、重复键）；
    2. **幂等**：连跑两次结果字节一致（第二次检测到值相等即不重写该行）；
    3. **可 diff 审查**：返回值里逐条列出改了哪些路径，样例脚本据此断言。

    返回 ``{"set": [...], "created": [...], "removed": [...], "sections_added": [...]}``。
    """
    p = Path(inp_path)
    if _is_empty(p):
        raise Cp2kInputError(f"输入文件不存在或为空: {p}")
    original = p.read_text(encoding="utf-8")
    trailing_nl = original.endswith("\n")
    root = _parse_tree(original)
    changes = {"set": [], "created": [], "removed": [], "sections_added": []}

    # --- remove_paths：整段/整键删除 -------------------------------------
    for raw_path in remove_paths or ():
        parts = norm_path(raw_path)
        for node in _find_all(root, parts, leaf_keyword=True):
            if _detach(root, node):
                label = "节" if node.kind == "section" else "键"
                changes["removed"].append(_path_str(parts, label))

    # --- set_flags：确保节存在 / 删除节 ---------------------------------
    for raw_path, flag in (set_flags or {}).items():
        parts = norm_path(raw_path)
        hits = _find_all(root, parts)
        if flag:
            if not hits:
                if not append_missing:
                    raise Cp2kInputError(f"缺少节 {_path_str(parts)} 且 append_missing=False")
                _ensure_section(root, parts)
                changes["sections_added"].append(_path_str(parts))
        else:
            for node in hits:
                if _detach(root, node):
                    changes["removed"].append(_path_str(parts, "节"))

    # --- set_values：只改点名的键 ---------------------------------------
    for raw_path, value in (set_values or {}).items():
        parts = norm_path(raw_path)
        *parents, leaf = parts
        name, label = leaf
        hits = 0
        for parent in _find_all(root, parents):
            for child in parent.children:
                if child.kind != "keyword" or label is not None or child.name.upper() != name:
                    continue
                hits += 1
                new_value = str(value)
                if child.value != new_value:
                    old = child.value
                    child.value = new_value
                    child.raw = _keyword_line(child)
                    changes["set"].append(f"{_path_str(parts)}: {old!r} -> {new_value!r}")
        if hits == 0:
            if not append_missing:
                raise Cp2kInputError(f"缺少键 {_path_str(parts)} 且 append_missing=False")
            parent = _ensure_section(root, parents)
            node = _Node(
                "keyword",
                None,
                "  " * len(parents),
                name=name,
                value=str(value),
                comment=None,
            )
            parent.children.append(node)
            changes["created"].append(f"{_path_str(parts)} = {value}")

    lines = []
    _render_node(root, lines)
    new_text = "\n".join(lines) + ("\n" if trailing_nl or lines else "")
    if new_text != original:
        p.write_text(new_text, encoding="utf-8")
    return changes


def _path_str(parts, label="键"):
    return ("&" if label == "节" else "") + ".".join(
        f"{n}" + (f":{l}" if l else "") for n, l in norm_path(parts)
    )


def inherit_numerics(base_dir=".", keys=INTERLOCK_KEYS):
    """从母版 ``cp2k.inp`` 继承数值参数，形成 ``smart_modify_cp2k`` 的 set_values。

    对应 VASP 侧的 FFT 网格互锁：后续阶段（MD / SCF / CELL_OPT）必须与母版用同一套
    CUTOFF / REL_CUTOFF / EPS_SCF，否则能量不可比。**继承不到的不写**（绝不填空值）。
    """
    base = Path(base_dir)
    inp = base / "cp2k.inp"
    if _is_empty(inp):
        return {}
    found = read_cp2k_inp(inp, keys)
    return {key: value for key, (value, _ln) in found.items() if value not in (None, "")}


# ---------------------------------------------------------------------------
# 5. cp2k.out 反演（"从输出反演参数 + 完成判定"）
# ---------------------------------------------------------------------------

_ENERGY_LINE = re.compile(r"^\s*ENERGY\|(.*?):\s*(-?[\d.eE+-]+)\s*$")
_SCF_CONV = re.compile(r"SCF run converged in\s+(\d+)\s+steps")
_MD_STEP = re.compile(r"^\s*MD\|\s*Step number\s+(\d+)")
_MD_FIELD = {
    "time_fs": re.compile(r"^\s*MD\|\s*Time \[fs\]\s+(-?[\d.eE+-]+)"),
    "potential": re.compile(r"^\s*MD\|\s*Potential energy \[a\.u\.\]\s+(-?[\d.eE+-]+)"),
    "kinetic": re.compile(r"^\s*MD\|\s*Kinetic energy \[a\.u\.\]\s+(-?[\d.eE+-]+)"),
    "temperature": re.compile(r"^\s*MD\|\s*Temperature \[K\]\s+(-?[\d.eE+-]+)"),
    "conserved": re.compile(r"^\s*MD\|\s*CONSERVED QUANTITY \[a\.u\.\]\s+(-?[\d.eE+-]+)"),
}
_GEO_STEP = re.compile(r"^\s*(GEO_OPT|CELL_OPT)\|\s*Step number\s+(\d+)")
_EXIT_CODE = re.compile(r"EXIT CODE:\s*(-?\d+)")


def read_cp2k_out(out_path="cp2k.out"):
    """解析 ``cp2k.out``。

    识别的是 CP2K 真实输出的行前缀：``ENERGY|`` / ``MD|`` / ``GEO_OPT|`` / ``CELL_OPT|``
    / ``SCF run converged in N steps`` / ``PROGRAM ENDED AT``。

    返回 dict：``energies`` / ``final_energy`` / ``scf_steps`` / ``md_steps`` /
    ``md_trajectory`` / ``geo_opt_steps`` / ``scf_converged`` / ``completed`` / ``aborted``。
    """
    p = Path(out_path)
    info = {
        "path": str(p),
        "exists": p.exists(),
        "energies": [],
        "energy_labels": [],
        "final_energy": None,
        "scf_steps": None,
        "scf_converged": False,
        "md_steps": 0,
        "md_trajectory": [],
        "geo_opt_steps": 0,
        "completed": False,
        "aborted": False,
        "n_lines": 0,
    }
    if _is_empty(p):
        return info
    text = p.read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    info["n_lines"] = len(lines)

    current_md = None
    for raw in lines:
        m = _ENERGY_LINE.match(raw)
        if m:
            info["energy_labels"].append(m.group(1).strip())
            info["energies"].append(float(m.group(2)))
            continue
        m = _SCF_CONV.search(raw)
        if m:
            info["scf_steps"] = int(m.group(1))
            info["scf_converged"] = True
            continue
        m = _MD_STEP.match(raw)
        if m:
            info["md_steps"] += 1
            current_md = {"step": int(m.group(1))}
            info["md_trajectory"].append(current_md)
            continue
        m = _GEO_STEP.match(raw)
        if m:
            info["geo_opt_steps"] += 1
            continue
        if current_md is not None:
            for field, pattern in _MD_FIELD.items():
                mm = pattern.match(raw)
                if mm:
                    current_md[field] = float(mm.group(1))
                    break
        if any(marker in raw for marker in ABORT_MARKERS):
            info["aborted"] = True
        m = _EXIT_CODE.search(raw)
        if m and int(m.group(1)) != 0:
            info["aborted"] = True
    if info["energies"]:
        info["final_energy"] = info["energies"][-1]
    tail = "\n".join(lines[-400:])
    info["completed"] = any(marker in tail for marker in PROGRAM_ENDED_MARKERS)
    if any(marker in text for marker in SCF_FAILED_MARKERS):
        info["scf_converged"] = False
    return info


def scf_run_converged(out_path="cp2k.out") -> bool:
    """判定依据 1：最后一次 SCF 自洽是否收敛（可单独调用，喂个 out 文件就能判）。"""
    return read_cp2k_out(out_path)["scf_converged"]


def program_ended(out_path="cp2k.out") -> bool:
    """判定依据 2：CP2K 是否正常收尾（``PROGRAM ENDED AT``）。"""
    info = read_cp2k_out(out_path)
    return bool(info["completed"]) and not info["aborted"]


def geo_opt_converged(out_path="cp2k.out", run_type="GEO_OPT") -> bool:
    """判定依据 3：GEO_OPT / CELL_OPT 的收敛串（``cell_opt_converged`` 见下）。"""
    p = Path(out_path)
    if _is_empty(p):
        return False
    text = p.read_text(encoding="utf-8", errors="replace")
    markers = CELL_OPT_DONE_MARKERS if run_type.upper() == "CELL_OPT" else GEO_OPT_DONE_MARKERS
    return any(marker in text for marker in markers)


def cell_opt_converged(out_path="cp2k.out") -> bool:
    return geo_opt_converged(out_path, run_type="CELL_OPT")


def md_completed(out_path="cp2k.out", expect_steps=None) -> bool:
    """判定依据 4：MD 步数是否达标（``expect_steps`` 为 None 时只要求跑过步）。"""
    steps = read_cp2k_out(out_path)["md_steps"]
    if expect_steps is None:
        return steps > 0
    return steps >= int(expect_steps)


def has_output(work_dir=".") -> bool:
    """磁盘状态：``cp2k.out`` 存在且非空。"""
    return not _is_empty(Path(work_dir) / "cp2k.out")


def is_calc_finished(work_dir=".") -> bool:
    """双模式入口的**唯一**判定：只看磁盘状态，不看用户口头声明。

    条件：``cp2k.inp`` 与 ``cp2k.out`` 都非空，且 out 里有收尾标记。
    """
    d = Path(work_dir)
    if _is_empty(d / "cp2k.inp") or _is_empty(d / "cp2k.out"):
        return False
    return program_ended(d / "cp2k.out")


# ---------------------------------------------------------------------------
# 6. 落盘：资产拷贝 / 报告 / 归集打包
# ---------------------------------------------------------------------------


def stage_assets(base_dir, target_dir, names, nonempty_only=True):
    """把母版资产拷进目标目录（**只读母版、非空才拷**）。

    领域层禁止自己 ``open(...,'w')``；拷贝这一个动作也统一走这里，
    这样 ``grep -rn "write_text" <pkg>/`` 恒为 0 处。
    """
    base, target = Path(base_dir), Path(target_dir)
    target.mkdir(parents=True, exist_ok=True)
    copied, skipped = [], []
    for name in names:
        src = base / name
        if not src.exists():
            skipped.append((name, "缺失"))
            continue
        if nonempty_only and src.stat().st_size == 0:
            skipped.append((name, "空文件"))
            continue
        dst = target / name
        if src.resolve() == dst.resolve():
            copied.append(name)
            continue
        shutil.copy2(src, dst)
        copied.append(name)
    if copied:
        print(f"[+] 资产拷贝 {base.resolve().name or base} -> {target.name}: {', '.join(copied)}")
    for name, why in skipped:
        print(f"[~] 跳过 {name}（{why}）")
    return copied


def stage_script(base_dir, target_dir, script_name="cp2k.slurm"):
    """默认**继承母版脚本**：存在且非空才拷，否则返回 None（由调用方决定是否新生成）。"""
    src = Path(base_dir) / script_name
    if _is_empty(src):
        return None
    dst = Path(target_dir) / script_name
    Path(target_dir).mkdir(parents=True, exist_ok=True)
    if src.resolve() != dst.resolve():
        shutil.copy2(src, dst)
    print(f"[+] 继承母版作业脚本: {script_name}")
    return dst


def write_report(path, lines):
    """写文本报告（唯一允许写报告的 helper，保持领域层零 ``open(...,'w')``）。"""
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join(str(x) for x in lines) + "\n", encoding="utf-8")
    print(f"[+] 报告已写出: {p}")
    return p


def collect_dir_for(container, tag):
    """归集目录命名：**必须与作业目录不同名**（否则 rmtree 会把原始输出一起删掉）。"""
    container = Path(container)
    collect = container / f"{tag}_collected"
    if collect.resolve() == container.resolve():
        raise Cp2kInputError(f"归集目录不能等于作业目录: {collect}")
    return collect


def assert_collect_separate(collect_dir, protected_dirs):
    """红牌护栏：归集目录不得等于作业目录，也不得是作业目录的祖先。

    后者才是原项目真踩过的坑——归集目录若是作业目录的父目录，``rmtree(collect)``
    会连刚算完的原始输出一起删掉。
    """
    collect = Path(collect_dir).resolve()
    for d in protected_dirs:
        p = Path(d).resolve()
        if p == collect:
            raise Cp2kInputError(f"归集目录与作业目录同名: {collect}")
        if collect in p.parents:
            raise Cp2kInputError(f"归集目录 {collect} 是作业目录 {p} 的祖先，拒绝归档")
    return True


def pack_and_clean(collect_dir, archive_path=None, keep=False):
    """打包归集目录（tar.gz）后删除该目录本身；**绝不触碰作业目录**。"""
    collect = Path(collect_dir)
    if not collect.exists():
        raise Cp2kInputError(f"归集目录不存在: {collect}")
    if collect.resolve() == Path(".").resolve():
        raise Cp2kInputError("拒绝把当前工作目录当归集目录打包删除")
    archive = Path(archive_path) if archive_path else collect.with_suffix(".tar.gz")
    with tarfile.open(archive, "w:gz") as tar:
        for item in sorted(collect.rglob("*")):
            tar.add(item, arcname=str(Path(collect.name) / item.relative_to(collect)))
    print(f"[+] 归集打包: {archive}")
    if not keep:
        shutil.rmtree(collect)
        print(f"[+] 已清理归集目录 {collect.name}（作业目录内的原始输出未动）")
    return archive
