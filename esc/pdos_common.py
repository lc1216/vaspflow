# -*- coding: utf-8 -*-
"""pbc / dbc / bca 共用的态密度分析内核

【为什么要合并】
原先 pbc / dbc / bca 各自复制了一份 PDOS 解析、零态密度平谷探测、子带切窗、
一阶矩积分、OUTCAR 磁矩解析与 INCAR Hubbard 解析；同一处修正要改三遍
（例如 parse_pdos_file 的存在性/异常加固就重复了三次）。这里收敛为唯一实现，
三个分析模块只保留各自"取哪些轨道、怎么分组、报告长什么样"。

【本内核刻意不做的事】
  1. 不再用硬编码化学窗口 (−3.8, −1.5) eV 去切"前线 / 深层"子带。那种切分点是
     为某一类体系手调的，不是普适量：换一种化学环境窗口会整体落空，而代码只是
     静默地少输出几行，报告看上去仍然完整。现在只保留两个有依据的窗口：
        * Full : [val_bottom, 0.00]              —— 完整已占据带的一阶矩（标准 band center）
        * Cond : [0.00, 第一导带零区中点]         —— 可选，未占据受体带
     内部平谷仍然照常探测并如实打印，但**只作诊断量**，不再派生子带窗口。
  2. 不再在窗口内无态时返回 0.0 充数：返回 NaN，避免"0.0 被下游当成真实能带中心"。
"""
import re
from pathlib import Path

import numpy as np


def has_content(p) -> bool:
    """文件存在且非空"""
    p = Path(p)
    return p.exists() and p.stat().st_size > 0


def integrate_curve(y, x):
    """梯形积分，兼容 numpy 1.x (trapz) 与 2.x (trapezoid)"""
    if hasattr(np, 'trapezoid'):
        return np.trapezoid(y, x)
    return np.trapz(y, x)


def read_poscar_elements(poscar_path="POSCAR"):
    """只读元素与计数（不碰坐标与晶格），返回 (elements, counts)"""
    p = Path(poscar_path)
    if not has_content(p):
        return None, None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [line.strip() for line in f if line.strip()]
        if len(lines) < 7:
            return None, None
        parts = lines[5].split()
        if parts and parts[0].isalpha() and not parts[0].isdigit():
            elements = parts
            counts = [int(x) for x in lines[6].split()]
        else:
            counts = [int(x) for x in parts]
            elements = [f"X{i+1}" for i in range(len(counts))]
        return elements, counts
    except Exception:
        return None, None


def parse_outcar_last_magnetic_moments(outcar_path="OUTCAR"):
    """取最后一个 magnetization (x) 块的分原子磁矩（tot 列）"""
    outcar_p = Path(outcar_path)
    if not outcar_p.exists():
        return {}
    mag_dict = {}
    with open(outcar_p, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()
    block_indices = [i for i, line in enumerate(lines) if "magnetization (x)" in line]
    if not block_indices:
        return {}
    last_idx = block_indices[-1]
    # 从表头往下找第一条数据行（以原子序号开头），不假定固定偏移 4 行：
    # 若 OUTCAR 表头没有空行，固定偏移会正好落在 "-----" 规则行上并立即 break，
    # 使所有磁矩静默变成 0.0。
    start_row = last_idx + 1
    while start_row < len(lines):
        _s = lines[start_row].strip()
        if _s and not _s.startswith("---") and _s.split()[0].isdigit():
            break
        start_row += 1
    for line in lines[start_row:]:
        line_str = line.strip()
        if not line_str or line_str.startswith("---") or line_str.startswith("tot") or "total charge" in line_str:
            break
        parts = line_str.split()
        if len(parts) >= 5:
            try:
                mag_dict[int(parts[0])] = float(parts[-1])
            except ValueError:
                continue
    return mag_dict


def parse_incar_hubbard(incar_path="INCAR", poscar_path="POSCAR"):
    """解析 DFT+U 参数，返回 {元素: {LDAUL, LDAUU, LDAUJ, U_eff}}。

    U_eff = max(0, LDAUU − LDAUJ)（LDAUL ≤ 0 的元素为 0）。
    要求 LDAUL / LDAUU 的长度都等于元素种类数，否则视为未启用。
    """
    incar_p, poscar_p = Path(incar_path), Path(poscar_path)
    hubbard_map = {}
    if not incar_p.exists() or not poscar_p.exists():
        return hubbard_map

    elements, _ = read_poscar_elements(poscar_p)
    if not elements:
        return hubbard_map

    ldau_active = False
    lda_l_list, lda_u_list, lda_j_list = [], [], []

    with open(incar_p, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            clean = line.split('#')[0].split('!')[0].split(';')[0].strip()
            if not clean or '=' not in clean:
                continue
            tag_part, val_part = clean.split('=', 1)
            tag_part = tag_part.strip().upper()

            if tag_part == 'LDAU':
                val = val_part.strip().upper()
                if any(v in val for v in ['.TRUE.', 'TRUE', '.T.', 'T', '1']):
                    ldau_active = True
            elif tag_part == 'LDAUL':
                lda_l_list = [int(x) for x in re.findall(r'[-+]?\b\d+\b', val_part)]
            elif tag_part == 'LDAUU':
                lda_u_list = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)]
            elif tag_part == 'LDAUJ':
                lda_j_list = [float(x) for x in re.findall(r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val_part)]

    if ldau_active and len(lda_l_list) == len(elements) and len(lda_u_list) == len(elements):
        if len(lda_j_list) != len(elements):
            lda_j_list = [0.0] * len(elements)
        for el, l_val, u_val, j_val in zip(elements, lda_l_list, lda_u_list, lda_j_list):
            hubbard_map[el] = {
                'LDAUL': l_val,
                'LDAUU': u_val,
                'LDAUJ': j_val,
                'U_eff': max(0.0, u_val - j_val) if l_val > 0 else 0.0,
            }
    return hubbard_map


def parse_pdos_file(dat_path):
    """解析 vaspkit 导出的 PDOS 文件，返回 (能量列, 列名, 全数据)。

    先做存在性/有效性检查：否则调用方在文件缺失时会直接抛 FileNotFoundError
    打断整个流程，而不是被 "energy is None" 优雅跳过。
    """
    dat_path = Path(dat_path)
    if not dat_path.exists() or dat_path.stat().st_size == 0:
        return None, None, None
    try:
        with open(dat_path, 'r', encoding='utf-8', errors='ignore') as f:
            header = None
            for line in f:
                if line.strip().startswith("#Energy") or line.strip().startswith("# Energy"):
                    header = line.strip()
                    break
        if not header:
            return None, None, None
        col_names = re.split(r'\s+', header.lstrip('#').strip())
        raw_data = np.loadtxt(dat_path, comments='#', ndmin=2)
    except Exception:
        return None, None, None
    if raw_data.size == 0 or raw_data.shape[0] == 0:
        return None, None, None
    return raw_data[:, 0], col_names, raw_data


_ORB_KEYWORD_MAP = {
    'dz2': ['dz2', 'z2'],
    'dx2-y2': ['dx2-y', 'dx2-y2', 'x2-y'],
    'dxy': ['dxy'],
    'dxz': ['dxz'],
    'dyz': ['dyz'],
    'px': ['px'],
    'py': ['py'],
    'pz': ['pz'],
    'tot': ['tot'],
}


def find_orbital_cols(col_names, g_idx, orb_name):
    """按列名定位某原子某轨道的 up / dw 列号（找不到返回 (None, None)）。

    支持三类真实存在的表头命名：
      1. 带原子序号 + 自旋前缀：  `up(Na_1_px)` / `dw(Na_1_px)`
      2. 带原子序号 + 自旋后缀：  `Na_1_px_up` / `Na_1_px_dw`（本仓库 pbc 合并文件用的就是这种）
      3. **无原子序号、纯轨道名**：`px` / `dxy` / `dz2`
         —— 这是 vaspkit 115 导出的 PDOS_USER.dat 的真实表头形态：
             `#Energy  s  py  pz  px  dxy  dyz  dz2  dxz  dx2-y2  tot`

    第 3 类只在表头里**完全找不到** `_<序号>_` 时才启用：那说明这个文件本身就是
    为当前请求原子单独导出的（vaspkit 每次覆盖同名 PDOS_USER.dat，而调用方是
    "调用一次就按原子拷走一次"），因此直接按轨道名取列即可，并把唯一通道当作 up。
    若表头里出现了 `_<序号>_`，则**必须**序号匹配，避免在多原子文件里取错原子的列。
    """
    cols = list(col_names[1:])
    tag = f"_{g_idx}_"
    use_index = any(tag in str(c).lower() for c in cols)

    keywords = _ORB_KEYWORD_MAP.get(orb_name, [orb_name])
    up_idx = dw_idx = None
    plain_idx = None

    for idx, col in enumerate(cols, 1):
        low = str(col).lower()
        if use_index and tag not in low:
            continue
        if not any(kw in low for kw in keywords):
            continue
        if low.startswith("up") or low.endswith("_up") or low.endswith("-up"):
            up_idx = idx
        elif low.startswith("dw") or low.endswith("_dw") or low.endswith("-dw"):
            dw_idx = idx
        elif plain_idx is None:
            plain_idx = idx

    if up_idx is None and dw_idx is None:
        up_idx = plain_idx          # 单通道文件（ISPIN=1 或按原子单导出）：唯一一列即 up 通道
    return up_idx, dw_idx


def find_orbital_cols_mode(col_names, g_idx):
    """返回列名匹配模式，便于把"用了哪一套命名"如实告诉用户"""
    tag = f"_{g_idx}_"
    if any(tag in str(c).lower() for c in col_names[1:]):
        return "indexed"
    return "name-only"


def read_poscar_geometry(poscar_path="POSCAR"):
    """读 POSCAR/CONTCAR 的晶格与笛卡尔坐标。

    返回 (lattice, elements, counts, cart_coords)；解析失败返回 (None, None, None, None)。
    原子顺序与 POSCAR 中元素块顺序一致（全局序号 1..N 对应 cart_coords[0..N-1]）。
    """
    p = Path(poscar_path)
    if not has_content(p):
        return None, None, None, None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [line.strip() for line in f if line.strip()]
        if len(lines) < 8:
            return None, None, None, None
        scale = float(lines[1].split()[0])
        lattice = np.array([[float(x) for x in lines[i].split()[:3]] for i in range(2, 5)]) * scale

        parts5 = lines[5].split()
        if parts5 and parts5[0].isalpha() and not parts5[0].isdigit():
            elements = parts5
            counts = [int(x) for x in lines[6].split()]
            check_start = 7
        else:
            counts = [int(x) for x in parts5]
            elements = [f"X{i+1}" for i in range(len(counts))]
            check_start = 6

        coord_start, is_direct = None, True
        for i in range(check_start, len(lines)):
            head = lines[i].split()[0].lower()
            if head.startswith('s'):
                continue
            if head.startswith('d'):
                coord_start, is_direct = i + 1, True
                break
            if head.startswith('c') or head.startswith('k'):
                coord_start, is_direct = i + 1, False
                break
        if coord_start is None:
            return None, None, None, None

        coords = []
        for i in range(coord_start, coord_start + sum(counts)):
            coords.append([float(x) for x in lines[i].split()[:3]])
        coords = np.array(coords)
        cart = np.dot(coords, lattice) if is_direct else coords * scale
        return lattice, elements, counts, cart
    except Exception:
        return None, None, None, None


def mic_distance(cart1, cart2, lattice):
    """最小镜像（MIC）距离，单位与晶格一致"""
    diff = np.asarray(cart1, dtype=float) - np.asarray(cart2, dtype=float)
    inv_lat = np.linalg.inv(np.asarray(lattice, dtype=float))
    frac = np.dot(diff, inv_lat)
    frac -= np.round(frac)
    return float(np.linalg.norm(np.dot(frac, lattice)))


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


def detect_zero_dos_midpoints(energy, total_dos, tol=0.05, min_gap_width=0.15):
    """探测零态密度平谷，返回 [(起点, 终点, 中点, 区内最小 DOS), ...]"""
    is_zero = (total_dos <= tol)
    zero_regions = []
    in_gap = False
    start_idx = 0

    for i, z in enumerate(is_zero):
        if z and not in_gap:
            in_gap = True
            start_idx = i
        elif not z and in_gap:
            in_gap = False
            e_start = energy[start_idx]
            e_end = energy[i - 1]
            if (e_end - e_start) >= min_gap_width:
                zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0,
                                     float(np.min(total_dos[start_idx:i]))))

    if in_gap:
        e_start = energy[start_idx]
        e_end = energy[-1]
        if (e_end - e_start) >= min_gap_width:
            zero_regions.append((e_start, e_end, (e_start + e_end) / 2.0,
                                 float(np.min(total_dos[start_idx:]))))

    return zero_regions


# -------------------------------------------------------------------------
# 窗口参数：以前这些数字是散在代码里的魔数（−5.0 / −10.0 / 0.5），读者无法判断
# 结论的适用边界。现在集中成一份可覆盖的参数字典，并会被原样打印进报告。
# -------------------------------------------------------------------------
DEFAULT_WINDOW_PARAMS = {
    'deep_zero_top': -5.0,      # 零区终点低于此值才算"深零区"（用于定价带底）
    'val_bottom_floor': -10.0,  # 一个深零区都没有时，价带底的回退下限
    # 导带零区**终点**必须不低于此值（默认 0 eV = 占据窗上界）。用终点而不是起点，
    # 才是与能量轴参考系无关的判据：半导体扣掉费米能后带隙跨在 0 两侧，起点在
    # -0.5 ~ -1.5 eV（价带顶通常比 E_F 低半到一电子伏），但终点必然够到 0 以上。
    # 旧规则看起点(> +0.5 eV)，在真实半导体上会把整条导带行静默丢掉。
    'conduction_start': 0.0,
    'edge_tol_ratio': 0.005,    # "有态"判定阈值 = 该谱峰高 × 此比例
}

PARAM_DOC = {
    'deep_zero_top': '深零区终点上界 (eV)',
    'val_bottom_floor': '价带底回退下限 (eV)',
    'conduction_start': '导带零区终点下界 (eV)',
    'edge_tol_ratio': '"有态"阈值占峰高比例',
}


def active_window_params(overrides=None):
    """返回生效的窗口参数字典（用户覆盖值只接受已知键）"""
    p = dict(DEFAULT_WINDOW_PARAMS)
    if overrides:
        for k, v in overrides.items():
            if k in p:
                try:
                    p[k] = float(v)
                except (TypeError, ValueError):
                    pass
    return p


def parse_param_overrides(text):
    """把 `k=v,k=v` 解析成覆盖字典（未知键忽略）"""
    out = {}
    for piece in re.split(r'[,;\s]+', text or ''):
        if '=' not in piece:
            continue
        k, v = piece.split('=', 1)
        k = k.strip()
        if k in DEFAULT_WINDOW_PARAMS:
            try:
                out[k] = float(v)
            except ValueError:
                pass
    return out


def format_window_params(params, indent="    "):
    """把生效参数整理成可打印 / 可写入报告的文本"""
    lines = [f"{indent}• 窗口参数（生效值；判断结论适用边界时请一并参考）:"]
    for k in DEFAULT_WINDOW_PARAMS:
        v = params.get(k, DEFAULT_WINDOW_PARAMS[k])
        lines.append(f"{indent}    - {k:<18s} = {v:<10.4g}  # {PARAM_DOC.get(k, '')}")
    return "\n".join(lines)


def construct_band_windows(energy, total_dos, tol=0.05, min_gap_width=0.15,
                           full_label="Full Occupied Band", full_type="Full",
                           cond_label=None, cond_type=None, params=None):
    """构建能带积分窗口，返回 (windows, zero_regions)。

    只生成两个有依据的窗口：
      * <full_type> : [val_bottom, 0.00]  —— 完整已占据带（一阶矩即标准 band center）
      * <cond_type> : [0.00, 第一导带零区中点]（仅当给了 cond_label）

    **不再**生成"前线 / 深层"子带窗：那需要硬编码化学窗口 (−3.8, −1.5) eV，
    没有普适性，且窗口落空时是静默少输出。探测到的平谷请用
    valley_diagnostics() 作为诊断量打印。

    其余边界规则由 params 给出（见 DEFAULT_WINDOW_PARAMS），默认值等价于此前的
    硬编码行为，但已可覆盖、且会被打印进报告。
    """
    p = active_window_params(params)
    zero_regions = detect_zero_dos_midpoints(energy, total_dos,
                                             tol=tol, min_gap_width=min_gap_width)
    e_min_total = float(np.min(energy))

    deep_zeros = [r for r in zero_regions if r[1] < p['deep_zero_top']]
    val_bottom = (deep_zeros[-1][2] if deep_zeros
                  else max(p['val_bottom_floor'], e_min_total))

    windows = [{
        'label': full_label,
        'type': full_type,
        'e_min': val_bottom,
        'e_max': 0.00,
    }]

    if cond_label:
        # 导带窗 = **第一个导带本身**：从第一个"终点不低于 conduction_start"的零区的
        # **终点**（= 导带底）算起，到下一个零区的起点（= 导带顶）为止；没有下一个
        # 零区就取网格上界。
        # 旧实现取 [0.00, 零区中点]：那个窗口横跨带隙与价带尾巴、几乎不含导带态，
        # 算出来的"前线导带中心"没有物理意义（多数体系会直接是 NaN）。
        # 判据用零区的**终点**（与能量轴参考系无关）：带隙够到 0 eV 以上，才说明
        # 其后那条带是真正的导带。
        idx = next((k for k, r in enumerate(zero_regions)
                    if r[1] >= p['conduction_start']), None)
        if idx is not None:
            e_lo = float(zero_regions[idx][1])
            e_hi = (float(zero_regions[idx + 1][0]) if idx + 1 < len(zero_regions)
                    else float(np.max(energy)))
            if e_hi > e_lo:
                windows.append({
                    'label': cond_label,
                    'type': cond_type or "Conduction",
                    'e_min': e_lo,
                    'e_max': e_hi,
                })

    return windows, zero_regions


def valley_diagnostics(zero_regions):
    """把探测到的平谷整理成诊断文本（不作任何切窗依据）"""
    if not zero_regions:
        return "    未探测到任何满足宽度要求的零态密度平谷。"
    return "\n".join(
        f"    [{i}] [{a:.3f}, {b:.3f}] eV (跨度 {b - a:.3f} eV, 谷底极小 {mn:.4f})  -->  中点 {mid:.3f} eV"
        for i, (a, b, mid, mn) in enumerate(zero_regions, 1)
    )


def calc_band_moments(energy, dos, e_min, e_max):
    """窗口内一阶矩（能带中心）。

    窗口内没有态时返回 NaN 而不是 0.0：0.0 会被下游当成"真实能带中心"，
    进而算出貌似合理却毫无意义的数值。
    """
    mask = (energy >= e_min) & (energy <= e_max)
    sub_e = energy[mask]
    sub_dos = np.abs(dos[mask])
    int_val = integrate_curve(sub_dos, sub_e)
    center = (integrate_curve(sub_e * sub_dos, sub_e) / int_val) if int_val > 1e-5 else float('nan')
    return center, int_val


# =========================================================================
# 能量轴参考系判定
#
# 本仓库所有窗口的上界都硬编码为 0.00 eV，即隐含"能量轴已减费米能"。但这一步
# 从来没有被验证过：vaspkit 导出的能量列到底是绝对能量还是 E − E_F，取决于版本
# 与调用方式。这里用 OUTCAR 的 E-fermi 与态密度自身的费米边做一次显式判定，
# 并把依据如实打印/写进报告，而不是默默假设。
# =========================================================================

EDGE_AGREE_TOL = 0.3        # 积分得到的费米边与 OUTCAR E-fermi 视为一致的容差 (eV)


def read_efermi(outcar_path="OUTCAR"):
    """从 OUTCAR 读最后一个 E-fermi (eV)；读不到返回 None"""
    p = Path(outcar_path)
    if not p.exists():
        return None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()
    except Exception:
        return None
    for line in reversed(lines):
        if "E-fermi" in line:
            m = re.search(r"E-fermi\s*:\s*([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)", line)
            if m:
                try:
                    return float(m.group(1))
                except ValueError:
                    return None
    return None


def check_hubbard_species_consistency(poscar_path="POSCAR", incar_path="INCAR"):
    """校验 INCAR 里的 DFT+U 数组是否与 POSCAR 的元素（物种）数一致。

    `LDAUL / LDAUU / LDAUJ` 是**按物种顺序逐个对应**的（顺序与 POTCAR 一致）。
    项数多于物种数时，VASP 会在**读输入阶段**报错退出；项数少于物种数时，多出来的
    物种拿不到 U、或 U 被加到错误的元素上。两种情况都会让整个静态作业白跑，而且
    报错信息离根因很远（"LDAUL/LDAUU ... not correct"，甚至运行期的正交化失败），
    所以放在提交前拦掉。

    返回 (errors, warnings)；errors 为空表示一致（或未启用 DFT+U）。
    """
    elements, _ = read_poscar_elements(poscar_path)
    p = Path(incar_path)
    if not elements or not has_content(p):
        return [], []

    arrays = {}
    ldau_active = False
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                clean = line.split('#')[0].split('!')[0].split(';')[0].strip()
                if '=' not in clean:
                    continue
                tag, val = clean.split('=', 1)
                tag = tag.strip().upper()
                if tag == 'LDAU':
                    if any(v in val.strip().upper()
                           for v in ('.TRUE.', 'TRUE', '.T.', 'T', '1')):
                        ldau_active = True
                elif tag == 'LDAUL':
                    arrays['LDAUL'] = re.findall(r'[-+]?\b\d+\b', val)
                elif tag in ('LDAUU', 'LDAUJ'):
                    arrays[tag] = re.findall(
                        r'[-+]?(?:\d*\.\d+|\d+)(?:[eE][-+]?\d+)?', val)
    except Exception:
        return [], []

    if not ldau_active:
        return [], []

    n = len(elements)
    errors, warnings = [], []
    for tag in ('LDAUL', 'LDAUU', 'LDAUJ'):
        vals = arrays.get(tag)
        if vals is None:
            continue
        if len(vals) != n:
            errors.append(f"{tag} 有 {len(vals)} 项，但 POSCAR 只有 {n} 个物种"
                          f"（{' '.join(elements)}）—— LDAUL/LDAUU/LDAUJ 是按物种逐个对应的")

    if not errors:
        uu = [float(x) for x in arrays.get('LDAUU', []) if x]
        if uu and max(uu) <= 0.0:
            warnings.append("LDAU=.TRUE. 但 LDAUU 全为 0 —— 实际等于没加 U（检查模板残留）")
    return errors, warnings


def read_nelect(outcar_path="OUTCAR"):
    """从 OUTCAR 读 NELECT（价电子总数）；读不到返回 None"""
    p = Path(outcar_path)
    if not p.exists():
        return None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "NELECT" in line:
                    m = re.search(r"NELECT\s*=\s*([-+]?\d+\.?\d*(?:[eE][-+]?\d+)?)", line)
                    if m:
                        try:
                            return float(m.group(1))
                        except ValueError:
                            return None
    except Exception:
        return None
    return None


def parse_doscar_total(doscar_path="DOSCAR"):
    """读 DOSCAR 的第一个（总态密度）数据块，返回 (能量数组, 总态密度数组)。

    只取总量块，不碰后面的逐离子分块。表头行以 `EMAX EMIN NEDOS [EFERMI ...]`
    识别（第 3 个字段是整数 NEDOS）。ISPIN=2 时把 up/dn 两列相加。
    """
    p = Path(doscar_path)
    if not has_content(p):
        return None, None
    try:
        with open(p, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.read().splitlines()
    except Exception:
        return None, None

    # 表头行是 `EMAX EMIN NEDOS [EFERMI [weight]]`。只按"前三个字段都是数字"来认会在
    # 真实 DOSCAR 上认错：VASP5 的**原子计数行**（如 "72 18 18 12"）同样满足该条件，
    # 于是 NEDOS 被当成原子数、总量块从错误位置开始读（进而 NELECT 积分全错）。
    # 这里要求 EMAX/EMIN/EFERMI 里至少两个是**带小数点的浮点写法**（VASP 对它们用
    # %f 风格，对原子计数用整数），并用"其后确实跟着一片数值型 DOS 行"再做一次校验。
    nedos, start = None, None
    for i, ln in enumerate(lines[:60]):
        parts = ln.split()
        if len(parts) < 4:
            continue
        try:
            float(parts[0]); float(parts[1]); int(parts[2]); float(parts[3])
        except ValueError:
            continue
        float_like = sum(1 for tok in (parts[0], parts[1], parts[3])
                         if ('.' in tok or 'e' in tok.lower()))
        if float_like < 2:
            continue
        probe = 0
        for ln2 in lines[i + 1: i + 1 + min(int(parts[2]), 50)]:
            p2 = ln2.split()
            if len(p2) < 2:
                break
            try:
                float(p2[0]); float(p2[1])
            except ValueError:
                break
            probe += 1
        if probe < min(int(parts[2]), 10):
            continue
        nedos, start = int(parts[2]), i + 1
        break
    if not nedos or start is None or nedos <= 1:
        return None, None

    block = []
    for ln in lines[start:]:
        parts = ln.split()
        if len(parts) < 2:
            if block:
                break
            continue
        try:
            block.append([float(x) for x in parts[:5]])
        except ValueError:
            if block:
                break
            continue
        if len(block) >= nedos:
            break
    if not block:
        return None, None

    arr = np.array(block)
    energy = arr[:, 0]
    rho = arr[:, 1].copy()
    if arr.shape[1] >= 5:               # ISPIN=2: E up dn int_up int_dn
        rho = rho + arr[:, 2]
    return energy, rho


def fermi_from_integral(energy, rho, nelect):
    """把态密度自低能端积分到 NELECT，返回该能量（这套网格框架下的 E_F）。

    NELECT 落在网格可积范围之外（≤0，或超过整段积分总量）时返回 None：
    那种情况下"返回网格端点"会给出一个看似合理却错误的费米边。
    """
    e = np.asarray(energy, dtype=float)
    r = np.asarray(rho, dtype=float)
    if len(e) < 2 or nelect is None or nelect <= 0:
        return None
    order = np.argsort(e)
    e, r = e[order], r[order]
    seg = (r[1:] + r[:-1]) / 2.0 * np.diff(e)
    cum = np.concatenate([[0.0], np.cumsum(seg)])
    total = float(cum[-1])
    if total <= 0 or nelect > total * (1.0 + 1e-9):
        return None                      # 该网格装不下这么多电子，无法定位
    idx = int(np.searchsorted(cum, nelect))
    if idx <= 0:
        return None
    if idx >= len(e):
        return float(e[-1])
    c0, c1 = float(cum[idx - 1]), float(cum[idx])
    frac = (nelect - c0) / (c1 - c0) if c1 > c0 else 0.0
    return float(e[idx - 1] + frac * (e[idx] - e[idx - 1]))


def _resolve_via_doscar(pdos_energy, outcar_path, doscar_path, agree_tol=0.3):
    """用 DOSCAR 总量块 + NELECT 定位费米边，再比对其与逐原子 PDOS 的能量网格。

    这是给**金属**准备的路线：金属没有内部带隙，态密度形状本身不含费米边信息；
    但 DOSCAR 的总量块配合 NELECT 可以把 E_F 定出来（积分到 NELECT 的那个能量），
    据此判断 DOSCAR 自身处在哪个框架，再用两个网格的端点差把结论搬到 PDOS 上。
    信息不足时返回 None（不猜）。
    """
    e_d, rho_d = parse_doscar_total(doscar_path)
    if e_d is None:
        return None
    efermi = read_efermi(outcar_path)
    nelect = read_nelect(outcar_path)
    ef_dos = fermi_from_integral(e_d, rho_d, nelect)
    if ef_dos is None or efermi is None:
        return None

    if abs(ef_dos - efermi) <= agree_tol:
        doscar_mode = 'absolute'
    elif abs(ef_dos) <= agree_tol:
        doscar_mode = 'e-ef'
    else:
        return None

    pd_min, pd_max = float(np.min(pdos_energy)), float(np.max(pdos_energy))
    dc_min, dc_max = float(np.min(e_d)), float(np.max(e_d))
    implied = pd_min - dc_min

    if abs(implied) <= 0.05 and abs(pd_max - dc_max) <= 0.05:
        mode, basis = doscar_mode, 'doscar-same-grid'
    elif abs(implied + efermi) <= 0.05:
        mode, basis = 'e-ef', 'doscar-pdos-shifted-by-efermi'
    else:
        return None

    return {
        'mode': mode,
        'shift': 0.0 if mode == 'e-ef' else -float(efermi),
        'ef_doscar': ef_dos,
        'doscar_mode': doscar_mode,
        'nelect': nelect,
        'implied_shift': implied,
        'basis': basis,
    }


def _internal_gaps(energy, total_dos, edge_tol, min_gap_width):
    """返回**内部带隙**列表 [(起点, 终点, 中点)]。

    内部带隙 = 零态密度区，且其**两侧都还有态**。
    这一条限定很关键：金属在 E_F 之上就是大片空区，两侧并非都有态，
    不能当成带隙（否则会把"费米边"估到整片空区的中央）。
    """
    zeros = detect_zero_dos_midpoints(energy, total_dos, tol=edge_tol,
                                      min_gap_width=min_gap_width)
    gaps = []
    for a, b, mid, _mn in zeros:
        below = np.where(energy < a)[0]
        above = np.where(energy > b)[0]
        if (len(below) and len(above)
                and bool(np.any(total_dos[below] > edge_tol))
                and bool(np.any(total_dos[above] > edge_tol))):
            gaps.append((float(a), float(b), float(mid)))
    return gaps


def resolve_energy_reference(energy, total_dos, outcar_path="OUTCAR", doscar_path="DOSCAR",
                             tol=None, min_gap_width=0.15, params=None):
    """判定态密度能量轴的参考系，返回 dict。

    两条路线，按顺序尝试：
      A. **内部带隙**（半导体 / 绝缘体）：E_F 必落在某个内部带隙里，于是拿 0 eV 与
         OUTCAR 的 E_fermi 两个候选去比对 —— 谁落在带隙里就是谁。
      B. **DOSCAR 总量块 + NELECT**（金属，或 A 判不出来时）：把 DOSCAR 的总态密度
         积分到 NELECT 得到 DOSCAR 框架下的费米边，据此定出 DOSCAR 的框架；再比较
         两个能量网格的端点，把结论搬到逐原子 PDOS 上。
    两条都判不出来 -> mode='unknown'，**不平移**并告警，绝不猜测。

    返回字段：mode / shift / efermi / route / gaps / gap_at_zero / gap_at_efermi /
              doscar(子字典或 None) / reason
    """
    p = active_window_params(params)
    ref = {'efermi': None, 'mode': 'unknown', 'shift': 0.0, 'gaps': [],
           'gap_at_zero': None, 'gap_at_efermi': None, 'doscar': None,
           'route': None, 'reason': ''}

    total_dos = np.asarray(total_dos, dtype=float)
    if len(total_dos) == 0:
        ref['reason'] = '态密度为空'
        return ref
    peak = float(np.max(total_dos)) if len(total_dos) else 0.0
    edge_tol = tol if tol is not None else max(0.05, peak * p['edge_tol_ratio'])

    ref['efermi'] = read_efermi(outcar_path)
    gaps = _internal_gaps(energy, total_dos, edge_tol, min_gap_width)
    ref['gaps'] = gaps

    # ---------- 路线 A：内部带隙 ----------
    if gaps:
        def _gap_mid_containing(x):
            for a, b, mid in gaps:
                if a <= x <= b:
                    return mid
            return None

        ref['gap_at_zero'] = _gap_mid_containing(0.0)
        if ref['efermi'] is not None:
            ref['gap_at_efermi'] = _gap_mid_containing(ref['efermi'])

        mid0, midef = ref['gap_at_zero'], ref['gap_at_efermi']
        if mid0 is not None and midef is None:
            ref.update(mode='e-ef', route='gap',
                       reason=f'0 eV 落在内部带隙 [{mid0:.3f} eV 附近]')
            return ref
        if midef is not None and mid0 is None:
            ref.update(mode='absolute', shift=-float(ref['efermi']), route='gap',
                       reason=f'E_fermi = {ref["efermi"]:.4f} eV 落在内部带隙，0 eV 不在任何带隙内')
            return ref
        if mid0 is not None and midef is not None:
            # 两个候选都落在（多半是同一个）带隙内：此时平移量很小，保守地不平移
            ref.update(mode='e-ef', route='gap',
                       reason='0 与 E_fermi 都落在带隙内，平移量很小，保守取"已是 E − E_F"且不平移')
            return ref
        gap_note = f'0 eV 与 E_fermi = {ref["efermi"]} eV 都不在任何内部带隙内'
    else:
        gap_note = '未探测到内部带隙（很可能为金属）'

    # ---------- 路线 B：DOSCAR + NELECT ----------
    via = _resolve_via_doscar(energy, outcar_path, doscar_path, agree_tol=EDGE_AGREE_TOL)
    if via:
        ref['doscar'] = via
        ref['mode'] = via['mode']
        ref['shift'] = via['shift']
        ref['route'] = 'doscar'
        if via['basis'] == 'doscar-same-grid':
            ref['reason'] = (f'DOSCAR 总量块积分到 NELECT={via["nelect"]:.1f} 得费米边 '
                             f'{via["ef_doscar"]:.4f} eV，与 OUTCAR E-fermi 一致'
                             f'（DOSCAR 为 {via["doscar_mode"]} 框架）；PDOS 网格与 DOSCAR 相同')
        else:
            ref['reason'] = (f'DOSCAR 总量块积分费米边 {via["ef_doscar"]:.4f} eV；PDOS 网格相对 '
                             f'DOSCAR 位移 {via["implied_shift"]:+.4f} eV ≈ −E_fermi，'
                             f'即导出时已把能量轴减过费米能')
        return ref

    ref['reason'] = gap_note + '；DOSCAR/NELECT 路线也未得出结论（文件缺失、无 NELECT 或网格对不上）'
    return ref


def format_reference(ref, indent="    "):
    """把参考系判定整理成可打印 / 可写入报告的多行文本"""
    if not ref:
        return f"{indent}(未做能量轴参考系判定)"
    ef = ref.get('efermi')
    ef_s = f"{ef:.4f} eV" if ef is not None else "未读到（OUTCAR 缺失或无 E-fermi 行）"
    gaps = ref.get('gaps') or []
    gaps_s = ("; ".join(f"[{a:.2f}, {b:.2f}] 中点 {m:.2f}" for a, b, m in gaps)
              if gaps else "未探测到内部带隙")

    lines = [f"{indent}• OUTCAR E-fermi      : {ef_s}",
             f"{indent}• 内部带隙 (两侧皆有态): {gaps_s}"]
    g0, gef = ref.get('gap_at_zero'), ref.get('gap_at_efermi')
    lines.append(f"{indent}• 含 0 eV 的带隙      : "
                 + (f"中点 {g0:.4f} eV" if g0 is not None else "无"))
    if ef is not None:
        lines.append(f"{indent}• 含 E_fermi 的带隙   : "
                     + (f"中点 {gef:.4f} eV" if gef is not None else "无"))

    via = ref.get('doscar')
    if via:
        n_s = f"{via['nelect']:.1f}" if via.get('nelect') is not None else "-"
        lines.append(f"{indent}• DOSCAR+NELECT 路线  : 积分费米边 {via['ef_doscar']:.4f} eV "
                     f"(NELECT={n_s}) -> DOSCAR 判定为 {via['doscar_mode']}")
        lines.append(f"{indent}  PDOS 网格相对位移   : {via['implied_shift']:+.4f} eV")
    else:
        lines.append(f"{indent}• DOSCAR+NELECT 路线  : 未得出结论"
                     f"（DOSCAR 缺失、无 NELECT，或两个网格对不上）")

    route_s = {'gap': '内部带隙', 'doscar': 'DOSCAR+NELECT'}.get(ref.get('route'), '—')
    if ref.get('mode') == 'e-ef':
        lines.append(f"{indent}• 判定                : 能量轴已是 E − E_F（依据: {route_s}），不做平移")
    elif ref.get('mode') == 'absolute':
        lines.append(f"{indent}• 判定                : 能量轴为**绝对能量**（依据: {route_s}）")
        lines.append(f"{indent}  已整体平移 {ref.get('shift', 0.0):+.4f} eV，把窗口统一到 E − E_F = 0 参考")
    else:
        lines.append(f"{indent}• 判定                : **无法判定**（两条路线都没结论），未做平移")
        lines.append(f"{indent}  ⚠ 警告: 本报告窗口上界 0.00 eV 未必是真正的费米能，"
                     f"引用数值前请人工核对。")
    if ref.get('reason'):
        lines.append(f"{indent}  依据: {ref['reason']}")
    return "\n".join(lines)
