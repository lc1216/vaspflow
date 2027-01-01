# -*- coding: utf-8 -*-
import os
import sys
import re
import math
import numpy as np
from pathlib import Path

try:
    from scipy.spatial import ConvexHull
    SCIPY_AVAILABLE = True
except ImportError:
    SCIPY_AVAILABLE = False

DEFAULT_BULK_ENERGIES = {
    'Li': -1.90,
    'Na': -1.31,
    'K':  -1.02,
    'Mg': -1.52,
    'Zn': -1.25,
    'Al': -3.67,
    'Ca': -1.97
}


def _prompt_with_default(prompt: str, default: str) -> str:
    """交互读取；在非交互（管道/CI/EOF）环境回落到默认值，避免后处理流程中断。"""
    try:
        value = input(prompt).strip()
    except (EOFError, OSError):
        print(f"{prompt}{default}  [非交互环境，使用默认值]")
        return default
    return value if value else default


def _extract_last_toten_from_outcar(outcar_path: Path):
    """从 OUTCAR 中流式倒序读取最后一个收敛的 TOTEN 能量"""
    if not outcar_path.exists() or outcar_path.stat().st_size == 0:
        return None
    toten = None
    try:
        with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "free  energy   TOTEN" in line:
                    m = re.search(r"TOTEN\s*=\s*([-\d\.]+)", line)
                    if m:
                        toten = float(m.group(1))
    except Exception:
        pass
    return toten


def _parse_lattice_from_contcar(contcar_path: Path):
    """
    解析 CONTCAR 提取单胞参数：
    返回 a, b, c, alpha, beta, gamma, Volume
    """
    if not contcar_path.exists() or contcar_path.stat().st_size == 0:
        return None
    try:
        with open(contcar_path, 'r', encoding='utf-8', errors='ignore') as f:
            lines = [l.strip() for l in f if l.strip()]

        scale = float(lines[1])
        v1 = np.array([float(x) for x in lines[2].split()[:3]]) * scale
        v2 = np.array([float(x) for x in lines[3].split()[:3]]) * scale
        v3 = np.array([float(x) for x in lines[4].split()[:3]]) * scale

        a = np.linalg.norm(v1)
        b = np.linalg.norm(v2)
        c = np.linalg.norm(v3)

        def calc_angle(u, v):
            cos_val = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))
            cos_val = np.clip(cos_val, -1.0, 1.0)
            return math.degrees(math.acos(cos_val))

        alpha = calc_angle(v2, v3)
        beta  = calc_angle(v1, v3)
        gamma = calc_angle(v1, v2)

        volume = abs(np.dot(v1, np.cross(v2, v3)))

        return {
            'a': a, 'b': b, 'c': c,
            'alpha': alpha, 'beta': beta, 'gamma': gamma,
            'volume': volume
        }
    except Exception:
        return None


def _parse_phase_dir(d_path: Path):
    """解析子目录名称，提取元素、剩余数及扣除数"""
    name = d_path.name
    m1 = re.match(r'^([A-Za-z]+)(\d+)_del(\d+)$', name, re.IGNORECASE)
    if m1:
        elem = m1.group(1)
        rem = int(m1.group(2))
        del_count = int(m1.group(3))
        return elem, rem, del_count

    m2 = re.match(r'^([A-Za-z]+)(\d+)$', name)
    if m2:
        elem = m2.group(1)
        rem = int(m2.group(2))
        return elem, rem, None

    return None, None, None


def _get_cartesian_and_types(contcar_path: Path):
    """从 CONTCAR 中解析得到点阵矩阵、元素列表及所有原子的绝对直角坐标"""
    with open(contcar_path, 'r', encoding='utf-8', errors='ignore') as f:
        lines = [l.strip() for l in f if l.strip()]

    scale = float(lines[1])
    lattice = np.zeros((3, 3))
    for i in range(3):
        lattice[i] = np.array([float(x) for x in lines[2 + i].split()[:3]]) * scale

    elements = lines[5].split()
    counts = [int(x) for x in lines[6].split()]

    line_offset = 7
    if lines[7][0].upper() in ['S']:
        line_offset = 8

    coord_type = lines[line_offset][0].upper()
    line_offset += 1

    total_atoms = sum(counts)
    atom_types = []
    for el, cnt in zip(elements, counts):
        atom_types.extend([el] * cnt)

    coords = []
    for i in range(total_atoms):
        coords.append([float(x) for x in lines[line_offset + i].split()[:3]])
    coords = np.array(coords)

    if coord_type in ['D', 'F']:
        cart_coords = np.dot(coords, lattice)
    else:
        cart_coords = coords * scale

    return lattice, atom_types, cart_coords


def _calculate_polyhedral_metrics(contcar_path: Path, center_elem: str, ligand_elem: str = 'O', cutoff: float = 2.6):
    """
    流式计算配位多面体的两项核心几何指标：
    1. Baur 键长畸变指数 D = (1/n) * sum(|d_i - d_mean| / d_mean)
    2. 配位多面体体积 Volume (Å³)
    """
    if not contcar_path.exists() or contcar_path.stat().st_size == 0:
        return [], []
    try:
        lattice, atom_types, cart_coords = _get_cartesian_and_types(contcar_path)

        center_indices = [i for i, sym in enumerate(atom_types) if sym.lower() == center_elem.lower()]
        ligand_indices = [i for i, sym in enumerate(atom_types) if sym.lower() == ligand_elem.lower()]

        if not center_indices or not ligand_indices:
            return [], []

        shifts = []
        for dx in [-1, 0, 1]:
            for dy in [-1, 0, 1]:
                for dz in [-1, 0, 1]:
                    shifts.append(dx * lattice[0] + dy * lattice[1] + dz * lattice[2])
        shifts = np.array(shifts)

        distortions = []
        volumes = []

        for c_idx in center_indices:
            c_pos = cart_coords[c_idx]
            bonds = []
            ligand_positions = []

            for l_idx in ligand_indices:
                l_pos = cart_coords[l_idx]
                diffs = (l_pos + shifts) - c_pos
                dists = np.linalg.norm(diffs, axis=1)
                min_arg = np.argmin(dists)
                min_d = dists[min_arg]
                if 1.0 < min_d <= cutoff:
                    bonds.append(min_d)
                    ligand_positions.append(l_pos + shifts[min_arg])

            # 1. 畸变指数计算
            if len(bonds) >= 3:
                d_mean = np.mean(bonds)
                d_val = np.mean(np.abs(np.array(bonds) - d_mean)) / d_mean
            else:
                d_val = 0.0
            distortions.append(d_val)

            # 2. 多面体体积计算 (顶点数需 >= 4)
            poly_vol = 0.0
            if len(ligand_positions) >= 4:
                pts = np.array(ligand_positions)
                if SCIPY_AVAILABLE:
                    try:
                        hull = ConvexHull(pts)
                        poly_vol = hull.volume
                    except Exception:
                        poly_vol = 0.0
                else:
                    # 回退机制：以中心原子为原点，对所有外围三元组进行四面体体积微积分剖分
                    for i in range(len(pts)):
                        for j in range(i + 1, len(pts)):
                            for k in range(j + 1, len(pts)):
                                v1 = pts[i] - c_pos
                                v2 = pts[j] - c_pos
                                v3 = pts[k] - c_pos
                                sub_v = abs(np.dot(v1, np.cross(v2, v3))) / 6.0
                                poly_vol += sub_v
                    poly_vol = poly_vol / 4.0  # 粗略几何权重均分
            volumes.append(poly_vol)

        return distortions, volumes
    except Exception:
        return [], []


def run_voltage_calc(args=None):
    """📊 VASPFLOW VOLTAGE: 纯后处理单胞形变、开路电压及多面体几何演化中心"""
    args = list(args or [])
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "defect"
    master_path = base_dir / target_folder

    print("\n" + "=" * 95)
    print(f" 🔋 VASPFLOW VOLTAGE: 脱嵌开路电压与晶格参数后处理分析中心 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 95)

    if not master_path.exists() or not master_path.is_dir():
        print(f"[-] 错误: 未定位到分析目录 '{target_folder}'！请确认该目录是否存在。")
        return 1

    # 1. 扫描脱嵌相子目录
    candidate_phases = []
    detected_elements = set()

    for item in master_path.iterdir():
        if item.is_dir() and not item.name.startswith("."):
            elem, rem, del_c = _parse_phase_dir(item)
            if elem is not None and rem is not None:
                detected_elements.add(elem)
                candidate_phases.append({
                    'dir': item,
                    'name': item.name,
                    'elem': elem,
                    'rem': rem,
                    'del': del_c
                })

    if not candidate_phases:
        print(f"[-] 错误: 在 ./{target_folder}/ 下未检索到符合命名规则的脱嵌相子目录！")
        return 1

    elem_list = sorted(list(detected_elements))
    working_ion = elem_list[0]
    if len(elem_list) > 1:
        print(f"[*] 侦测到多种候选工作离子: {', '.join(elem_list)}")
        user_ion = _prompt_with_default(f"  [?] 请选择用于求解电压的工作离子 [默认: {working_ion}]: ", working_ion)
        if user_ion in elem_list:
            working_ion = user_ion

    filtered_phases = [p for p in candidate_phases if p['elem'].lower() == working_ion.lower()]

    # 2. 读取母相 (del = 0)：优先取工作目录（母版目录）的 CONTCAR/OUTCAR；
    #    若不存在，则在分析目录内部寻找 del=0 母相（便于把母版与脱嵌相放在同一文件夹）。
    parent_contcar = base_dir / "CONTCAR"
    parent_outcar  = base_dir / "OUTCAR"
    parent_source = "工作目录"
    if not (parent_contcar.exists() and parent_outcar.exists()):
        if (master_path / "CONTCAR").exists() and (master_path / "OUTCAR").exists():
            parent_contcar = master_path / "CONTCAR"
            parent_outcar  = master_path / "OUTCAR"
            parent_source = f"分析目录 {target_folder}"
    all_phases = []

    if parent_contcar.exists() and parent_outcar.exists() and parent_contcar.stat().st_size > 0 and parent_outcar.stat().st_size > 0:
        parent_toten = _extract_last_toten_from_outcar(parent_outcar)
        parent_cell = _parse_lattice_from_contcar(parent_contcar)
        if parent_toten is not None and parent_cell is not None:
            all_phases.append({
                'name': f"{working_ion}_Initial(del0)",
                'del': 0,
                'toten': parent_toten,
                'cell': parent_cell,
                'contcar': parent_contcar
            })
            print(f"[√] 成功捕获母相 (del=0, 来源: {parent_source}): TOTEN = {parent_toten:.6f} eV | 体积 = {parent_cell['volume']:.3f} Å³")
        else:
            print("[-] 提示: 母目录下 CONTCAR 或 OUTCAR 数据尚未完整收敛，跳过母相。")
    else:
        print("[-] 提示: 当前同级目录下未找到完整的 CONTCAR/OUTCAR，将仅计算子目录间的差分阶梯。")

    # 3. 提取子相资产
    print(f"\n[*] 正在流式扫描并校验子目录收敛资产...")
    for p in filtered_phases:
        sub_contcar = p['dir'] / "CONTCAR"
        sub_outcar  = p['dir'] / "OUTCAR"

        if not sub_contcar.exists() or sub_contcar.stat().st_size == 0 or \
           not sub_outcar.exists() or sub_outcar.stat().st_size == 0:
            print(f"  [-] 子目录 【{p['name']}】 尚未收敛完成 (缺失 CONTCAR/OUTCAR)，已自动跳过。")
            continue

        toten = _extract_last_toten_from_outcar(sub_outcar)
        cell = _parse_lattice_from_contcar(sub_contcar)

        if toten is None or cell is None:
            print(f"  [-] 子目录 【{p['name']}】 数据未完全收敛，已自动跳过。")
            continue

        del_val = p['del'] if p['del'] is not None else 0
        all_phases.append({
            'name': p['name'],
            'del': del_val,
            'toten': toten,
            'cell': cell,
            'contcar': sub_contcar
        })
        print(f"  [+] 成功解析 【{p['name']:<18s}】: del={del_val:2d} | TOTEN = {toten:.6f} eV | 体积 = {cell['volume']:.3f} Å³")

    if len(all_phases) < 2:
        print("\n[-] 提示: 经过筛选后，已收敛的有效相数量不足 2 个，无法构筑物理演化曲线。")
        return 1

    all_phases.sort(key=lambda x: x['del'])

    # 4. 生成 LATTICE_PARAMETERS.dat
    lattice_file = master_path / "LATTICE_PARAMETERS.dat"
    with open(lattice_file, 'w', encoding='utf-8') as f_lat:
        f_lat.write(f"# VASPFLOW Lattice Parameter Evolution during De-intercalation of {working_ion}\n")
        f_lat.write(f"# {'del_atoms':<10s} {'a(A)':<12s} {'b(A)':<12s} {'c(A)':<12s} {'alpha(deg)':<12s} {'beta(deg)':<12s} {'gamma(deg)':<12s} {'Volume(A^3)':<14s} {'Phase_Name'}\n")
        for ph in all_phases:
            c = ph['cell']
            f_lat.write(f"  {ph['del']:<10d} {c['a']:<12.6f} {c['b']:<12.6f} {c['c']:<12.6f} {c['alpha']:<12.4f} {c['beta']:<12.4f} {c['gamma']:<12.4f} {c['volume']:<14.4f} {ph['name']}\n")

    print(f"\n[√] 1. 单胞参数演化文件已生成: {lattice_file.resolve()}")

    # 5. 金属化学势配置
    def_mu = DEFAULT_BULK_ENERGIES.get(working_ion, -1.31)
    print("-" * 95)
    mu_input = _prompt_with_default(
        f"[?] 请输入金属单质 {working_ion} 的单个原子化学势 E({working_ion}_bulk) [单位 eV, 回车默认: {def_mu} eV]: ",
        str(def_mu))
    try:
        mu_metal = float(mu_input)
    except ValueError:
        print(f"  [!] 无法解析化学势 '{mu_input}'，回退默认值 {def_mu} eV")
        mu_metal = def_mu
    print(f"  [√] 选定单质参考化学势: E({working_ion}_bulk) = {mu_metal:.4f} eV/atom")

    # 6. 计算理论电压并生成 VOLTAGE_PROFILE.dat
    voltage_file = master_path / "VOLTAGE_PROFILE.dat"
    results = []
    base_phase = all_phases[0]
    results.append({
        'del': base_phase['del'],
        'toten': base_phase['toten'],
        'step_voltage': 0.0,
        'cum_voltage': 0.0,
        'name': base_phase['name']
    })

    for i in range(1, len(all_phases)):
        prev_p = all_phases[i - 1]
        curr_p = all_phases[i]

        delta_x = curr_p['del'] - prev_p['del']
        if delta_x > 0:
            delta_e = curr_p['toten'] + delta_x * mu_metal - prev_p['toten']
            step_v = delta_e / delta_x
        else:
            step_v = 0.0

        total_dx = curr_p['del'] - base_phase['del']
        if total_dx > 0:
            total_de = curr_p['toten'] + total_dx * mu_metal - base_phase['toten']
            cum_v = total_de / total_dx
        else:
            cum_v = 0.0

        results.append({
            'del': curr_p['del'],
            'toten': curr_p['toten'],
            'step_voltage': step_v,
            'cum_voltage': cum_v,
            'name': curr_p['name']
        })

    with open(voltage_file, 'w', encoding='utf-8') as f_v:
        f_v.write(f"# VASPFLOW Theoretical Voltage Profile vs {working_ion}/{working_ion}+\n")
        f_v.write(f"# Metal Bulk Chemical Potential: {mu_metal:.4f} eV/atom\n")
        f_v.write(f"# {'del_atoms':<10s} {'TOTEN(eV)':<16s} {'Step_Voltage(V)':<18s} {'Avg_Voltage(V)':<18s} {'Phase_Name'}\n")
        for idx, r in enumerate(results):
            volt_str = f"{r['step_voltage']:<18.4f}" if idx > 0 else f"{'-':<18s}"
            cum_str  = f"{r['cum_voltage']:<18.4f}" if idx > 0 else f"{'-':<18s}"
            f_v.write(f"  {r['del']:<10d} {r['toten']:<16.6f} {volt_str} {cum_str} {r['name']}\n")

    print(f"[√] 2. 能量与电压曲线文件已生成: {voltage_file.resolve()}")

    # 7. 多面体畸变指数与多面体体积双矩阵统计
    print("-" * 95)
    calc_poly = _prompt_with_default(
        "[?] 是否统计不同脱出深度下骨架配位多面体的畸变程度与多面体体积? (y/n, 默认 y): ", 'y').lower()
    if calc_poly == 'y':
        with open(all_phases[0]['contcar'], 'r', encoding='utf-8') as f_tmp:
            el_line = [l.strip() for l in f_tmp if l.strip()][5]
            cand_metals = [e for e in el_line.split() if e.lower() != working_ion.lower() and e.lower() != 'o']
        
        def_tm = cand_metals[0] if cand_metals else "Fe"
        target_tm = _prompt_with_default(f"  -> 请输入用于统计多面体的中心金属元素 (如 Fe, V, 回车默认: {def_tm}): ", def_tm)
        ligand = _prompt_with_default("  -> 请输入配体元素 (回车默认: O): ", "O")
        cutoff_in = _prompt_with_default("  -> 请输入配位搜索截断半径 Cutoff (单位 Å, 回车默认: 2.6): ", "2.6")
        try:
            cutoff_r = float(cutoff_in)
        except ValueError:
            print(f"  [!] 无法解析截断半径 '{cutoff_in}'，回退默认值 2.6 Å")
            cutoff_r = 2.6

        distortion_matrix = []
        volume_matrix = []
        phase_headers = []
        atom_count = 0

        for ph in all_phases:
            col_d, col_v = _calculate_polyhedral_metrics(ph['contcar'], center_elem=target_tm, ligand_elem=ligand, cutoff=cutoff_r)
            distortion_matrix.append(col_d)
            volume_matrix.append(col_v)
            col_tag = f"del{ph['del']}" if ph['del'] > 0 else "del0(Initial)"
            phase_headers.append(col_tag)
            if len(col_d) > atom_count:
                atom_count = len(col_d)

        if atom_count > 0:
            header_line = f"# {'Atom_Index':<14s}" + "".join([f"{h:<18s}" for h in phase_headers]) + "\n"

            # 7.1 生成多面体畸变大表 POLYHEDRAL_DISTORTION.dat
            dist_file = master_path / "POLYHEDRAL_DISTORTION.dat"
            with open(dist_file, 'w', encoding='utf-8') as f_dst:
                f_dst.write(f"# Polyhedral Distortion Index (Baur D) for {target_tm}-{ligand} Polyhedra\n")
                f_dst.write(f"# Formula: D = (1/n) * sum(|d_i - d_mean| / d_mean), Cutoff = {cutoff_r:.2f} A\n")
                f_dst.write(header_line)
                for a_idx in range(atom_count):
                    row_str = f"  {target_tm}_{a_idx+1:<10d}"
                    for ph_idx in range(len(all_phases)):
                        d_list = distortion_matrix[ph_idx]
                        row_str += f"{d_list[a_idx]:<18.6f}" if a_idx < len(d_list) else f"{'-':<18s}"
                    f_dst.write(row_str + "\n")
                
                avg_row_str = f"  {'[Average]':<14s}"
                for ph_idx in range(len(all_phases)):
                    d_list = distortion_matrix[ph_idx]
                    avg_row_str += f"{np.mean(d_list):<18.6f}" if d_list else f"{'-':<18s}"
                f_dst.write("-" * len(header_line) + "\n")
                f_dst.write(avg_row_str + "\n")
            print(f"[√] 3. 多面体畸变分析大表已生成: {dist_file.resolve()}")

            # 7.2 生成多面体体积大表 POLYHEDRAL_VOLUME.dat
            vol_file = master_path / "POLYHEDRAL_VOLUME.dat"
            with open(vol_file, 'w', encoding='utf-8') as f_vol:
                f_vol.write(f"# Polyhedral Volume Evolution (Unit: A^3) for {target_tm}-{ligand} Polyhedra\n")
                f_vol.write(f"# Algorithm: 3D Convex Hull of Ligand Shell, Cutoff = {cutoff_r:.2f} A\n")
                f_vol.write(header_line)
                for a_idx in range(atom_count):
                    row_str = f"  {target_tm}_{a_idx+1:<10d}"
                    for ph_idx in range(len(all_phases)):
                        v_list = volume_matrix[ph_idx]
                        row_str += f"{v_list[a_idx]:<18.4f}" if a_idx < len(v_list) else f"{'-':<18s}"
                    f_vol.write(row_str + "\n")
                
                avg_vol_str = f"  {'[Average]':<14s}"
                for ph_idx in range(len(all_phases)):
                    v_list = volume_matrix[ph_idx]
                    avg_vol_str += f"{np.mean(v_list):<18.4f}" if v_list else f"{'-':<18s}"
                f_vol.write("-" * len(header_line) + "\n")
                f_vol.write(avg_vol_str + "\n")
            print(f"[√] 4. 多面体体积分析大表已生成: {vol_file.resolve()}")
        else:
            print(f"[-] 提示: 未能在结构中检测到有效的 {target_tm}-{ligand} 配位多面体。")

    # 8. 终端控制台打印
    header = f" {'扣除数 (del)':^12} | {'单胞体积 V (Å³)':^16} | {'基态能量 TOTEN (eV)':^22} | {'相邻台阶电压 (V)':^18} | {'累计平均电压 (V)':^18} |"
    sep_len = len(header)
    print("\n" + "=" * sep_len)
    print(f" 🔋 Theoretical Open-Circuit Voltage & Volume Evolution (vs {working_ion}/{working_ion}+)")
    print("=" * sep_len)
    print(header)
    print("-" * sep_len)

    for idx, r in enumerate(results):
        ph_cell = all_phases[idx]['cell']
        v_step_display = f"{r['step_voltage']:.4f} V" if idx > 0 else "Base Phase"
        v_cum_display  = f"{r['cum_voltage']:.4f} V" if idx > 0 else "-"
        print(f" {r['del']:^12d} | {ph_cell['volume']:^16.4f} | {r['toten']:^22.6f} | {v_step_display:^18} | {v_cum_display:^18} |")

    print("=" * sep_len + "\n")
    return 0
