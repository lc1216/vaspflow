# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
import numpy as np
from pathlib import Path
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, get_kspacing_from_kpoints, smart_modify_incar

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
    if not Path(filename).exists():
        print(f"[-] 错误: 未找到 {filename} 文件！"); sys.exit(1)
    with open(filename, 'r', encoding='utf-8', errors='ignore') as f: lines = f.readlines()
    scale = float(lines[1].strip())
    cell = np.array([[float(x) for x in line.split()] for line in lines[2:5]]) * scale
    line5 = lines[5].split()
    if line5[0].isalpha():
        elements = line5
        counts = [int(x) for x in lines[6].split()]
        start_idx = 7
    else:
        counts = [int(x) for x in line5]; elements = ["X"] * len(counts); start_idx = 6
    if lines[start_idx].strip().lower().startswith('s'): start_idx += 1
    coord_type = lines[start_idx].strip().lower(); start_idx += 1
    coords = np.array([[float(x) for x in line.split()[:3]] for line in lines[start_idx:start_idx+sum(counts)]])
    if coord_type.startswith('c') or coord_type.startswith('k'): coords = np.dot(coords, np.linalg.inv(cell))
    atom_symbols = []
    for el, count in zip(elements, counts): atom_symbols.extend([el]*count)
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

def run_chgspin():
    if not Path("CHGCAR").exists(): print("[-] 错误: 未找到 CHGCAR 文件！"); sys.exit(1)
    print("=== [VASPFLOW MODE: CHGSPIN] 流式提取纯自旋密度 ===")
    grid_pattern = re.compile(r'^\s*(\d+)\s+(\d+)\s+(\d+)\s*$'); grid_nums = None
    try:
        with open("CHGCAR", 'r') as f_in, open("CHGCARspin", 'w') as f_out:
            for line in f_in:
                f_out.write(line); match = grid_pattern.match(line)
                if match: grid_nums = match.groups(); break
            if not grid_nums: return
            found_spin = False
            for line in f_in:
                match = grid_pattern.match(line)
                if match and match.groups() == grid_nums: found_spin = True; break
            if not found_spin: print("[-] 错误：未找到自旋格点区块，请确认计算开启了 ISPIN=2。"); return
            for line in f_in: f_out.write(line)
        print("[√] 纯自旋密度成功保存至: CHGCARspin")
    except Exception as e: print(f"[-] 异常错误: {e}")

def parse_parchg_bands(st, bt):
    if not Path("EIGENVAL").exists(): return None
    with open("EIGENVAL", 'r') as f: lines = f.readlines()
    nb = int(lines[5].split()[2]); ab = []
    for i in range(nb):
        d = lines[8 + i].split(); ab.append({'e': float(d[1]), 'o': float(d[3]), 's': 'u'})
        if len(d) > 4: ab.append({'e': float(d[2]), 'o': float(d[4]), 's': 'd'})
    ab.sort(key=lambda x: x['e']); fl = [b for b in ab if st == 't' or b['s'] == st]; t = None
    if bt == 'vbm':
        for b in reversed(fl):
            if b['o'] > 0.5: t = b; break
    elif bt == 'cbm':
        for b in fl:
            if b['o'] <= 0.5: t = b; break
    if not t: return None
    te, idx = t['e'], ab.index(t)
    le = ab[idx-1]['e'] if idx > 0 else te - 0.1
    ue = ab[idx+1]['e'] if idx < len(ab)-1 else te + 0.1
    return {'bounds': ((te + le) / 2, (te + ue) / 2)}

def run_post_workflow(task, args):
    """🚀 VASPFLOW 电子结构分析环境组装并全自动派发 sbatch 计算"""
    if task == 'parchg' and len(args) > 0 and args[0].lower() == 'batch':
        run_batch_parchg_workflow()
        return

    target_dir = args[0] if len(args) > 0 and task in ['elf','dos'] else (args[2] if len(args) > 2 else f"parchg_{args[0]}_{args[1]}" if task=='parchg' else task)
    ex_data = parse_parchg_bands(args[0].lower(), args[1].lower()) if task == 'parchg' else None
    if task == 'parchg' and not ex_data: print("[-] 错误：无法解析能带区间。"); sys.exit(1)
    tp = Path(target_dir); tp.mkdir(exist_ok=True)
    
    for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
        if Path(f).exists() and Path(f).stat().st_size > 0:
            shutil.copy2(f, tp / f)
            
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", tp / "POSCAR")
    elif Path("POSCAR").exists() and Path("POSCAR").stat().st_size > 0:
        shutil.copy2("POSCAR", tp / "POSCAR")
        
    grid = get_fft_grid_from_outcar(".")
    inherited_algo = get_inherited_algo()
    targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo}
    
    if grid: targets.update(grid)
    if task == 'dos':
        subprocess.run(['vaspkit'], cwd=tp, input="03\n302\n", text=True, capture_output=True)
        if (tp / "KPATH.in").exists(): shutil.move(tp / "KPATH.in", tp / "KPOINTS")
    if task == 'elf': targets.update({"ICHARG": "11", "LELF": ".TRUE."})
    elif task == 'dos': targets.update({"ICHARG": "11", 'LORBIT': 11, 'NEDOS': 2001})
    elif task == 'parchg': targets.update({"ICHARG": "10"})
    smart_modify_incar(tp / "INCAR", targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
    if task == 'parchg':
        eb = ex_data['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")
            
    print(f"[√] {task.upper()} 静态计算环境配置就绪（已同步继承母版 ALGO = {inherited_algo}）。")

    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败，请进入目录手动检查: {submit_res.stderr.strip()}")
    else:
        print(f"  [-] 提示: 未检测到 vasp_slurm.sh 脚本，跳过自动提交。")

def safe_fast_pack_parchg(master_dir, collected_files, log=None):
    tar_path = master_dir / "PARCHG_all_orbitals.tar.gz"
    filenames = [cf.name for cf in collected_files]
    total_size_mb = sum(cf.stat().st_size for cf in collected_files) / (1024 * 1024)
    msg = f"[*] 待归档数据总体积: {total_size_mb:.2f} MB\n"
    if log: log.write(msg); log.flush()
    else: print(f"  {msg.strip()}")

    has_pigz = shutil.which("pigz") is not None
    try:
        if has_pigz:
            msg = "[*] 检测到系统级并行压缩引擎 [pigz]，正在启动全速多核压缩...\n"
            if log: log.write(msg); log.flush()
            else: print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-I", "pigz", "-cf", str(tar_path.name)] + filenames
        else:
            msg = "[*] 正在调用系统优化级原生 tar 管道进行压缩...\n"
            if log: log.write(msg); log.flush()
            else: print(f"  {msg.strip()}")
            tar_cmd = ["tar", "-czf", str(tar_path.name)] + filenames

        res = subprocess.run(tar_cmd, cwd=master_dir, capture_output=True, text=True)
        if res.returncode != 0:
            raise RuntimeError(f"系统 tar 命令执行失败: {res.stderr.strip()}")
            
        msg = f"[√] 压缩归档圆满完成: {tar_path.name}\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        return True
    except Exception as e:
        msg = f"[-] 提示: 调用系统压缩工具异常 ({e})，自动降级为非压缩纯归档模式...\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        plain_tar = master_dir / "PARCHG_all_orbitals.tar"
        fallback_cmd = ["tar", "-cf", str(plain_tar.name)] + filenames
        subprocess.run(fallback_cmd, cwd=master_dir, check=True)
        msg = f"[√] 快速纯归档打包完成: {plain_tar.name}\n"
        if log: log.write(msg); log.flush()
        else: print(f"  {msg.strip()}")
        return True

def _daemon_parchg_listener(master_dir, targets, job_records, log_file_path):
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'='*75}\n")
        log.write(f"⏱️  [PARCHG 后台守护进程已就绪] PID: {os.getpid()}\n")
        log.write(f"    监听目标任务清单: {', '.join([f'{name} (Job {jid})' for name, _, jid in job_records])}\n")
        log.write(f"{'='*75}\n")
        log.flush()

        while job_records:
            time.sleep(15)
            active_jobs = []
            for sub_name, tp, jid in job_records:
                sq = subprocess.run(["squeue", "-j", str(jid)], capture_output=True, text=True)
                if str(jid) in sq.stdout:
                    active_jobs.append((sub_name, tp, jid))
                else:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] 轨道任务 [{sub_name}] (Job ID: {jid}) 已离开队列！\n")
                    log.flush()
            job_records = active_jobs

        log.write(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] [*] 所有 6 个轨道计算已全部完成！开始收集资产...\n")
        log.flush()

        collected_files = []
        for spin_t, band_t in targets:
            sub_name = f"{spin_t}_{band_t}"
            tp = master_dir / sub_name
            parchg_src = tp / "PARCHG"

            if parchg_src.exists() and parchg_src.stat().st_size > 0:
                target_renamed = master_dir / f"PARCHG_{sub_name}"
                shutil.copy2(parchg_src, target_renamed)
                collected_files.append(target_renamed)
                log.write(f"    [+] 提取成功: parchg/PARCHG_{sub_name}\n")
            else:
                log.write(f"    [-] 警告: {sub_name}/PARCHG 不存在或为空！\n")
            log.flush()

        if collected_files:
            safe_fast_pack_parchg(master_dir, collected_files, log=log)
            for cf in collected_files:
                try:
                    cf.unlink()
                except Exception:
                    pass
            log.write(f"[√] 中间过渡文件已清除，各子目录原版 PARCHG 完好保留。\n")
        
        log.write(f"\n{'='*75}\n")
        log.write(f"🎉 批量 PARCHG 全流程全部完结！守护进程正常退出。\n")
        log.write(f"{'='*75}\n")
        log.flush()

def run_batch_parchg_workflow():
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW PARCHG 批量全自动多轨道流水线 (t/u/d x vbm/cbm)")
    print("=" * 90)

    base_dir = Path(".")
    master_dir = base_dir / "parchg"
    master_dir.mkdir(exist_ok=True)
    log_file_path = base_dir / "parchg_daemon.log"

    targets = [
        ('t', 'vbm'), ('t', 'cbm'),
        ('u', 'vbm'), ('u', 'cbm'),
        ('d', 'vbm'), ('d', 'cbm')
    ]
    job_records = []

    for spin_t, band_t in targets:
        sub_name = f"{spin_t}_{band_t}"
        tp = master_dir / sub_name
        tp.mkdir(exist_ok=True)

        ex_data = parse_parchg_bands(spin_t, band_t)
        if not ex_data:
            print(f"[-] 警告: 无法解析轨道 {sub_name} 的能量区间，跳过该项。")
            continue

        for f in ["KPOINTS", "WAVECAR", "CHGCAR", "INCAR", "vasp_slurm.sh", "POTCAR"]:
            if (base_dir / f).exists() and (base_dir / f).stat().st_size > 0:
                shutil.copy2(base_dir / f, tp / f)

        if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0:
            shutil.copy2("CONTCAR", tp / "POSCAR")
        elif (base_dir / "POSCAR").exists() and (base_dir / "POSCAR").stat().st_size > 0:
            shutil.copy2("POSCAR", tp / "POSCAR")

        grid = get_fft_grid_from_outcar(".")
        inherited_algo = get_inherited_algo()
        incar_targets = {"LWAVE": ".FALSE.", "LCHARG": ".FALSE.", "ALGO": inherited_algo, "ICHARG": "10"}
        if grid: 
            incar_targets.update(grid)
        
        smart_modify_incar(tp / "INCAR", incar_targets, ["NSW", "ISIF", "IBRION", "EDIFFG"])
        eb = ex_data['bounds']
        with open(tp / "INCAR", 'a', encoding='utf-8') as f:
            f.write(f"\nLPARD = .TRUE.\nNBMOD = -2\nEINT = {eb[0]:.6f} {eb[1]:.6f}\n")

        slurm_script = tp / "vasp_slurm.sh"
        if slurm_script.exists():
            print(f"  🚀 正在派发任务 [{sub_name}] -> sbatch vasp_slurm.sh")
            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
            if res.returncode == 0:
                out = res.stdout.strip()
                m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', out, re.IGNORECASE)
                if m:
                    jid = m.group(1)
                    job_records.append((sub_name, tp, jid))
                    print(f"      [+] 提交成功！Job ID: {jid}")
            else:
                print(f"      [-] 提交失败: {res.stderr.strip()}")

    if not job_records:
        print("[-] 错误: 没有成功提交任何批量 PARCHG 任务。")
        return

    with open(log_file_path, "w", encoding="utf-8") as log:
        log.write(f"=== PARCHG 批量监听初始化 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        for s_name, _, jid in job_records:
            log.write(f"已提交: {s_name:<8s} -> Job ID: {jid}\n")

    print("\n" + "-" * 90)
    print("  🚀 所有任务已全部派发完毕！正在将监听与极速归档任务注入后台守护进程...")
    print(f"  📄 实时守护日志文件保存在: ./{log_file_path.name}")
    print("  💡 终端控制权已释放，您可以继续在此窗口操作其他事务或关闭连接。")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！正在退出前台主程序。\n")
            return
    except OSError as e:
        print(f"[-] Fork 守护进程失败，回退至前台执行: {e}")
        _daemon_parchg_listener(master_dir, targets, job_records, log_file_path)
        return

    os.setsid()
    try:
        pid2 = os.fork()
        if pid2 > 0:
            sys.exit(0)
    except OSError:
        pass

    sys.stdout.flush()
    sys.stderr.flush()
    with open(os.devnull, 'r') as devnull_r, open(log_file_path, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_parchg_listener(master_dir, targets, job_records, log_file_path)
    sys.exit(0)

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

    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        print(f"  🚀 正在向 Slurm 调度器自动派发作业: cd ./{target_dir} && sbatch vasp_slurm.sh ...")
        submit_res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=tp, capture_output=True, text=True)
        if submit_res.returncode == 0:
            print(f"  [√] 提交成功！调度器反馈: {submit_res.stdout.strip()}")
        else:
            print(f"  [-] 自动提交失败: {submit_res.stderr.strip()}")