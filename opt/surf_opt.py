# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path

from core import parse_poscar, setup_magmom_and_u, smart_modify_incar, TM_DATA, TRANSITION_METALS, NON_METALS
from .common import (apply_vaspkit_kpoints, resolve_metal_smearing,
                     potcar_recommended_encut, read_incar_value, ask_ibrion, suggest_ibrion)
from ui import TaskSubmitter


# 回退到 POSCAR 时用于确认"它确实是平板模型"的最小真空层厚度（Å）。
# 体相结构的最大连续空隙通常只有 1–3 Å；平板模型一般 ≥ 10 Å。
MIN_SLAB_VACUUM = 8.0


def find_ancestor_file(base_dir, name, max_up=4, prefer_parent=True):
    """查找母版文件。

    `prefer_parent=True`（默认）时**从上级开始**向下找：../name、../../name，最后才 ./name。
    原因：原位模式下当前目录里往往已经有一份**上次运行生成的** INCAR /
    vasp_slurm.sh，若"当前目录优先"，就会把那份产物当成母版继续继承下去
    （典型症状：ALGO / NELM 明明母版是 Normal / 200，结果继承了上一轮的
    Fast / 90）。母版在本级、上级没有该文件时仍会回退到 ./name。

    典型布局：Mo/{INCAR,POSCAR,...} 是体相母版；Mo/001/ 放表面模型，\n    Mo/001/o/H2O/ 这类三层嵌套也能向上找到母版（max_up 默认 4）。
    """
    base = Path(base_dir).resolve()
    candidates = []
    if prefer_parent:
        p = base.parent
        for _ in range(max_up):
            candidates.append(p / name)
            if p.parent == p:
                break
            p = p.parent
        candidates.append(base / name)
    else:
        p = base
        for _ in range(max_up + 1):
            candidates.append(p / name)
            if p.parent == p:
                break
            p = p.parent
    for cand in candidates:
        if cand.exists() and cand.stat().st_size > 0:
            return cand
    return None


def detect_vacuum_axis(cell, coords_cart):
    """自动扫描 x, y, z 轴，识别最大连续无原子空隙所在的真空层指向轴"""
    axis_names = ['x', 'y', 'z']
    max_gaps = []

    for axis_idx in range(3):
        vals = np.sort(coords_cart[:, axis_idx])
        cell_len = np.linalg.norm(cell[axis_idx])

        diffs = np.diff(vals)
        max_internal_gap = np.max(diffs) if len(diffs) > 0 else 0.0

        periodic_gap = (vals[0] + cell_len) - vals[-1]
        actual_max_gap = max(max_internal_gap, periodic_gap)
        max_gaps.append(actual_max_gap)

    vac_axis_idx = int(np.argmax(max_gaps))
    vac_axis_name = axis_names[vac_axis_idx]
    return vac_axis_idx, vac_axis_name, max_gaps[vac_axis_idx]


def parse_parent_magnetic_and_u(base_incar_path, parent_elements):
    """从母版体相 INCAR 中流式反演各元素的单个原子初始磁矩与 LDAUU 值"""
    parent_mag_dict = {}
    parent_u_dict = {}

    if not base_incar_path.exists():
        return parent_mag_dict, parent_u_dict

    try:
        with open(base_incar_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = f.readlines()

        magmom_str = None
        ldauu_str = None

        for line in lines:
            line_clean = line.split('#')[0].split('!')[0].strip()
            if '=' in line_clean:
                k, v = map(str.strip, line_clean.split('=', 1))
                if k.upper() == 'MAGMOM':
                    magmom_str = v
                elif k.upper() == 'LDAUU':
                    ldauu_str = v

        if magmom_str and parent_elements:
            tokens = magmom_str.split()
            unpacked_mags = []
            for t in tokens:
                if '*' in t:
                    c, val = t.split('*')
                    unpacked_mags.extend([float(val)] * int(c))
                else:
                    unpacked_mags.append(float(t))

            parent_poscar = base_incar_path.parent / "POSCAR"
            if parent_poscar.exists():
                p_elems, p_counts, _, _, _ = parse_poscar(parent_poscar)
                cur_ptr = 0
                for el, count in zip(p_elems, p_counts):
                    if cur_ptr < len(unpacked_mags):
                        parent_mag_dict[el] = unpacked_mags[cur_ptr]
                    cur_ptr += count

        if ldauu_str and parent_elements:
            u_vals = [float(x) for x in ldauu_str.split()]
            for el, u_val in zip(parent_elements, u_vals):
                if el in TRANSITION_METALS:
                    parent_u_dict[el] = u_val

    except Exception:
        pass

    return parent_mag_dict, parent_u_dict


def write_selective_poscar(output_path, cell, elements, counts, coords_cart, fixed_mask, comment="Surface Slab with Selective Dynamics"):
    """输出符合 VASP 原生规范且带 Selective dynamics 的 POSCAR 文件"""
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(f"{comment}\n")
        f.write("1.0\n")
        for vec in cell:
            f.write(f"  {vec[0]:21.16f} {vec[1]:21.16f} {vec[2]:21.16f}\n")
        f.write("  " + "  ".join(elements) + "\n")
        f.write("  " + "  ".join(map(str, counts)) + "\n")
        f.write("Selective dynamics\n")
        f.write("Cartesian\n")
        for coord, is_fixed in zip(coords_cart, fixed_mask):
            flag = "F   F   F" if is_fixed else "T   T   T"
            f.write(f"  {coord[0]:21.16f} {coord[1]:21.16f} {coord[2]:21.16f}   {flag}\n")


def detect_layer_groups(axis_coords, tol=0.5):
    """沿真空轴把原子聚成"原子层"。

    判据：按坐标升序扫描，若当前原子与**本层第一个原子**的坐标差 > tol 就开新层。
    （与"和前一个原子比"相比，这种判据不会被层内 buckling 逐步累积而把相邻层合并。）

    返回 [(z_min, z_max, [原子索引...]), ...]，按 z_min 升序，索引与输入数组同序。
    """
    coords = np.asarray(axis_coords, dtype=float)
    order = np.argsort(coords)
    groups = []
    cur = []
    for i in order:
        if not cur:
            cur = [int(i)]
            continue
        if float(coords[i]) - float(coords[cur[0]]) > tol:
            groups.append(cur)
            cur = [int(i)]
        else:
            cur.append(int(i))
    if cur:
        groups.append(cur)

    out = []
    for idxs in groups:
        zs = coords[idxs]
        out.append((float(np.min(zs)), float(np.max(zs)), idxs))
    return out


def run_surf_opt_workflow(args=None):
    """🚀 VASPFLOW: 表面模型自适应真空层检测、选择性固定与结构弛豫部署。

    与 `cell` 一致：**不带目录名时原位生成**（直接写当前目录），带目录名才隔离输出。
    """
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else None
    in_place = target_folder is None
    target_dir = base_dir if in_place else base_dir / target_folder

    print("\n" + "=" * 90)
    where = "当前目录（原位生成，不建子目录）" if in_place else f"./{target_folder}/"
    print(f" 🧭 VASPFLOW SURF: 表面平板模型定向固定与结构弛豫 ➡️ [ 目标执行区: {where} ]")
    print("=" * 90)

    # 1. 结构文件：优先 POSCAR_surf；没有则回退到 POSCAR（稍后用真空层厚度校验）
    src_structure = base_dir / "POSCAR_surf"
    fallback_from_poscar = False
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        cand = base_dir / "POSCAR"
        if cand.exists() and cand.stat().st_size > 0:
            src_structure = cand
            fallback_from_poscar = True
            print("[*] 未发现 【POSCAR_surf】，改用当前目录的 【POSCAR】"
                  "（随后会校验真空层厚度确认它是平板模型）")
        else:
            print("[-] 错误: 当前目录下未检测到有效的表面模型文件！")
            print("    👉 请将构建好的表面结构命名为 POSCAR_surf 或 POSCAR 后重新运行。")
            return

    print(f"[*] 成功定位表面结构源文件: {src_structure.name}")
    print(f"[*] 正在从输入结构中流式解耦晶格几何...")

    with open(src_structure, 'r', encoding='utf-8', errors='ignore') as f:
        raw_lines = [l.strip() for l in f if l.strip()]

    scale = float(raw_lines[1])
    cell = np.array([[float(x) for x in raw_lines[i].split()] for i in range(2, 5)]) * scale

    line5 = raw_lines[5].split()
    if line5[0].isalpha():
        surf_elements = line5
        surf_counts = [int(x) for x in raw_lines[6].split()]
        start_idx = 7
    else:
        surf_counts = [int(x) for x in line5]
        surf_elements = [f"X{i+1}" for i in range(len(surf_counts))]
        start_idx = 6

    if raw_lines[start_idx].lower().startswith('s'):
        start_idx += 1
    coord_type = raw_lines[start_idx].lower()
    start_idx += 1

    total_atoms = sum(surf_counts)
    raw_coords = np.array([[float(x) for x in raw_lines[start_idx + i].split()[:3]] for i in range(total_atoms)])

    if coord_type.startswith('d') or coord_type.startswith('f'):
        coords_cart = np.dot(raw_coords, cell)
    else:
        coords_cart = raw_coords * scale

    # 2. 自动检测真空层所在轴
    vac_axis_idx, vac_axis_name, max_gap = detect_vacuum_axis(cell, coords_cart)
    print(f"\n[+] 自动晶格空间扫描完成:")
    print(f"    • 检出真空层法向轴 : 【{vac_axis_name.upper()} 轴】 (连续真空区域厚度达: {max_gap:.3f} Å)")
    print(f"    • 表面平板原子总数 : {total_atoms} 个")

    # 回退到 POSCAR 时，用真空层厚度确认它确实是平板模型（体相结构不该被当 slab）
    if fallback_from_poscar:
        if max_gap < MIN_SLAB_VACUUM:
            print(f"\n[-] 【POSCAR】看起来不是表面平板模型：最大连续空隙仅 {max_gap:.3f} Å"
                  f"（低于判定阈值 {MIN_SLAB_VACUUM:.1f} Å）。")
            print("    👉 体相结构请用 cell/geo；确属表面模型的话请在法向补齐真空层，")
            print("       或显式命名为 POSCAR_surf 后重试（该名字不做真空层校验）。")
            return
        print(f"    [√] 真空层校验通过（{max_gap:.3f} Å ≥ {MIN_SLAB_VACUUM:.1f} Å），按平板模型继续。")

    axis_coords = coords_cart[:, vac_axis_idx]
    min_coord = float(np.min(axis_coords))
    max_coord = float(np.max(axis_coords))
    slab_span = max_coord - min_coord
    print(f"    • 原子层在 {vac_axis_name.upper()} 轴物理分布: {min_coord:.3f} Å 至 {max_coord:.3f} Å (总跨度: {slab_span:.3f} Å)")

    # 3. 交互式选择固定方式：按厚度区间（原逻辑）或按原子层数（新增）
    print("\n" + "-" * 70)
    print(" 🕹️  基底原子固定方式")
    print("     [1] 按厚度区间（Å）—— 输入上下限，固定该厚度范围内的所有原子（原有逻辑）")
    print("     [2] 按原子层数     —— 从最靠近底部的一侧开始，固定第 1 层、第 1~2 层 …")
    print("-" * 70)
    mode_raw = input("  [?] 请选择固定方式 (1/2, 回车默认 1): ").strip() or "1"

    fixed_mask = [False] * total_atoms

    if mode_raw.strip() == "2":
        # ---- 按原子层数固定 ----
        layer_tol = 0.5
        groups = detect_layer_groups(axis_coords, tol=layer_tol)
        print(f"\n  [*] 沿 {vac_axis_name.upper()} 轴检出 【{len(groups)}】 个原子层"
              f"（层内判据: 与本层首原子坐标差 ≤ {layer_tol} Å）：")
        for li, (lo, hi, idxs) in enumerate(groups, 1):
            span = f"{lo:.3f} Å" if abs(hi - lo) < 1e-6 else f"{lo:.3f} ~ {hi:.3f} Å"
            print(f"       第 {li:>2d} 层: {span:<24s} 原子数 {len(idxs):>3d}")

        while True:
            n_raw = input(f"  [?] 固定最靠近底部的层数 N (1-{len(groups)}, 回车默认 1): ").strip() or "1"
            if n_raw.isdigit() and 1 <= int(n_raw) <= len(groups):
                n_fix = int(n_raw)
                break
            print(f"[-] 请输入 1 到 {len(groups)} 之间的整数。")

        for _lo, _hi, idxs in groups[:n_fix]:
            for i in idxs:
                fixed_mask[i] = True
        fixed_count = sum(fixed_mask)
        print(f"\n  [√] 已选定固定底部 {n_fix} 层"
              f"（{groups[0][0]:.3f} ~ {groups[n_fix-1][1]:.3f} Å 范围）。")
    else:
        # ---- 按厚度区间固定（原有逻辑，行为保持不变）----
        print(f"\n 🕹️  原子固定范围设置 (相对于底层最小坐标 {min_coord:.3f} Å)")
        print("     💡 例如输入 '0 5' 代表固定从最底部算起 0 到 5 Å 厚度范围内的所有基底原子。")
        print("     💡 若部分原子坐标稍小于 0 Å (如 -0.05 Å)，系统将自动兼容并将其固定。")
        print("-" * 70)

        while True:
            range_raw = input(f"  [?] 请输入固定的厚度距离范围 [下限, 上限] (单位 Å, 如 '0 5', 回车默认 '0 5'): ").strip() or "0 5"
            nums = [float(x) for x in re.findall(r'[-\d\.]+', range_raw)]
            if len(nums) >= 2:
                d_low, d_high = min(nums[0], nums[1]), max(nums[0], nums[1])
                break
            elif len(nums) == 1:
                d_low, d_high = 0.0, nums[0]
                break
            print("[-] 格式错误，请重新输入范围 (如 0 5)。")

        cutoff_min = min_coord + d_low - 0.5
        cutoff_max = min_coord + d_high

        for ai, val in enumerate(axis_coords):
            if cutoff_min <= val <= cutoff_max:
                fixed_mask[ai] = True
        fixed_count = sum(fixed_mask)

    relaxed_count = total_atoms - fixed_count
    print(f"\n  [√] 原子约束设定成功: 共锁定固定 【{fixed_count}】 个原子 (F F F)，剩余 【{relaxed_count}】 个原子自由弛豫 (T T T)。")

    # 4. 确定输出位置与 POSCAR 落点
    target_dir.mkdir(parents=True, exist_ok=True)
    dest_poscar = target_dir / "POSCAR"

    if in_place:
        # 原位模式：目标就是当前目录
        if src_structure.name == "POSCAR_surf":
            shutil.move(str(src_structure), str(dest_poscar))
            print("  [+] 已将 【POSCAR_surf】 重命名为 ./POSCAR（原位生成）")
        else:
            print("  [+] 原位模式：直接在当前目录就地重写 POSCAR（注入 Selective dynamics）")
    elif fallback_from_poscar:
        # 回退场景：母版 POSCAR 还要留给 cell/geo 等流程，复制而不是移动
        shutil.copy2(src_structure, dest_poscar)
        print(f"  [+] 已从 【POSCAR】 复制表面结构至: ./{target_folder}/POSCAR（原 POSCAR 保留）")
    else:
        shutil.move(str(src_structure), str(dest_poscar))
        print(f"  [+] 已将 【POSCAR_surf】 移动并重命名为: ./{target_folder}/POSCAR")

    write_selective_poscar(
        output_path=dest_poscar,
        cell=cell,
        elements=surf_elements,
        counts=surf_counts,
        coords_cart=coords_cart,
        fixed_mask=fixed_mask,
        comment=f"Surface Slab - {fixed_count} fixed atoms along {vac_axis_name}"
    )
    print(f"  [√] 成功注入 Selective dynamics 动力学约束标签！")

    # 5. POTCAR 与 KPOINTS 自动生成
    print(f"\n  [*] 正在 [{where}] 调用 vaspkit (103) 生成匹配 POTCAR...")
    subprocess.run(['vaspkit'], cwd=target_dir, input="103\n", text=True, capture_output=True)

    kspace_input = input("  [?] 请输入表面体系 K-Spacing (单位 2*pi/A, 回车默认 0.04, 输入 0 为单 Gamma): ").strip() or "0.04"
    apply_vaspkit_kpoints(target_dir, kspace_input)

    kpoints_f = target_dir / "KPOINTS"
    if kpoints_f.exists() and kspace_input not in ["0", "0.0"]:
        try:
            with open(kpoints_f, 'r') as kf:
                klines = kf.readlines()
            if len(klines) >= 4:
                k_mesh = [int(x) for x in klines[3].split()]
                if len(k_mesh) == 3:
                    k_mesh[vac_axis_idx] = 1
                    klines[3] = f"  {k_mesh[0]}   {k_mesh[1]}   {k_mesh[2]}\n"
                    with open(kpoints_f, 'w') as kf:
                        kf.writelines(klines)
                    print(f"  [+] [二维优化] 自动折叠真空层法向 K 点为 1: 网格锁定为 {k_mesh[0]}x{k_mesh[1]}x{k_mesh[2]}")
        except Exception:
            pass

    # 5.5) LREAL 与 ENCUT：表面模型也可控。
    #      LREAL 默认沿用母版 INCAR（没有则 Auto）；ENCUT 默认沿用母版，
    #      母版没有则提示 POTCAR 推荐的 1.3 × max(ENMAX)，回车表示不覆写。
    _inherited_incar = find_ancestor_file(base_dir, "INCAR")
    _parent_lreal = (read_incar_value(_inherited_incar, "LREAL")
                     if _inherited_incar else None) or "Auto"
    print("\n" + "-" * 70)
    lreal_raw = input(f"  [?] 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 回车沿用母版 {_parent_lreal}): ").strip()
    _surf_lreal = lreal_raw or _parent_lreal

    _enc_suggest = potcar_recommended_encut(target_dir / "POTCAR")
    _parent_encut = read_incar_value(_inherited_incar, "ENCUT") if _inherited_incar else None

    def _to_int(v):
        try:
            return int(float(v))
        except (TypeError, ValueError):
            return None

    # ENCUT 默认取 POTCAR 推荐值（1.3 × max(ENMAX)）；读不到才退回母版值
    _enc_default = _enc_suggest if _enc_suggest else _to_int(_parent_encut)
    if _enc_default:
        _enc_default_txt = (f"推荐 {_enc_default}" if _enc_suggest
                            else f"沿用母版 {_enc_default}")
    else:
        _enc_default_txt = "不覆写（用 POTCAR 默认 ENMAX）"
    encut_raw = input(f"  [?] 输入截断能 ENCUT (eV, 回车{_enc_default_txt}): ").strip()
    _surf_encut = _to_int(encut_raw) if encut_raw else _enc_default
    if encut_raw and _surf_encut is None:
        print(f"  [!] 无法解析 '{encut_raw}'，回落到 {_enc_default}")
        _surf_encut = _enc_default
    if _surf_encut is not None and _surf_encut <= 0:
        print("  [!] ENCUT 必须为正数，本次不覆写")
        _surf_encut = None
    print(f"      [√] LREAL = {_surf_lreal}"
          + (f"，ENCUT = {_surf_encut} eV" if _surf_encut else "，ENCUT 沿用 POTCAR 默认"))
    print("-" * 70)

    # 6. INCAR 继承与调整
    # 母版 INCAR：优先当前目录，其次向上（典型是 ../INCAR —— 表面模型放在
    # Mo/001/ 里，体相母版在 Mo/）。这样在 001/ 里跑 surf 也能继承到母版参数。
    parent_incar = find_ancestor_file(base_dir, "INCAR") or (base_dir / "INCAR")
    dest_incar = target_dir / "INCAR"
    if parent_incar.exists() and parent_incar.resolve() != dest_incar.resolve():
        # 隔离输出 / 母版在上级：把母版 INCAR 整体复制过去（继承全部参数）
        shutil.copy2(parent_incar, dest_incar)
    elif not dest_incar.exists():
        dest_incar.touch()
    if parent_incar.exists() and parent_incar.resolve() != (base_dir / "INCAR").resolve():
        print(f"  [+] 继承母版参数来源: {parent_incar}")
    # 原位模式：parent 与 dest 是同一个文件，原地改写即"继承 + 覆盖"

    parent_has_spin = False
    parent_elements = []
    _parent_poscar = find_ancestor_file(base_dir, "POSCAR")
    if _parent_poscar is not None:
        try:
            p_elems, _, _, _, _ = parse_poscar(_parent_poscar)
            parent_elements = p_elems
        except SystemExit:
            pass

    if parent_incar.exists():
        try:
            with open(parent_incar, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ISPIN' and v == '2':
                            parent_has_spin = True
                            break
        except Exception:
            pass

    # 离子弛豫算法（表面平板：自由度多、只弛豫原子 -> 默认 CG，可改准牛顿）
    _surf_n_free = int(total_atoms - fixed_count)
    _surf_ibrion = ask_ibrion(default=suggest_ibrion(2, _surf_n_free), isif=2,
                              n_free=_surf_n_free,
                              note=f"本次自由原子 {_surf_n_free} 个")

    surf_overrides = {
        'IBRION': _surf_ibrion,
        'ISIF': 2,
        'NSW': 500,
        'EDIFF': "1E-05",
        'EDIFFG': "-3E-02",
        'ISYM': 0,
        'LREAL': _surf_lreal,
    }
    to_disable = ['SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT', 'POTIM']
    if _surf_encut:
        surf_overrides['ENCUT'] = _surf_encut

    # 基底金属判定：只看**被固定的那部分原子**（衬底）。
    # 这样既能覆盖纯金属 slab，也能覆盖"分子吸附在金属表面"——吸附分子不会被固定，
    # 因此不会把整体判定成非金属。判为金属则自动 ISMEAR=1 并交互确认 SIGMA。
    _per_atom_elements = []
    for _el, _cnt in zip(surf_elements, surf_counts):
        _per_atom_elements.extend([_el] * int(_cnt))
    _substrate_elements = sorted({_per_atom_elements[i]
                                  for i, _f in enumerate(fixed_mask) if _f})
    _substrate_is_metal = bool(_substrate_elements) and all(
        _el not in NON_METALS for _el in _substrate_elements)

    # 偶极修正只对**非金属**体系有意义。金属平板会完全屏蔽这个人为的电势台阶，
    # VASP 因此给出沿真空轴的巨大非物理力（实测六方 Ti 平板顶层 4 个原子被推了
    # −43.8 Å，跨过整个晶胞）。金属基底必须关掉，并把母版里可能残留的设置注掉。
    if _substrate_is_metal:
        to_disable = list(to_disable) + ['LDIPOL', 'IDIPOL']
    else:
        surf_overrides['LDIPOL'] = ".TRUE."
        surf_overrides['IDIPOL'] = vac_axis_idx + 1

    _metal_sigma = resolve_metal_smearing(_substrate_elements, _substrate_is_metal,
                                          {}, what="基底")
    if _metal_sigma is not None:
        surf_overrides['ISMEAR'] = 1
        surf_overrides['SIGMA'] = f"{_metal_sigma:g}"

    if parent_has_spin:
        parent_mag_dict, parent_u_dict = parse_parent_magnetic_and_u(parent_incar, parent_elements)

        surf_u_dict = {}
        surf_mag_dict = {}

        for el in surf_elements:
            if el in TRANSITION_METALS:
                if el in parent_u_dict:
                    surf_u_dict[el] = parent_u_dict[el]
                else:
                    surf_u_dict[el] = TM_DATA[el]['u_default']

                if el in parent_mag_dict:
                    surf_mag_dict[el] = parent_mag_dict[el]
                else:
                    surf_mag_dict[el] = TM_DATA[el]['mag']
            else:
                surf_mag_dict[el] = 0.0

        mag_list, ldaul, ldauu, ldauj = [], [], [], []
        has_tm_in_surf = any(el in TRANSITION_METALS for el in surf_elements)

        for el, count in zip(surf_elements, surf_counts):
            mag_val = surf_mag_dict.get(el, 0.0)
            mag_list.append(f"{count}*{mag_val}")

            if el in TRANSITION_METALS:
                u_val = surf_u_dict.get(el, 0.0)
                ldaul.append("-1" if abs(u_val) < 0.01 else "2")
                ldauu.append(str(u_val))
                ldauj.append("0")
            else:
                ldaul.append("-1")
                ldauu.append("0")
                ldauj.append("0")

        surf_overrides['ISPIN'] = 2
        surf_overrides['MAGMOM'] = " ".join(mag_list)

        if has_tm_in_surf:
            surf_overrides.update({
                'LDAU': ".TRUE.",
                'LDAUTYPE': 2,
                'LDAUL': " ".join(ldaul),
                'LDAUU': " ".join(ldauu),
                'LDAUJ': " ".join(ldauj)
            })
        else:
            to_disable.extend(['LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

        print(f"\n  [+] [自旋与U对齐] 成功重构表面排布对应的 MAGMOM 与 Hubbard U 数组:")
        print(f"      -> MAGMOM: {surf_overrides['MAGMOM']}")
        if has_tm_in_surf:
            print(f"      -> LDAUU : {surf_overrides['LDAUU']}")
    else:
        surf_overrides['ISPIN'] = 1
        to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

    smart_modify_incar(dest_incar, surf_overrides, to_disable=to_disable)

    _src_sbatch = find_ancestor_file(base_dir, "vasp_slurm.sh") or (base_dir / "vasp_slurm.sh")
    _dst_sbatch = target_dir / "vasp_slurm.sh"
    if _src_sbatch.exists() and _src_sbatch.resolve() != _dst_sbatch.resolve():
        shutil.copy2(_src_sbatch, _dst_sbatch)

    print("\n" + "=" * 90)
    print(f"[√] 🎉 表面模型弛豫环境构建完毕！执行路径: {target_dir.resolve()}/")
    print("=" * 90)

    # 统一使用 TaskSubmitter 提交
    if (target_dir / "vasp_slurm.sh").exists():
        sub_choice = input("\n[?] 是否立即调用 sbatch 提交表面弛豫作业？ (y/n, 回车默认 y): ").strip().lower() or 'y'
        if sub_choice == 'y':
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="SURF Slab Relaxation")