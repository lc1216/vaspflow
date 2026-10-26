# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
import numpy as np
from pathlib import Path
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, get_kspacing_from_kpoints, smart_modify_incar
from .pdos_common import read_poscar_geometry, check_hubbard_species_consistency
from ui import TaskSubmitter
from .batch import is_batch_args

MAG_THRESHOLD = 0.05

def get_inherited_algo():
    algo_val = "Normal"
    incar_path = Path("INCAR")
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

def get_cell_params(cell):
    a = np.linalg.norm(cell[0])
    b = np.linalg.norm(cell[1])
    c = np.linalg.norm(cell[2])
    def angle(v1, v2):
        cos_t = np.dot(v1, v2) / (np.linalg.norm(v1) * np.linalg.norm(v2))
        return np.degrees(np.arccos(np.clip(cos_t, -1.0, 1.0)))
    alpha, beta, gamma = angle(cell[1], cell[2]), angle(cell[0], cell[2]), angle(cell[0], cell[1])
    return a, b, c, alpha, beta, gamma

def read_poscar_geom(filename="POSCAR"):
    """读晶胞、逐原子元素符号与**分数坐标**（几何解析走共享内核）。

    返回 (cell, atom_symbols, frac_coords)。分数坐标由共享内核给出的笛卡尔坐标反解而来：
    旧实现在 Cartesian 分支里除以 cell 时把 scale 也除了一次，scale != 1 时坐标会整体
    差一个因子；这里一并修正。
    """
    if not Path(filename).exists():
        print(f"[-] 错误: 未找到 {filename} 文件！"); sys.exit(1)
    cell, elements, counts, cart = read_poscar_geometry(filename)
    if cell is None:
        print(f"[-] 错误: {filename} 解析失败（几何头异常）！"); sys.exit(1)
    atom_symbols = []
    for el, count in zip(elements, counts): atom_symbols.extend([el]*count)
    coords = np.dot(cart, np.linalg.inv(cell))
    return cell, atom_symbols, coords

def read_incar_mag(filename="INCAR", num_atoms=0):
    if not os.path.exists(filename): return None
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f: lines = f.readlines()
    clean_lines = [line.split('#')[0].split('!')[0].strip() for line in lines]
    text = " ".join(clean_lines).upper()
    match = re.search(r'MAGMOM\s*=\s*([0-9\.\-\*\s]+)', text)
    if not match: return None
    magmoms = []
    for token in match.group(1).strip().split():
        if '*' in token:
            try:
                count, val = token.split('*')
                magmoms.extend([float(val)] * int(count))
            except Exception: pass
        else:
            try: magmoms.append(float(token))
            except Exception: pass
    if not magmoms: return None
    mag_array = np.zeros((num_atoms, 3))
    if len(magmoms) >= 3 * num_atoms:
        for i in range(min(num_atoms, len(magmoms)//3)): mag_array[i] = magmoms[3*i:3*i+3]
    else:
        for i in range(min(num_atoms, len(magmoms))): mag_array[i, 0] = magmoms[i]
    return mag_array

def extract_outcar_mag(filename="OUTCAR", num_atoms=0):
    if not os.path.exists(filename): return None
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f: lines = f.readlines()
    history = []
    current_step_mag = np.zeros((num_atoms, 3))
    current_axis = None; in_mag_block = False; dash_count = 0; has_data = False
    
    for line in lines:
        line_lower = line.lower()
        if re.search(r'magnetization\s*\(\s*x\s*\,\s*y\s*\,\s*z\s*\)', line_lower):
            if has_data and current_axis is not None: history.append(current_step_mag.copy())
            current_axis = "xyz"; in_mag_block = True; dash_count = 0; current_step_mag = np.zeros((num_atoms, 3)); has_data = False; continue
        elif re.search(r'magnetization\s*\(\s*x\s*\)', line_lower):
            if (current_axis in [2, "xyz"]) or (current_axis == 0 and has_data):
                history.append(current_step_mag.copy()); current_step_mag = np.zeros((num_atoms, 3))
            current_axis = 0; in_mag_block = True; dash_count = 0; has_data = False; continue
        elif re.search(r'magnetization\s*\(\s*y\s*\)', line_lower):
            current_axis = 1; in_mag_block = True; dash_count = 0; has_data = False; continue
        elif re.search(r'magnetization\s*\(\s*z\s*\)', line_lower):
            current_axis = 2; in_mag_block = True; dash_count = 0; has_data = False; continue
            
        if in_mag_block:
            if "---" in line:
                dash_count += 1
                if dash_count == 2: in_mag_block = False
            else:
                parts = line.split()
                if len(parts) >= 2 and parts[0].isdigit():
                    idx = int(parts[0]) - 1
                    if idx < num_atoms:
                        has_data = True
                        if current_axis == "xyz":
                            current_step_mag[idx, 0] = float(parts[1])
                            current_step_mag[idx, 1] = float(parts[2])
                            current_step_mag[idx, 2] = float(parts[3])
                        else:
                            current_step_mag[idx, current_axis] = float(parts[-1])
    if has_data: history.append(current_step_mag.copy())
    return history if history else None

def write_vesta_final(filename, cell, symbols, coords, mag_vectors):
    if mag_vectors is None: return
    a, b, c, alpha, beta, gamma = get_cell_params(cell)
    with open(filename, 'w') as f:
        f.write("#VESTA_FORMAT_VERSION 3.5.4\n\nCRYSTAL\n\nTITLE\ncreated_by_VASPFLOW\n\n")
        f.write("GROUP\n1 1 P 1\nSYMOP\n 0.000000  0.000000  0.000000  1  0  0   0  1  0   0  0  1   1\n -1.0 -1.0 -1.0  0 0 0  0 0 0  0 0 0\nTRANM 0\n 0.000000  0.000000  0.000000  1  0  0   0  1  0   0  0  1\n")
        f.write("LTRANSL\n -1\n 0.000000  0.000000  0.000000  0.000000  0.000000  0.000000\nLORIENT\n -1   0   0   0   0\n")
        f.write(" 1.000000  0.000000  0.000000  1.000000  0.000000  0.000000\n 0.000000  0.000000  1.000000  0.000000  0.000000  1.000000\n")
        f.write("LMATRIX\n 1.000000  0.000000  0.000000  0.000000\n 0.000000  1.000000  0.000000  0.000000\n 0.000000  0.000000  1.000000  0.000000\n 0.000000  0.000000  0.000000  1.000000\n 0.000000  0.000000  0.000000\nCELLP\n")
        f.write(f"  {a:.6f}   {b:.6f}   {c:.6f}   {alpha:.6f}   {beta:.6f}  {gamma:.6f}\n  0.000000   0.000000   0.000000   0.000000   0.000000   0.000000\nSTRUC\n")
        for i, (sym, coord) in enumerate(zip(symbols, coords)):
            clean_sym = re.sub(r'[^A-Za-z]', '', sym)
            f.write(f"  {i+1} {clean_sym}      {clean_sym}{i+1:03d}  1.0000   {coord[0]:.6f}   {coord[1]:.6f}   {coord[2]:.6f}    1a       1\n                            0.000000   0.000000   0.000000  0.00\n")
        f.write("  0 0 0 0 0 0 0\n")
        valid_vects = [ (i+1, mag) for i, mag in enumerate(mag_vectors) if np.linalg.norm(mag) > MAG_THRESHOLD ]
        if valid_vects:
            f.write("VECTR\n")
            for vect_idx, (atom_id, mag) in enumerate(valid_vects, 1):
                mag_scaled = mag * 0.8
                f.write(f"   {vect_idx}    {mag_scaled[0]:.5f}    {mag_scaled[1]:.5f}    {mag_scaled[2]:.5f} 0\n    {atom_id}   0    0    0    0\n 0 0 0 0 0\n")
            f.write(" 0 0 0 0 0\nVECTT\n")
            for vect_idx, (atom_id, mag) in enumerate(valid_vects, 1):
                if abs(mag[2]) > 1e-3: is_pos = mag[2] > 0
                elif abs(mag[0]) > 1e-3: is_pos = mag[0] > 0
                else: is_pos = mag[1] > 0
                r, g, b_color = (255, 0, 0) if is_pos else (0, 0, 255)
                f.write(f"   {vect_idx}  0.500 {r:3d} {g:3d} {b_color:3d} 1\n")
            f.write(" 0 0 0 0 0\n")
        f.write("\nSTYLE\nDISPF 37753794\nMODEL   0  1  0\nSURFS   0  1  1\nSECTS  32  1\nFORMS   0  1\nATOMS   0  0  1\nBONDS   1\nPOLYS   1\nVECTS 1.0\n")

def write_mcif(filename, cell, symbols, coords, mag_vectors):
    if mag_vectors is None: return
    a, b, c, alpha, beta, gamma = get_cell_params(cell)
    inv_cell = np.linalg.inv(cell)
    with open(filename, 'w') as f:
        f.write(f"data_magnetic_structure\n\n_cell_length_a       {a:.6f}\n_cell_length_b       {b:.6f}\n_cell_length_c       {c:.6f}\n_cell_angle_alpha    {alpha:.6f}\n_cell_angle_beta     {beta:.6f}\n_cell_angle_gamma    {gamma:.6f}\n\n_symmetry_space_group_name_H-M   'P 1'\n_symmetry_Int_Tables_number      1\n\nloop_\n_atom_site_label\n_atom_site_type_symbol\n_atom_site_fract_x\n_atom_site_fract_y\n_atom_site_fract_z\n")
        for i, (sym, coord) in enumerate(zip(symbols, coords)):
            clean_sym = re.sub(r'[^A-Za-z]', '', sym)
            f.write(f"{clean_sym}{i+1:<4} {clean_sym:<3} {coord[0]:.6f} {coord[1]:.6f} {coord[2]:.6f}\n")
        f.write("\nloop_\n_atom_site_moment_label\n_atom_site_moment_crystalaxis_x\n_atom_site_moment_crystalaxis_y\n_atom_site_moment_crystalaxis_z\n")
        for i, (sym, mag) in enumerate(zip(symbols, mag_vectors)):
            if np.linalg.norm(mag) > MAG_THRESHOLD:
                clean_sym = re.sub(r'[^A-Za-z]', '', sym); mag_frac = np.dot(mag, inv_cell)
                f.write(f"{clean_sym}{i+1:<4} {clean_sym:<3} {mag_frac[0]:.6f} {mag_frac[1]:.6f} {mag_frac[2]:.6f}\n")

def write_mag_steps(filename, history):
    if not history: return
    with open(filename, 'w') as f:
        for step_idx, step_mag in enumerate(history):
            f.write(f"Step {step_idx + 1}:\n")
            for atom_idx, mag in enumerate(step_mag): f.write(f"  Atom {atom_idx + 1:4d}: {mag[0]:8.4f} {mag[1]:8.4f} {mag[2]:8.4f}\n")
            f.write("-" * 40 + "\n")

def run_mag_workflow(args):
    target_dir = args[0] if len(args) > 0 else 'mag'
    print(f"=== [VASPFLOW MODE: MAG] 建立磁矩三维空间矢量分析子目录: {target_dir} ===")
    tp = Path(target_dir); tp.mkdir(exist_ok=True)
    
    output_vesta_incar = tp / "VESTA_INCAR_mag.vesta"; output_vesta_outcar = tp / "VESTA_OUTCAR_mag.vesta"
    output_mcif_incar = tp / "INCAR_mag.mcif"; output_mcif_outcar = tp / "OUTCAR_mag.mcif"
    mag_steps_file = tp / "OUTCAR_mag_steps.txt"
    
    if not Path("POSCAR").exists(): print("[-] VASPFLOW 错误: 当前执行目录下缺失 POSCAR 拓扑引导结构！"); sys.exit(1)
    cell, symbols, coords = read_poscar_geom("POSCAR"); num_atoms = len(symbols)
    
    print("[*] 正在扫描 INCAR 初始磁性设定 (MAGMOM)...")
    incar_mags = read_incar_mag("INCAR", num_atoms)
    if incar_mags is not None:
        write_vesta_final(output_vesta_incar, cell, symbols, coords, incar_mags)
        write_mcif(output_mcif_incar, cell, symbols, coords, incar_mags)
        print(f"  [+] 成功导出初始状态资产至: ./{target_dir}/")
    else:
        print("  [-] 提示: 当前目录未检测到有效 MAGMOM 初始标签。")

    if not Path("OUTCAR").exists():
        print("  [-] 错误: 当前目录缺失 OUTCAR 文件！"); print(f"\n[√] 🎉 磁性矢量造样结束。"); return

    print("[*] 正在流式追踪 OUTCAR 实际收敛原子磁矩分分量...")
    outcar_history = extract_outcar_mag("OUTCAR", num_atoms)
    if outcar_history is not None:
        write_mag_steps(mag_steps_file, outcar_history)
        write_vesta_final(output_vesta_outcar, cell, symbols, coords, outcar_history[-1])
        write_mcif(output_mcif_outcar, cell, symbols, coords, outcar_history[-1])
        print(f"  [+] 成功导出最终自洽/迭代磁性资产至: ./{target_dir}/")
    else:
        print("  [-] 提示: OUTCAR 存在但未能提取到分原子磁矩大表。\n      👉 请检查当前计算是否已完成，且 INCAR 内已同时开启 ISPIN=2 与 LORBIT=11。")
    print(f"\n[√] 🎉 磁性三维矢量造样域执行完毕！全量数据已妥善存留至 ./{target_dir} 目录下。")

def run_chgspin(args=None):
    """🚀 VASPFLOW CHGSPIN: 流式提取纯自旋密度

    子模式: `python vaspflow.py chgspin batch`
      —— 以当前目录为容器（如 defect/），批量提取并归集 CHGCARspin。
    """
    if is_batch_args(args):
        from .batch import run_chgspin_batch
        run_chgspin_batch((args or [])[1:])
        return
    if not Path("CHGCAR").exists(): print("[-] 错误: 未找到 CHGCAR 文件！"); sys.exit(1)
    print("=== [VASPFLOW MODE: CHGSPIN] 流式提取纯自旋密度 ===")
    grid_pattern = re.compile(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s*$')
    try:
        with open("CHGCAR", 'r') as f_in:
            lines = f_in.readlines()

        # 1. 先走完 POSCAR 格式的几何头，精确定位"电荷密度格点行"。
        #    旧实现从第 1 行就开始匹配"恰好 3 个整数"：当体系正好有 3 个元素时，
        #    几何头的原子计数行（如 "8 16 24"）会最先命中，随后第二次扫描永远
        #    找不到同规格行 -> 误报"未开启 ISPIN=2"，并留下截断的 CHGCARspin。
        if len(lines) < 8:
            print("[-] 错误: CHGCAR 文件不完整！"); return
        counts_idx = 6 if (lines[5].split() and lines[5].split()[0].isalpha()) else 5
        try:
            total_atoms = sum(int(x) for x in lines[counts_idx].split())
        except ValueError:
            print("[-] 错误: CHGCAR 几何头解析失败（原子计数行异常）！"); return

        cursor = counts_idx + 1
        if cursor < len(lines) and lines[cursor].strip().lower().startswith('s'):
            cursor += 1        # Selective dynamics
        cursor += 1            # 坐标类型行 (Direct / Cartesian)
        cursor += total_atoms  # 原子坐标块
        while cursor < len(lines) and not lines[cursor].strip():
            cursor += 1        # 跳到电荷密度格点行

        if cursor >= len(lines) or not grid_pattern.match(lines[cursor]):
            print("[-] 错误: 未能在 CHGCAR 中定位电荷密度格点行！"); return
        grid_nums = grid_pattern.match(lines[cursor]).groups()

        # 2. 在格点行之后寻找"自旋密度区块"的同规格格点行
        spin_grid_idx = None
        for i in range(cursor + 1, len(lines)):
            m = grid_pattern.match(lines[i])
            if m and m.groups() == grid_nums:
                spin_grid_idx = i
                break
        if spin_grid_idx is None:
            print("[-] 错误：未找到自旋格点区块，请确认计算开启了 ISPIN=2。"); return

        # 3. 确认找到自旋区块后才落盘，避免失败时留下截断的 CHGCARspin
        with open("CHGCARspin", 'w') as f_out:
            f_out.writelines(lines[:cursor + 1])
            f_out.writelines(lines[spin_grid_idx + 1:])
        print("[√] 纯自旋密度成功保存至: CHGCARspin")
    except Exception as e: print(f"[-] 异常错误: {e}")

def run_post_workflow(task, args):
    """🚀 VASPFLOW 电子结构分析环境组装并全自动派发 sbatch 计算 (专职支持 elf)

    子模式: `python vaspflow.py elf batch`
      —— 以当前目录为容器（如 defect/），批量提交并归集 ELFCAR。
    返回提交成功的 Job ID（批量的并发部署阶段依赖该返回值）。
    """
    if is_batch_args(args):
        from .batch import run_elf_batch
        run_elf_batch(args[1:])
        return None
    target_dir = args[0] if len(args) > 0 else task
    tp = Path(target_dir)
    tp.mkdir(exist_ok=True)

    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)

    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")

    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {
        "LWAVE": ".FALSE.",
        "LCHARG": ".FALSE.",
        "ALGO": inherited_algo,
        "ICHARG": "11",
        "LELF": ".TRUE.",
        # 不再写 NPAR=1。实测（同一结构、同一其余设置）写着 NPAR=1 的那次作业
        # 起不来，注释掉后正常产出 ELFCAR；母版里若残留 NPAR，用 to_disable 打掉。
    }

    if grid:
        targets.update(grid)

    incar_target = tp / "INCAR"
    if not incar_target.exists():
        print("  [-] 提示: 未找到 INCAR，已创建空白 INCAR 供后续写入显式参数。")
        incar_target.touch()
    smart_modify_incar(incar_target, targets,
                       ["NSW", "ISIF", "IBRION", "EDIFFG", "NPAR"])
    print(f"[√] {task.upper()} 静态计算环境配置就绪（已同步继承母版 ALGO = {inherited_algo}）。")

    # 提交前拦掉"INCAR 的 DFT+U 数组与结构元素数不一致"这一类硬错误：
    # 这类错误要等集群上跑起来才暴露，报错信息还离根因很远（LDAU 读入失败甚至
    # 运行期正交化失败），非常浪费机时。
    errors, warnings = check_hubbard_species_consistency(tp / "POSCAR", incar_target)
    for w in warnings:
        print(f"  [!] {w}")
    if errors:
        print("  [-] 错误: INCAR 的 DFT+U 数组与结构不一致，已中止提交（否则 VASP 读输入即失败）：")
        for msg in errors:
            print(f"        • {msg}")
        print("        修法: 让 LDAUL/LDAUU/LDAUJ 的项数等于元素数，顺序与 POTCAR 一致；"
              "不加 U 的元素写 -1。")
        return None

    # 统一使用 TaskSubmitter 派发任务（返回 Job ID 供批量部署阶段收集）
    return TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc=f"ESC {task.upper()}")

def run_cdd_workflow(args):
    target_dir = args[0] if len(args) > 0 else 'cdd'
    print(f"=== [VASPFLOW MODE: CDD] 建立差分电荷密度子目录 ===")
    tp = Path(target_dir); tp.mkdir(exist_ok=True)
    for f in ["INCAR", "vasp_slurm.sh", "WAVECAR", "CHGCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0: shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists(): shutil.copy2("POSCAR", tp / "POSCAR")
    subprocess.run(['vaspkit'], cwd=tp, input="103\n", text=True, capture_output=True)
    orig_ks = get_kspacing_from_kpoints("KPOINTS"); default_ks = orig_ks if orig_ks else "0.04"
    ks_input = input(f"  [?] 请输入自定义 K-Spacing (默认 {default_ks}): ").strip() or default_ks
    if ks_input in ["0", "0.0"]:
        subprocess.run(['vaspkit'], cwd=tp, input="102\n1\n1 1 1\n", text=True, capture_output=True)
    else:
        subprocess.run(['vaspkit'], cwd=tp, input=f"102\n2\n{ks_input}\n", text=True, capture_output=True)

    inherited_algo = get_inherited_algo()
    overrides = {'LWAVE': ".TRUE.", 'LCHARG': ".TRUE.", 'NSW': 0, 'IBRION': -1, 'ALGO': inherited_algo}

    grid = get_fft_grid_from_outcar(".")
    if grid: overrides.update(grid)
    smart_modify_incar(tp / "INCAR", overrides, to_disable=["ISIF", "EDIFFG"])
    print(f"[√] CDD 执行空间准备就绪（已同步继承母版 ALGO = {inherited_algo}）。")

    # 统一使用 TaskSubmitter 派发任务
    TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="ESC CDD")