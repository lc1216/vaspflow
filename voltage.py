# -*- coding: utf-8 -*-
import os
import sys
import re
import math
import numpy as np
from pathlib import Path

DEFAULT_BULK_ENERGIES = {
    'Li': -1.90,
    'Na': -1.31,
    'K':  -1.02,
    'Mg': -1.52,
    'Zn': -1.25,
    'Al': -3.67,
    'Ca': -1.97
}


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
        # 读取 3 个晶格基矢
        v1 = np.array([float(x) for x in lines[2].split()[:3]]) * scale
        v2 = np.array([float(x) for x in lines[3].split()[:3]]) * scale
        v3 = np.array([float(x) for x in lines[4].split()[:3]]) * scale

        # 晶格边长 a, b, c
        a = np.linalg.norm(v1)
        b = np.linalg.norm(v2)
        c = np.linalg.norm(v3)

        # 晶格夹角 alpha (b 与 c), beta (a 与 c), gamma (a 与 b)
        def calc_angle(u, v):
            cos_val = np.dot(u, v) / (np.linalg.norm(u) * np.linalg.norm(v))
            cos_val = np.clip(cos_val, -1.0, 1.0)
            return math.degrees(math.acos(cos_val))

        alpha = calc_angle(v2, v3)
        beta  = calc_angle(v1, v3)
        gamma = calc_angle(v1, v2)

        # 单胞体积 V = |v1 · (v2 × v3)|
        volume = abs(np.dot(v1, np.cross(v2, v3)))

        return {
            'a': a, 'b': b, 'c': c,
            'alpha': alpha, 'beta': beta, 'gamma': gamma,
            'volume': volume
        }
    except Exception:
        return None


def _parse_phase_dir(d_path: Path):
    """
    解析子目录名称，提取元素、剩余数及扣除数：
    优先匹配如 Na14_del2 结构，次级兼容纯数字或纯名称
    """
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


def run_voltage_calc(args=None):
    """📊 VASPFLOW VOLTAGE: 纯后处理单胞形变与开路电压计算中心"""
    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "defect"
    master_path = base_dir / target_folder

    print("\n" + "=" * 90)
    print(f" 🔋 VASPFLOW VOLTAGE: 脱嵌开路电压与晶格参数后处理分析中心 ➡️ [ 目标域: ./{target_folder}/ ]")
    print("=" * 90)

    if not master_path.exists() or not master_path.is_dir():
        print(f"[-] 错误: 未定位到分析目录 '{target_folder}'！请确认该目录是否存在。")
        return

    # -------------------------------------------------------------
    # 1. 扫描子目录中的合规脱嵌相文件夹
    # -------------------------------------------------------------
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
        print(f"[-] 错误: 在 ./{target_folder}/ 下未检索到符合命名规则的脱嵌相子目录 (如 Na15_del1, Na14_del2 等)！")
        return

    elem_list = sorted(list(detected_elements))
    working_ion = elem_list[0]
    if len(elem_list) > 1:
        print(f"[*] 侦测到多种候选工作离子: {', '.join(elem_list)}")
        user_ion = input(f"  [?] 请选择用于求解电压的工作离子 [默认: {working_ion}]: ").strip()
        if user_ion in elem_list:
            working_ion = user_ion

    filtered_phases = [p for p in candidate_phases if p['elem'].lower() == working_ion.lower()]

    # -------------------------------------------------------------
    # 2. 读取同级目录的未扣除初始母相 (del = 0)
    # -------------------------------------------------------------
    parent_contcar = base_dir / "CONTCAR"
    parent_outcar  = base_dir / "OUTCAR"
    all_phases = []

    if parent_contcar.exists() and parent_outcar.exists() and parent_contcar.stat().st_size > 0 and parent_outcar.stat().st_size > 0:
        parent_toten = _extract_last_toten_from_outcar(parent_outcar)
        parent_cell = _parse_lattice_from_contcar(parent_contcar)
        if parent_toten is not None and parent_cell is not None:
            all_phases.append({
                'name': f"{working_ion}_Initial(del0)",
                'del': 0,
                'toten': parent_toten,
                'cell': parent_cell
            })
            print(f"[√] 成功捕获母目录未扣除母相 (del=0): TOTEN = {parent_toten:.6f} eV | 体积 = {parent_cell['volume']:.3f} Å³")
        else:
            print("[-] 提示: 母目录下 CONTCAR 或 OUTCAR 数据尚未完整收敛，跳过母相。")
    else:
        print("[-] 提示: 当前同级目录下未找到完整的 CONTCAR/OUTCAR，将仅计算子目录间的差分阶梯。")

    # -------------------------------------------------------------
    # 3. 逐个检查并提取各脱嵌子相的晶格与能量（缺失则静默跳过）
    # -------------------------------------------------------------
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
            'cell': cell
        })
        print(f"  [+] 成功解析 【{p['name']:<18s}】: del={del_val:2d} | TOTEN = {toten:.6f} eV | 体积 = {cell['volume']:.3f} Å³")

    if len(all_phases) < 2:
        print("\n[-] 提示: 经过筛选后，已收敛的有效相数量不足 2 个，无法构筑物理演化曲线。")
        print("    👉 请等待至少 2 个任务计算完成后再次执行。")
        return

    # 严格按照扣除原子数 del 升序排序
    all_phases.sort(key=lambda x: x['del'])

    # -------------------------------------------------------------
    # 4. 生成单胞参数演化文件 (LATTICE_PARAMETERS.dat)
    # -------------------------------------------------------------
    lattice_file = master_path / "LATTICE_PARAMETERS.dat"
    with open(lattice_file, 'w', encoding='utf-8') as f_lat:
        f_lat.write(f"# VASPFLOW Lattice Parameter Evolution during De-intercalation of {working_ion}\n")
        f_lat.write(f"# {'del_atoms':<10s} {'a(A)':<12s} {'b(A)':<12s} {'c(A)':<12s} {'alpha(deg)':<12s} {'beta(deg)':<12s} {'gamma(deg)':<12s} {'Volume(A^3)':<14s} {'Phase_Name'}\n")
        for ph in all_phases:
            c = ph['cell']
            f_lat.write(f"  {ph['del']:<10d} {c['a']:<12.6f} {c['b']:<12.6f} {c['c']:<12.6f} {c['alpha']:<12.4f} {c['beta']:<12.4f} {c['gamma']:<12.4f} {c['volume']:<14.4f} {ph['name']}\n")

    print(f"\n[√] 1. 单胞参数文件已生成: {lattice_file.resolve()}")

    # -------------------------------------------------------------
    # 5. 交互设定工作金属单质化学势
    # -------------------------------------------------------------
    def_mu = DEFAULT_BULK_ENERGIES.get(working_ion, -1.31)
    print("-" * 90)
    mu_input = input(f"[?] 请输入金属单质 {working_ion} 的单个原子化学势 E({working_ion}_bulk) [单位 eV, 回车默认: {def_mu} eV]: ").strip()
    mu_metal = float(mu_input) if mu_input else def_mu
    print(f"  [√] 选定单质参考化学势: E({working_ion}_bulk) = {mu_metal:.4f} eV/atom")

    # -------------------------------------------------------------
    # 6. 计算理论开路电压并输出 VOLTAGE_PROFILE.dat
    # -------------------------------------------------------------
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
            # 脱嵌反应能量变化: E(脱去后) + delta_x * E(Na_bulk) - E(脱去前)
            # 正极工作电压取正值: (E_products - E_reactants) / delta_x
            delta_e = curr_p['toten'] + delta_x * mu_metal - prev_p['toten']
            step_v = delta_e / delta_x
        else:
            step_v = 0.0

        # 相对最开始初始态的累计平均电压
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

    # -------------------------------------------------------------
    # 7. 终端规范表格打印
    # -------------------------------------------------------------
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