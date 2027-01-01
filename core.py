# -*- coding: utf-8 -*-
import os
import sys
import re
import math
from contextlib import contextmanager
import numpy as np
from pathlib import Path
from errors import VaspflowError

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    try:
        from ase.mep import NEB
    except ImportError:
        from ase.neb import NEB
    ASE_AVAILABLE = True
except ImportError:
    ase_read = ase_write = find_mic = NEB = None
    ASE_AVAILABLE = False

# 非金属元素（含类金属与惰性气体），用于"纯金属体系"判定。
# 放在模块级：parse_poscar 与 surf 的"基底金属"判定共用同一份定义。
NON_METALS = {'H', 'He', 'B', 'C', 'N', 'O', 'F', 'Ne', 'Si', 'P', 'S', 'Cl', 'Ar',
              'As', 'Se', 'Br', 'Kr', 'Te', 'I', 'Xe', 'At', 'Rn'}

# 含 4f/5f 电子的元素 —— 它们需要 LMAXMIX = 6（d 元素只要 4）
LANTHANIDES = (
    "La", "Ce", "Pr", "Nd", "Pm", "Sm", "Eu", "Gd", "Tb", "Dy",
    "Ho", "Er", "Tm", "Yb", "Lu",
)
ACTINIDES = (
    "Ac", "Th", "Pa", "U", "Np", "Pu", "Am", "Cm", "Bk", "Cf",
    "Es", "Fm", "Md", "No", "Lr",
)
F_BLOCK_ELEMENTS = set(LANTHANIDES) | set(ACTINIDES)


def has_f_block(elements) -> bool:
    """结构里是否有 f 区元素。"""
    return any(str(e).strip().capitalize() in F_BLOCK_ELEMENTS for e in (elements or []))


def apply_f_block_lmaxmix(incar_path, elements=None):
    """含 f 元素时把 LMAXMIX 提到 6。

    LMAXMIX 决定电荷混合时保留到多高阶的赝势分量：d 电子 4、f 电子 6。
    f 体系若只给 4，SCF 常常收敛很慢甚至发散。只在当前值 < 6 时才改，
    已经 ≥6 的保持用户设置。返回 True 表示做过修改。
    """
    from pathlib import Path as _Path

    if not has_f_block(elements):
        return False
    path = _Path(incar_path)
    if not path.exists():
        return False
    cur = None
    try:
        for raw in path.read_text(encoding="utf-8", errors="ignore").splitlines():
            line = raw.split("#")[0].split("!")[0]
            if "=" not in line:
                continue
            k, v = line.split("=", 1)
            if k.strip().upper() == "LMAXMIX":
                cur = v.split("(")[0].strip()
    except OSError:
        return False
    try:
        cur_val = int(float(cur)) if cur else 0
    except (TypeError, ValueError):
        cur_val = 0
    if cur_val >= 6:
        return False
    try:
        smart_modify_incar(path, {"LMAXMIX": 6})
        return True
    except Exception:
        return False


# f 区元素（镧系/锕系）的 MAGMOM 初值与 DFT+U 默认参数：
#   mag       : 常见氧化态下未成对 f 电子数（仅作初始猜测，闭壳层/不预设为 0）
#   u_default : 默认 Ueff (eV)；0.0 表示默认不加 U（LDAUL=-1），需要时交互/手工给非零值
#   l         : Hubbard 轨道角动量；f 轨道固定为 3（d 轨道为 2）
# 这些值只是起始建议，实际计算前请按体系氧化态/文献核对 U 与 MAGMOM。
F_BLOCK_DATA = {
    "La": {"mag": 0.0, "u_default": 0.0, "u_range": "0.0", "l": 3},
    "Ce": {"mag": 1.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Pr": {"mag": 2.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Nd": {"mag": 3.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Pm": {"mag": 4.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Sm": {"mag": 5.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Eu": {"mag": 6.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Gd": {"mag": 7.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Tb": {"mag": 6.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Dy": {"mag": 5.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Ho": {"mag": 4.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Er": {"mag": 3.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Tm": {"mag": 2.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Yb": {"mag": 1.0, "u_default": 4.5, "u_range": "4.0 - 5.0", "l": 3},
    "Lu": {"mag": 0.0, "u_default": 0.0, "u_range": "0.0", "l": 3},
    "Ac": {"mag": 0.0, "u_default": 0.0, "u_range": "0.0", "l": 3},
    "Th": {"mag": 0.0, "u_default": 0.0, "u_range": "0.0", "l": 3},
    "Pa": {"mag": 1.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "U":  {"mag": 2.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Np": {"mag": 3.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Pu": {"mag": 4.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Am": {"mag": 6.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Cm": {"mag": 7.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Bk": {"mag": 6.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Cf": {"mag": 5.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Es": {"mag": 4.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Fm": {"mag": 3.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Md": {"mag": 2.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "No": {"mag": 1.0, "u_default": 4.0, "u_range": "3.0 - 6.0", "l": 3},
    "Lr": {"mag": 0.0, "u_default": 0.0, "u_range": "0.0", "l": 3},
}

TM_DATA = {
    'Sc': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 3.0'},
    'Ti': {'mag': 2.0, 'u_default': 3.0, 'u_range': '2.5 - 4.0'},
    'V':  {'mag': 3.0, 'u_default': 3.1, 'u_range': '3.0 - 4.0'},
    'Cr': {'mag': 4.0, 'u_default': 3.5, 'u_range': '3.0 - 4.0'},
    'Mn': {'mag': 5.0, 'u_default': 4.0, 'u_range': '3.9 - 5.0'},
    'Fe': {'mag': 4.0, 'u_default': 4.5, 'u_range': '4.0 - 5.3'},
    'Co': {'mag': 3.0, 'u_default': 3.3, 'u_range': '3.0 - 5.0'},
    'Ni': {'mag': 2.0, 'u_default': 6.2, 'u_range': '5.0 - 6.5'},
    'Cu': {'mag': 1.0, 'u_default': 4.0, 'u_range': '4.0 - 5.0'},
    'Zn': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Y':  {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Zr': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Nb': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 2.0'},
    'Mo': {'mag': 3.0, 'u_default': 4.38,'u_range': '2.0 - 4.5'},
    'Tc': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ru': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0 - 3.0'},
    'Rh': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Pd': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ag': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Cd': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Hf': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ta': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0 - 2.0'},
    'W':  {'mag': 3.0, 'u_default': 0.0, 'u_range': '0.0 - 4.0'},
    'Re': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Os': {'mag': 1.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Ir': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Pt': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Au': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    'Hg': {'mag': 0.0, 'u_default': 0.0, 'u_range': '0.0'},
    # 镧系/锕系：4f/5f 电子，LDAUL 用 3；统一由 F_BLOCK_DATA 提供完整条目
}
TM_DATA.update(F_BLOCK_DATA)
TRANSITION_METALS = set(TM_DATA.keys())

def _read_poscar_components(poscar_path="POSCAR"):
    """全仓唯一的 POSCAR 结构读取内核。

    返回 (lattice, elements, counts, cart_coords)；解析失败抛 ValueError。
    保留标题行占位（标题为空也不会整体错位），支持 VASP4/5、Selective dynamics、
    Direct/Cartesian/Kartesian 以及 VASP 的负标度（按目标体积解释）。
    """
    path = Path(poscar_path)
    if not path.is_file() or path.stat().st_size == 0:
        raise ValueError(f"未找到有效结构文件 {poscar_path}")
    with open(path, 'r', encoding='utf-8', errors='ignore') as f:
        raw_lines = f.readlines()

    def _need(idx, what):
        if idx >= len(raw_lines):
            raise ValueError(f"{poscar_path} 文件行数不足，缺少{what}")
        return raw_lines[idx]

    # POSCAR 前 5 行固定占位: 0:Title, 1:Scale, 2/3/4:Lattice。
    scale_tokens = _need(1, "标度行").split()
    if not scale_tokens:
        raise ValueError(f"{poscar_path} 标度行为空")
    try:
        raw_scale = float(scale_tokens[0])
        raw_lattice = np.array([
            [float(x) for x in _need(i, "点阵行").split()[:3]]
            for i in (2, 3, 4)
        ], dtype=float)
    except (TypeError, ValueError):
        raise ValueError(f"{poscar_path} 的点阵/标度行格式异常")
    if raw_lattice.shape != (3, 3):
        raise ValueError(f"{poscar_path} 的点阵行不足 3 列")

    # VASP: 标度为负时表示目标晶胞体积；按体积比开立方得到实际长度因子
    if raw_scale < 0:
        volume = abs(float(np.linalg.det(raw_lattice)))
        if volume <= 0:
            raise ValueError(f"{poscar_path} 点阵体积为零，无法解释负标度")
        scale = (abs(raw_scale) / volume) ** (1.0 / 3.0)
    else:
        scale = raw_scale
    lattice = raw_lattice * scale

    tokens = _need(5, "元素名称/原子计数行").split()
    if not tokens:
        raise ValueError(f"{poscar_path} 缺少元素名称/原子计数行")
    if tokens[0].isalpha():
        elements = tokens
        next_idx = 7
        count_line = _need(6, "原子计数行")
        try:
            counts = [int(x) for x in count_line.split()]
        except ValueError:
            raise ValueError(f"{poscar_path} 原子计数行格式异常: {count_line.strip()}")
    else:
        try:
            counts = [int(x) for x in tokens]
        except ValueError:
            raise ValueError(f"{poscar_path} 无法解析元素或原子数: {' '.join(tokens)}")
        elements = [f"X{i+1}" for i in range(len(counts))]
        next_idx = 6

    # 跳过可选的 Selective dynamics 行
    if next_idx < len(raw_lines):
        head = raw_lines[next_idx].strip().split()
        if head and head[0][:1].lower() == 's':
            next_idx += 1
    if next_idx >= len(raw_lines):
        raise ValueError(f"{poscar_path} 缺少坐标类型行")
    coord_head = raw_lines[next_idx].strip().split()
    if not coord_head:
        raise ValueError(f"{poscar_path} 坐标类型行为空")
    flag = coord_head[0][0].lower()
    if flag in ('d', 'f'):
        is_direct = True
    elif flag in ('c', 'k'):
        is_direct = False
    else:
        raise ValueError(f"{poscar_path} 无法识别的坐标类型: {coord_head[0]}")
    coord_start = next_idx + 1

    total_atoms = sum(counts)
    coords = []
    idx = coord_start
    while idx < len(raw_lines) and len(coords) < total_atoms:
        parts = raw_lines[idx].split()
        idx += 1
        if not parts:
            continue
        if len(parts) < 3:
            raise ValueError(f"{poscar_path} 第 {idx} 行坐标格式异常: {raw_lines[idx-1].strip()}")
        try:
            coords.append([float(x) for x in parts[:3]])
        except ValueError:
            raise ValueError(f"{poscar_path} 第 {idx} 行坐标格式异常: {raw_lines[idx-1].strip()}")
    if len(coords) != total_atoms:
        raise ValueError(f"{poscar_path} 坐标行数 {len(coords)} 与原子总数 {total_atoms} 不符")

    coords_arr = np.array(coords, dtype=float)
    cart = np.dot(coords_arr, lattice) if is_direct else coords_arr * scale
    return lattice, elements, counts, cart


def parse_poscar(poscar_path="POSCAR"):
    """解析 POSCAR 的元素/计数并返回 (elements, counts, has_tm, total_atoms, only_metals)。

    结构读取统一走 _read_poscar_components；失败时抛出 VaspflowError（CLI 入口转为退出码 1）。
    新代码可改用 read_poscar_geometry 或 _read_poscar_components（抛 ValueError/OSError）。
    """
    try:
        _lattice, elements, counts, _cart = _read_poscar_components(poscar_path)
    except (ValueError, OSError) as exc:
        raise VaspflowError(f"V-MATE 错误: {exc}！") from exc
    total_atoms = sum(counts)
    has_tm = any(el in TRANSITION_METALS for el in elements)
    only_metals = all(el not in NON_METALS for el in elements)
    return elements, counts, has_tm, total_atoms, only_metals

# 是否允许在 INCAR 改写时交互询问 LREAL=.FALSE.（仅 CLI 入口开启；库调用/测试默认关闭）
F_BLOCK_LREAL_PROMPT_ENABLED = False
_F_BLOCK_LREAL_ASKED = False
_F_BLOCK_LREAL_ANSWER = False

_F_U_NO_NEED = ("La", "Lu", "Ac", "Th", "Lr")
_F_U_STRONG = ("Ce", "Eu", "Yb")
_F_BLOCK_ADVICE_SEEN = set()


def f_block_u_advice_lines(elements, current_u=None, context_name=None):
    """生成 f 区元素（镧系/锕系）的 U 值设置建议（纯文本行，不打印）。"""
    present = []
    for e in (elements or []):
        el = str(e).strip().capitalize()
        if el in F_BLOCK_ELEMENTS and el not in present:
            present.append(el)
    if not present:
        return []
    head = "[!] 检测到 f 区元素"
    if context_name:
        head += f"（{context_name}）"
    head += " —— DFT+U 设置建议（仅作起始参考，请按氧化态与文献核对）:"
    lines = ["", head]
    for el in present:
        data = F_BLOCK_DATA.get(el, {})
        u_def = float(data.get("u_default", 0.0))
        rng = data.get("u_range", "0.0")
        cur = None
        if current_u is not None:
            try:
                if el in current_u:
                    cur = float(current_u[el])
            except (TypeError, ValueError):
                cur = None
        if el in _F_U_NO_NEED or abs(u_def) < 1e-12:
            note = "4f/5f 空壳或全满（闭壳），通常不需要加 U"
            sug = "建议 Ueff=0（LDAUL=-1，LDAUU=0）"
        elif el in _F_U_STRONG:
            note = "4f 强关联/混合价元素，做带隙、缺陷、氧化还原或磁性时通常建议加 U（或用 HSE06 交叉验证）"
            sug = f"建议 Ueff≈{u_def:g} eV（参考范围 {rng}；Ueff=U-J，LDAUTYPE=2）"
        elif el in ACTINIDES:
            note = "开壳 5f 元素，通常建议加 U；5f 比 4f 更巡游，具体值需按体系/文献核对"
            sug = f"建议 Ueff≈{u_def:g} eV（参考范围 {rng}）"
        else:
            note = "开壳 4f 元素：电子结构/缺陷/磁性/氧化还原建议加 U 或 HSE06；纯结构弛豫可先不加"
            sug = f"建议 Ueff≈{u_def:g} eV（参考范围 {rng}）"
        lines.append(f"  - {el}: {note}")
        cur_txt = ""
        if cur is not None:
            cur_txt = (f"；当前采用值={cur:g} eV" if abs(cur) > 1e-12
                       else "；当前采用值=0（不加 U）")
        lines.append(f"      {sug}{cur_txt}")
    lines.append("  · 加 U: LDAUL=3、LDAUU≠0；不加 U: LDAUL=-1、LDAUU=0；含 f 元素时 LMAXMIX=6（自动补齐）")
    lines.append("  · 以上只是 vaspflow 默认建议，不是必须；可在交互提示中输入或手动修改 INCAR")
    lines.append("  · SCF 震荡/EDDDAV(ZHEGV) 失败：先确认 LMAXMIX=6；可试 ALGO=Normal、ISYM=0、LASPH=.TRUE.、LREAL=.FALSE.")
    return lines


def print_f_block_u_advice(elements, current_u=None, context_name=None, once=True):
    """打印 f 区 U 建议；once=True 时同一进程内相同元素集合只打印一次。"""
    lines = f_block_u_advice_lines(elements, current_u=current_u, context_name=context_name)
    if not lines:
        return
    present = []
    for e in (elements or []):
        el = str(e).strip().capitalize()
        if el in F_BLOCK_ELEMENTS and el not in present:
            present.append(el)
    key = tuple(sorted(present))
    if once and key in _F_BLOCK_ADVICE_SEEN:
        return
    _F_BLOCK_ADVICE_SEEN.add(key)
    print("\n".join(lines))


def hubbard_l_token(el, u_val):
    """DFT+U 的 LDAUL 取值：U=0 -> -1（不给 U）；否则按元素轨道取 l（f 区=3，其余=2）。"""
    try:
        if abs(float(u_val)) < 0.01:
            return "-1"
    except (TypeError, ValueError):
        return "-1"
    data = TM_DATA.get(el)
    return str(data.get("l", 2)) if data else "-1"


def setup_magmom_and_u(elements, counts, has_tm, context_name="体系", u_dict=None):
    if not has_tm:
        return "", "", "", ""
    # 检测到镧系/锕系时先打印 U 值设置建议（u_dict 已有值也会提示当前采用值）
    print_f_block_u_advice(elements, current_u=u_dict, context_name=context_name)
    magmom_list, ldaul, ldauu, ldauj = [], [], [], []
    for el, count in zip(elements, counts):
        if el in TRANSITION_METALS:
            data = TM_DATA[el]
            magmom_list.append(f"{count}*{data['mag']}")
            if u_dict is not None and el in u_dict:
                u_val = u_dict[el]
            else:
                default_u = data['u_default']
                u_val = default_u
                interactive = False
                try:
                    interactive = bool(sys.stdin.isatty())
                except Exception:
                    interactive = False
                if interactive:
                    print(f"\n[*] V-MATE 检测到 [{context_name}] 存在过渡金属/镧系/锕系元素，准备配置磁矩与 DFT+U...")
                    prompt = f"  [?] 请输入 {context_name} 中 {el} 的 U值 (范围: {data['u_range']}, 回车默认: {default_u}): "
                    try:
                        u_input = input(prompt).strip()
                        u_val = float(u_input) if u_input else default_u
                    except (EOFError, KeyboardInterrupt, OSError, ValueError):
                        u_val = default_u
                else:
                    print(f"  [i] 非交互环境：{el} 的 U 值采用默认 {default_u} eV")
                if u_dict is not None:
                    u_dict[el] = u_val
            # d 电子填 2，f 电子（镧系/锕系）填 3；U=0 时不写轨道（LDAUL=-1）
            ldaul.append(hubbard_l_token(el, u_val))
            ldauu.append(str(u_val))
            ldauj.append("0")
        else:
            magmom_list.append(f"{count}*0")
            ldaul.append("-1")
            ldauu.append("0")
            ldauj.append("0")
    return " ".join(magmom_list), " ".join(ldaul), " ".join(ldauu), " ".join(ldauj)

def get_fft_grid_from_outcar(source_dir="."):
    outcar_path = Path(source_dir) / "OUTCAR"
    if not outcar_path.exists(): 
        return None
    with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if "dimension" in line.lower() and "ngxf" in line.lower() and "support" not in line.lower():
                mx = re.search(r"NGXF\s*=\s*(\d+)", line, re.IGNORECASE)
                my = re.search(r"NGYF\s*=\s*(\d+)", line, re.IGNORECASE)
                mz = re.search(r"NGZF\s*=\s*(\d+)", line, re.IGNORECASE)
                if mx and my and mz:
                    return {"NGXF": mx.group(1), "NGYF": my.group(1), "NGZF": mz.group(1)}
    return None

def get_kspacing_from_kpoints(kpoints_path="KPOINTS"):
    p = Path(kpoints_path)
    if p.exists():
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            first_line = f.readline()
            match = re.search(r"K-Spacing(?:.*?):\s*([\d\.]+)", first_line, re.IGNORECASE)
            if match:
                return match.group(1).strip()
    return None

def expand_magmom(value, nions):
    """把 "18*0 4*3.0" 这类缩写展开成 nions 个显式值。

    起因：VASP 对 MAGMOM 缩写（`N*value`）的解析在不同版本/写法下会数错个数，
    报 "You have set 69 value(s) for MAGMOM; however ... NIONS=65"。
    写 INCAR 时直接展开成逐个数值，个数与 POSCAR 的 NIONS 严格对齐就不会再犯。
    """
    if not isinstance(value, str) or '*' not in value:
        return value
    vals = []
    for tok in value.replace(',', ' ').split():
        m = re.fullmatch(r'(\d+)\*([-+]?\d*\.?\d+)', tok)
        if m:
            vals.extend([m.group(2)] * int(m.group(1)))
        elif re.fullmatch(r'[-+]?\d*\.?\d+', tok):
            vals.append(tok)
    if not vals:
        return value
    nions = int(nions or 0)
    if nions > 0 and len(vals) != nions:
        vals = vals[:nions] if len(vals) > nions else vals + ['0'] * (nions - len(vals))
    return ' '.join(vals)


LIST_KEYS = {'MAGMOM', 'LDAUL', 'LDAUU', 'LDAUJ', 'LDAUQ'}


def magmom_for_incar(value, nions):
    """MAGMOM 写成紧凑的 N*value 形式；个数不符时展开并提示。

    VASP 解析 MAGMOM 时会把**整行**的 token 都数一遍，所以这一行绝不能带
    行尾描述（"(Set this parameters manually)" 里的 4 个单词会让它多数 4 个值，
    报 "You have set 69 value(s) for MAGMOM; however ... NIONS=65"）。
    """
    if not isinstance(value, str):
        return value
    n = 0
    for tok in value.replace(',', ' ').split():
        m = re.fullmatch(r'(\d+)\*([-+]?\d*\.?\d+)', tok)
        if m:
            n += int(m.group(1))
        elif re.fullmatch(r'[-+]?\d*\.?\d+', tok):
            n += 1
    nions = int(nions or 0)
    if nions and n != nions:
        print(f"  [!] MAGMOM 展开后是 {n} 个值，NIONS = {nions}，已自动对齐（展开成逐个数值）")
        return expand_magmom(value, nions)
    return value


def _nions_beside(incar_path):
    """读 INCAR 同目录 POSCAR/CONTCAR 的 NIONS；读不到返回 0。

    复用统一 POSCAR 内核，避免 VASP4/空标题行/Selective dynamics 时取错行。
    """
    base = Path(incar_path).parent
    for name in ('POSCAR', 'CONTCAR'):
        p = base / name
        if not p.is_file() or p.stat().st_size == 0:
            continue
        try:
            _lattice, _elements, counts, _cart = _read_poscar_components(p)
            return sum(counts)
        except Exception:
            continue
    return 0


def _elements_beside_incar(incar_path):
    """读取 INCAR 同目录的 POSCAR/CONTCAR 的元素列表；读不到返回 []。"""
    d = Path(incar_path).parent
    for name in ("POSCAR", "CONTCAR"):
        p = d / name
        if p.is_file() and p.stat().st_size > 0:
            try:
                _cell, elements, _counts, _cart = read_poscar_geometry(p)
                if elements:
                    return list(elements)
            except Exception:
                pass
    return []


def _maybe_prompt_f_block_lreal(f_elements, lines, local_overrides, disabled_upper):
    """检测到 f 区元素且当前 LREAL 不是 .FALSE. 时，交互询问是否设为 .FALSE.。

    仅在 CLI 入口开启（F_BLOCK_LREAL_PROMPT_ENABLED=True）且 stdin 为终端时询问；
    同一进程只问一次，答案复用于后续所有目录。PREC 不是逻辑值，因此这里处理的是 LREAL。
    """
    global _F_BLOCK_LREAL_ASKED, _F_BLOCK_LREAL_ANSWER
    if "LREAL" in disabled_upper:
        return
    f_els = []
    for _e in (f_elements or []):
        _el = str(_e).strip().capitalize()
        if _el in F_BLOCK_ELEMENTS and _el not in f_els:
            f_els.append(_el)
    if not f_els:
        return
    cur_val = None
    for k in list(local_overrides.keys()):
        if str(k).upper() == "LREAL":
            cur_val = local_overrides.pop(k)
            local_overrides["LREAL"] = cur_val
            break
    if cur_val is None:
        for _line in lines:
            _clean = _line.split("#")[0].split("!")[0]
            if "=" in _clean:
                _k, _v = _clean.split("=", 1)
                if _k.strip().upper() == "LREAL":
                    cur_val = _v.strip().split("(")[0].strip()
    if cur_val is not None and str(cur_val).strip().lower() in (".false.", "false", ".f.", "f"):
        return
    if not F_BLOCK_LREAL_PROMPT_ENABLED:
        return
    try:
        if not sys.stdin.isatty():
            return
    except Exception:
        return
    if not _F_BLOCK_LREAL_ASKED:
        shown = cur_val if cur_val not in (None, "") else "未设置"
        prompt = (f"[?] 检测到 f 区元素：{', '.join(f_els)}\n"
                  f"    当前 LREAL = {shown}；建议设为 .FALSE.（PREC 不能设为 .FALSE.）\n"
                  f"    是否将 LREAL 设为 .FALSE.？[Y/n]: ")
        try:
            ans = input(prompt).strip().lower()
        except (EOFError, KeyboardInterrupt, OSError):
            return
        _F_BLOCK_LREAL_ASKED = True
        _F_BLOCK_LREAL_ANSWER = ans not in ("n", "no")
        print("      [√] 已设置 LREAL = .FALSE." if _F_BLOCK_LREAL_ANSWER
              else "      [i] 保持原 LREAL 设置")
    if _F_BLOCK_LREAL_ANSWER:
        local_overrides["LREAL"] = ".FALSE."


def smart_modify_incar(filepath, overrides, to_disable=None):
    """
    智能重构与覆写 INCAR 参数：
    修复点：
    1. 深度复制 overrides 字典副本，禁止原地 pop 破坏调用方字典；
    2. 当 algo_override 为 None 时，严格保留并继承原 INCAR 中已有的 ALGO 参数，绝不强制抹杀改写为 Fast；
    3. 修复 ALGO 占位行逻辑，只在原文件确实缺少 ALGO 时才补充默认值。
    """
    # 键统一转大写：INCAR 标签与 API 调用方的大小写写法不应导致重复标签
    local_overrides = {str(k).strip().upper(): v for k, v in dict(overrides or {}).items()}
    to_disable = [str(k).strip().upper() for k in (to_disable or [])]
    has_algo_override = ('ALGO' in local_overrides)
    algo_override_val = local_overrides.get('ALGO', None)
    
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f: 
        raw_lines = f.readlines()
    lines = [l.replace('\xa0', ' ') for l in raw_lines]

    # 含 f 区元素时自动把 LMAXMIX 提到 6（调用方未显式覆盖/禁用时）：
    # 所有走 smart_modify_incar 的模块因此统一获得 f 轨道补齐，不必各自记得调用。
    _sib_elements = _elements_beside_incar(filepath)
    if has_f_block(_sib_elements):
        # 不经过 setup_magmom_and_u 的模块（如 geo/adsorb/esc 后处理）也给出 U 建议；
        # 同一进程、同一 f 元素集合只提示一次（setup_magmom_and_u 已提示则跳过）。
        print_f_block_u_advice(_sib_elements)
        # 检测到 f 元素时询问是否设 LREAL=.FALSE.（CLI 交互、同进程只问一次）
        _maybe_prompt_f_block_lreal(
            [str(e).strip().capitalize() for e in _sib_elements],
            lines, local_overrides,
            {str(k).upper() for k in to_disable})
    _keys_upper = {str(k).upper() for k in local_overrides}
    if 'LMAXMIX' not in _keys_upper and 'LMAXMIX' not in {str(k).upper() for k in to_disable}:
        if has_f_block(_sib_elements):
            _cur_lmax = None
            for _line in lines:
                _clean = _line.split('#')[0].split('!')[0]
                if '=' in _clean:
                    _k, _v = _clean.split('=', 1)
                    if _k.strip().upper() == 'LMAXMIX':
                        _cur_lmax = _v.split('(')[0].strip()
            try:
                _cur_val = int(float(_cur_lmax)) if _cur_lmax else 0
            except (TypeError, ValueError):
                _cur_val = 0
            if _cur_val < 6:
                local_overrides['LMAXMIX'] = 6

    key_pattern = re.compile(r"^\s*#?\s*([A-Za-z0-9_]+)\s*=\s*([^#\n(]+)?(.*)?")
    
    best_occ = {}
    
    for idx, line in enumerate(lines):
        match = key_pattern.match(line)
        if match:
            key = match.group(1).upper()
            is_active = not line.strip().startswith('#')
            description = match.group(3) if match.group(3) else ""
            if key not in best_occ or is_active or not best_occ[key]['is_active']:
                best_occ[key] = {'idx': idx, 'is_active': is_active, 'desc': description.strip()}

    valid_indices = {v['idx'] for v in best_occ.values()}
    intermediate_lines = []
    
    for idx, line in enumerate(lines):
        match = key_pattern.match(line)
        if match:
            if idx in valid_indices:
                key = match.group(1).upper()
                # 剔除本工具自己留下的标记：否则被"重新启用"的标签会继续带着
                # "# Disabled by VASPFLOW" 出现在新生成的 INCAR 里
                desc = best_occ[key]['desc'].replace('# Disabled by VASPFLOW', '').strip()
                if key in to_disable:
                    val_str = match.group(2).strip() if match.group(2) else ""
                    intermediate_lines.append(f"#{key:10} = {val_str:<15} {desc} # Disabled by VASPFLOW\n")
                elif key in local_overrides:
                    new_val = local_overrides.pop(key)
                    if key == 'MAGMOM':
                        new_val = magmom_for_incar(new_val, _nions_beside(filepath))
                    if key in LIST_KEYS:
                        # 列表型标签（MAGMOM/LDAU*）行尾**不能带描述** ——
                        # VASP 会把描述里的单词也当成数值，个数就对不上了
                        intermediate_lines.append(f"{key:10} = {new_val}\n")
                    else:
                        intermediate_lines.append(f"{key:10} = {str(new_val):<15} {desc}\n")
                else:
                    intermediate_lines.append(line)
            else:
                # 同一键的"非最佳出现"。
                # 关键修复：如果是**生效的重复行**，而该键本次被改写或被禁用，
                # 就必须把它注释掉 —— 否则 INCAR 里会同时出现两个取值的同一标签。
                # 实测后果：模板头部 `ISPIN = 2` 与 VASPFLOW 写入的 `ISPIN = 1`
                # 并存，用户看到"关了自旋却没生效"；VASP 对重复标签的取舍依赖
                # 实现细节，不能指望它一定取后者。
                key_dup = match.group(1).upper()
                is_dup_active = not line.strip().startswith('#')
                if (is_dup_active and key_dup in best_occ
                        and (key_dup in to_disable or key_dup in local_overrides)):
                    val_str = match.group(2).strip() if match.group(2) else ""
                    desc_dup = (match.group(3) or "").strip()
                    intermediate_lines.append(
                        f"#{key_dup:10} = {val_str:<15} {desc_dup} # Duplicate disabled by VASPFLOW\n")
                else:
                    intermediate_lines.append(line)
        else:
            intermediate_lines.append(line)
            
    # 追加原 INCAR 中不存在的新增键
    for key, val in local_overrides.items():
        if key == 'ALGO':
            continue
        if key == 'MAGMOM':
            val = magmom_for_incar(val, _nions_beside(filepath))
        # 列表型标签不写行尾描述（原因同上）
        intermediate_lines.append(f"{key:10} = {val}\n")
        
    # 处理 ALGO 参数继承与覆盖逻辑
    lines_with_algo = []
    if has_algo_override:
        # 显式覆盖 ALGO
        algo_line = f"{'ALGO':10} = {str(algo_override_val):<15} # Set by VASPFLOW\n"
        intermediate_lines = [l for l in intermediate_lines if not re.match(r"^\s*#?\s*ALGO\s*=", l.strip(), re.IGNORECASE)]
        algo_inserted = False
        for line in intermediate_lines:
            lines_with_algo.append(line)
            if re.search(r"^\s*#?\s*NGZF\s*=", line, re.IGNORECASE) and not algo_inserted:
                lines_with_algo.append(algo_line)
                algo_inserted = True
        if not algo_inserted:
            lines_with_algo.append(algo_line)
    else:
        # 未传 ALGO 覆盖：检查中间行中是否已有原版 ALGO
        has_algo_in_file = any(re.match(r"^\s*ALGO\s*=", l.strip(), re.IGNORECASE) for l in intermediate_lines)
        if has_algo_in_file:
            # 完整保留母版原装 ALGO 设置
            lines_with_algo = intermediate_lines
        else:
            # 原版没有 ALGO，且没有传入覆盖，补充安全默认值
            algo_line = f"{'ALGO':10} = Fast            # (Normal | Fast | VeryFast)\n"
            algo_inserted = False
            for line in intermediate_lines:
                lines_with_algo.append(line)
                if re.search(r"^\s*#?\s*NGZF\s*=", line, re.IGNORECASE) and not algo_inserted:
                    lines_with_algo.append(algo_line)
                    algo_inserted = True
            if not algo_inserted:
                lines_with_algo.append(algo_line)

    final_lines = []
    headers = ["Calculation", "Parameters", "Relaxation", "Settings"] 
    i = 0
    while i < len(lines_with_algo):
        line = lines_with_algo[i]
        if "=" not in line and any(h in line for h in headers):
            has_active = False
            j = i + 1
            while j < len(lines_with_algo):
                nl = lines_with_algo[j]
                if "=" not in nl and any(h in nl for h in headers): break
                if "=" in nl and not nl.strip().startswith('#'): 
                    has_active = True
                    break
                j += 1
            if has_active: final_lines.append(line)
        else: final_lines.append(line)
        i += 1
        
    with open(filepath, 'w', encoding='utf-8') as f: 
        f.writelines(final_lines)


def read_poscar_geometry(poscar_path="POSCAR"):
    """读 POSCAR/CONTCAR 的晶格与笛卡尔坐标。

    返回 (lattice, elements, counts, cart_coords)；解析失败返回 (None, None, None, None)。
    原子顺序与 POSCAR 中元素块顺序一致（全局序号 1..N 对应 cart_coords[0..N-1]）。
    解析细节统一在 _read_poscar_components 中实现。
    """
    try:
        return _read_poscar_components(poscar_path)
    except (ValueError, OSError):
        return None, None, None, None


def detect_vacuum_axis(cell, coords_cart):
    """自动扫描 x, y, z 轴，识别最大连续无原子空隙所在的真空层指向轴"""
    axis_names = ['x', 'y', 'z']
    max_gaps = []

    for axis_idx in range(3):
        vals = np.sort(coords_cart[:, axis_idx])
        cell_len = np.linalg.norm(cell[axis_idx])

        # 内部相邻原子最大间距
        diffs = np.diff(vals)
        max_internal_gap = np.max(diffs) if len(diffs) > 0 else 0.0

        # 跨周期边界间隙
        periodic_gap = (vals[0] + cell_len) - vals[-1]
        actual_max_gap = max(max_internal_gap, periodic_gap)
        max_gaps.append(actual_max_gap)

    vac_axis_idx = int(np.argmax(max_gaps))
    vac_axis_name = axis_names[vac_axis_idx]
    return vac_axis_idx, vac_axis_name, max_gaps[vac_axis_idx]


def unique_labels(root: Path, dirs, max_parts=3):
    """给每个目录取"最短唯一前缀"作为标签。

    例如同时存在 TiO2/001/H2O 与 TiO2/001_v2/H2O 时：
        Al/001/H2O      -> Al
        TiO2/001/H2O    -> TiO2/001
        TiO2/001_v2/H2O -> TiO2/001_v2
    这样 001 与 001_v2 不会被合并成同一个 TiO2。
    """
    rels = [d.relative_to(root).parts for d in dirs]
    labels = []
    for i, r in enumerate(rels):
        label = None
        for k in range(1, min(len(r), max_parts) + 1):
            cand = "/".join(r[:k])
            if all(j == i or "/".join(rr[:k]) != cand for j, rr in enumerate(rels)):
                label = cand
                break
        labels.append(label if label else "/".join(r))
    return labels


CONVERGED_RE = re.compile(r"reached required accuracy", re.IGNORECASE)
FINISHED_OUTCAR_RE = re.compile(r"General timing and accounting", re.IGNORECASE)
JOB_STARTED_RE = re.compile(r"Job started at", re.IGNORECASE)
JOB_FINISHED_RE = re.compile(r"Job finished at", re.IGNORECASE)
ENERGY_RE = re.compile(r"^\s*\d+\s+F=\s*(-?[\d\.]+E[+-]\d+)", re.MULTILINE)
ERROR_RE = re.compile(r"\bERROR\b|I REFUSE TO CONTINUE|fatal error", re.IGNORECASE)

STATE_OK = "OK"
STATE_UNCONV = "UNCONVERGED"
STATE_RUNNING = "RUNNING"
STATE_SUSPECT = "INTERRUPTED"
STATE_EMPTY = "NOT_STARTED"


def _read(path, limit=2_000_000):
    """读文件的前若干字节 —— OUTCAR 可能几百 MB，只关心尾部标志。"""
    try:
        p = Path(path)
        size = p.stat().st_size
        with open(p, "r", encoding="utf-8", errors="ignore") as f:
            if size > limit:
                # 结束标志在文件末尾，直接跳到尾部
                f.seek(max(0, size - limit))
            return f.read()
    except OSError:
        return ""


def inspect_dir(d: Path, stale_minutes=30):
    """检查单个计算目录，返回状态字典。"""
    outcar = d / "OUTCAR"
    vlog = d / "vasp.log"
    res = {
        "dir": d,
        "state": STATE_EMPTY,
        "energy": None,
        "ionic_steps": 0,
        "mtime": None,
        "note": "",
    }
    if not outcar.exists() and not vlog.exists():
        return res

    # 最近改动时间（取目录及其主要输出里最新的）
    stamps = []
    for name in ("OUTCAR", "OSZICAR", "vasp.log", "CONTCAR", "vasprun.xml"):
        p = d / name
        if p.exists():
            try:
                stamps.append(p.stat().st_mtime)
            except OSError:
                pass
    if stamps:
        res["mtime"] = max(stamps)

    tail = _read(outcar) if outcar.exists() else ""
    log_txt = _read(vlog) if vlog.exists() else ""

    # 能量和离子步要从 OSZICAR 取 —— F= 在 OSZICAR 里，OUTCAR 用的是
    # "free  energy   TOTEN  =" 的写法。OUTCAR 作为兜底。
    osz = _read(d / "OSZICAR") if (d / "OSZICAR").exists() else ""
    energies = ENERGY_RE.findall(osz)
    if energies:
        res["energy"] = float(energies[-1])
        res["ionic_steps"] = len(energies)
    elif tail:
        m2 = re.findall(r"free\s+energy\s+TOTEN\s*=\s*(-?[\d\.]+)\s*eV", tail)
        if m2:
            res["energy"] = float(m2[-1])
        res["ionic_steps"] = len(re.findall(r"free\s+energy\s+TOTEN", tail))

    converged = bool(CONVERGED_RE.search(tail))
    finished = bool(FINISHED_OUTCAR_RE.search(tail)) or bool(JOB_FINISHED_RE.search(log_txt))
    has_error = bool(ERROR_RE.search(tail)) or bool(ERROR_RE.search(log_txt))

    if converged:
        res["state"] = STATE_OK
        res["note"] = f"{res['ionic_steps']} 个离子步"
        return res

    if finished:
        res["state"] = STATE_UNCONV
        res["note"] = "结束但未达收敛判据（NSW 用完 / 单点 / EDIFFG 过严）"
        if has_error:
            res["note"] += "，且日志里有 ERROR"
        return res

    # 没有结束标志
    if res["mtime"] is not None:
        age_min = (time.time() - res["mtime"]) / 60.0
        if age_min <= stale_minutes:
            res["state"] = STATE_RUNNING
            res["note"] = f"{age_min:.0f} 分钟内有更新"
        else:
            res["state"] = STATE_SUSPECT
            res["note"] = f"{age_min:.0f} 分钟无更新（可能被杀/崩溃）"
    else:
        res["state"] = STATE_SUSPECT
        res["note"] = "有输入但没有任何输出时间戳"
    return res


@contextmanager
def push_dir(path):
    """临时切换工作目录并在退出（含异常）时恢复的上下文管理器。"""
    import os
    old = os.getcwd()
    os.chdir(str(path))
    try:
        yield Path(path)
    finally:
        os.chdir(old)


def read_poscar_full(poscar_path="POSCAR"):
    """一次性读出 POSCAR 的全部结构信息 —— **全仓唯一的 POSCAR 读取实现**。

    返回 dict；解析失败返回 None。字段：
      lattice / elements / counts / cart_coords
      atom_map        : {元素: [{'global_idx','local_idx','tag','elem','cart_coord'}, ...]}
      tag_to_global   : 'El<局部序号>' / 'El<全局序号>' / '<全局序号>' -> 全局序号
      coord_lookup    : 'El<局部>' / 'El<全局>' / 'El_<全局>' / 'El_<局部>' -> 笛卡尔坐标
      global_to_local : 'El<全局>' / 'El_<全局>' -> 'El<局部>'

    原先 pbc / bca / dbc / rsh / cfs 各写一份读取器，返回的字段组合互不相同
    （有的给原子表、有的给标签映射、有的只给坐标查找表），同一处修正要改五遍。
    这里统一成一份超集，各模块按需取用。
    """
    lattice, elements, counts, cart = read_poscar_geometry(poscar_path)
    if lattice is None or not elements or not counts or cart is None:
        return None

    atom_map = {el: [] for el in elements}
    tag_to_global, coord_lookup, global_to_local = {}, {}, {}
    idx = 1
    for el, count in zip(elements, counts):
        for local_i in range(1, count + 1):
            tag_local, tag_global = f"{el}{local_i}", f"{el}{idx}"
            coord = cart[idx - 1]
            atom_map[el].append({
                'global_idx': idx,
                'local_idx': local_i,
                'tag': tag_local,
                'elem': el,
                'cart_coord': coord,
            })
            tag_to_global[tag_local] = idx
            tag_to_global[tag_global] = idx
            tag_to_global[str(idx)] = idx
            for alias in (tag_local, tag_global, f"{el}_{idx}", f"{el}_{local_i}"):
                coord_lookup[alias] = coord
            global_to_local[tag_global] = tag_local
            global_to_local[f"{el}_{idx}"] = tag_local
            idx += 1

    return {
        'lattice': lattice,
        'elements': elements,
        'counts': counts,
        'cart_coords': cart,
        'atom_map': atom_map,
        'tag_to_global': tag_to_global,
        'coord_lookup': coord_lookup,
        'global_to_local': global_to_local,
    }


def get_inherited_algo(work_dir="."):
    """继承指定目录下 INCAR 中的 ALGO 设置（默认 Normal）；读不到时返回 Normal。"""
    algo_val = "Normal"
    incar_path = Path(work_dir) / "INCAR"
    if incar_path.exists():
        try:
            with open(incar_path, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ALGO':
                            algo_val = v
                            break
        except Exception:
            pass
    return algo_val


def read_incar_value(incar_path, key, default=None):
    """读取 INCAR 中某标签最后一个生效值（去注释/行尾括号说明），读不到返回 default。"""
    p = Path(incar_path)
    if not p.is_file():
        return default
    found = None
    key_u = str(key).upper()
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            for raw in f:
                line = raw.split('#')[0].split('!')[0]
                if '=' not in line:
                    continue
                k, v = line.split('=', 1)
                if k.strip().upper() == key_u:
                    found = v.split('(')[0].strip()
    except OSError:
        return default
    return found if found not in (None, '') else default
