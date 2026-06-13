# -*- coding: utf-8 -*-
import os
import re
import sys
from pathlib import Path

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    import numpy as np
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

def get_outcar_energies(outcar_path):
    """🔒 State-Machine High-Precision Filter Engine:
    Strictly filters out intermediate SCF electronic step energies by locking onto the ionic block header.
    """
    energies = []
    if not outcar_path.exists():
        return energies
        
    block_header_pattern = re.compile(r'FREE\s+ENERGIE\s+OF\s+THE\s+ION-ELECTRON\s+SYSTEM', re.IGNORECASE)
    toten_pattern = re.compile(r'free\s+energy\s+TOTEN\s*=\s*([-\d\.]+)', re.IGNORECASE)
    
    in_ionic_block = False
    with open(outcar_path, 'r', encoding='utf-8', errors='ignore') as f:
        for line in f:
            if block_header_pattern.search(line):
                in_ionic_block = True
                continue
            if in_ionic_block:
                match = toten_pattern.search(line)
                if match:
                    energies.append(float(match.group(1)))
                    in_ionic_block = False  # Lock gate immediately until next block header
                    
    return energies

def run_neb_trajectory_stack(path_dir, is_dir, fs_dir, inter_dirs):
    """🚀 VASPFLOW Core: Extracts fully optimized CONTCARs along the path and fuses them into POSCAR_traj"""
    print("\n" + "="*80)
    print(" 🧭 VASPFLOW Real Convergence Trajectory Stacking Engine (Command: conv neb_traj)")
    print("="*80)
    
    if not ASE_AVAILABLE:
        print("[-] Core Error: Trajectory generation relies heavily on ASE. Please run: pip install ase")
        return

    images_structs = []
    is_struct = is_dir / "CONTCAR" if (is_dir / "CONTCAR").exists() and (is_dir / "CONTCAR").stat().st_size > 0 else is_dir / "POSCAR"
    images_structs.append(is_struct)
    
    for d in inter_dirs:
        struct_path = d / "CONTCAR" if (d / "CONTCAR").exists() and (d / "CONTCAR").stat().st_size > 0 else d / "POSCAR"
        images_structs.append(struct_path)
        
    fs_struct = fs_dir / "CONTCAR" if (fs_dir / "CONTCAR").exists() and (fs_dir / "CONTCAR").stat().st_size > 0 else fs_dir / "POSCAR"
    images_structs.append(fs_struct)
    
    print(f"[*] Loading optimized structural assets from {len(images_structs)} image directories...")
    try:
        images = [ase_read(str(p)) for p in images_structs]
    except Exception as e:
        print(f"[-] Structure loading failed: {e}")
        return

    n_frames = len(images)
    n_atoms = len(images[0])
    cell = images[0].get_cell()
    pbc = images[0].get_pbc()

    unwrapped_positions = np.zeros((n_frames, n_atoms, 3))
    unwrapped_positions[0] = images[0].get_positions()
    
    for r in range(1, n_frames):
        diff, _ = find_mic(images[r].get_positions() - unwrapped_positions[r-1], cell, pbc)
        unwrapped_positions[r] = unwrapped_positions[r-1] + diff

    total_path_diff = unwrapped_positions[-1] - unwrapped_positions[0]
    pbc_displacements = np.linalg.norm(total_path_diff, axis=1)
    
    migrating_indices = np.where(pbc_displacements > 0.8)[0]
    if len(migrating_indices) == 0:
        migrating_indices = np.array([np.argmax(pbc_displacements)])
        
    skeleton_indices = np.array([i for i in range(n_atoms) if i not in migrating_indices])

    mean_skeleton_positions = np.mean(unwrapped_positions[:, skeleton_indices, :], axis=0)
    skeleton_symbols = [images[0][i].symbol for i in skeleton_indices]
    
    migrating_symbols = []
    migrating_positions = []
    for idx in migrating_indices:
        sym = images[0][idx].symbol
        for r in range(n_frames):
            migrating_symbols.append(sym)
            migrating_positions.append(unwrapped_positions[r, idx, :])

    stacked_symbols = skeleton_symbols + migrating_symbols
    stacked_positions = np.vstack([mean_skeleton_positions, migrating_positions])

    traj_structure = Atoms(symbols=stacked_symbols, positions=stacked_positions, cell=cell, pbc=pbc)
    traj_structure.wrap()
    
    output_filename = path_dir / "POSCAR_traj"
    ase_write(str(output_filename), traj_structure, format="vasp", direct=True)
    
    print("-" * 80)
    print(f"[√] 🎉 Real optimized path trajectory stacked successfully!")
    print(f"    👉 Output target filed to: ./{output_filename}")
    print("=" * 80 + "\n")


def run_neb_energy_matrix(path_dir, is_dir, fs_dir, inter_dirs, win_size):
    """📊 Extracts TOTEN arrays from OUTCARs, auto-detects MEP topology shape, and maps rolling statistics"""
    print("[*] Extracting fixed endpoint ground state data...")
    is_energies = get_outcar_energies(is_dir / "OUTCAR")
    fs_energies = get_outcar_energies(fs_dir / "OUTCAR")
    
    if not is_energies or not fs_energies:
        print("[-] Error: Missing valid 'free energy TOTEN' in IS or FS OUTCAR!")
        return
        
    is_fixed_val = is_energies[-1]
    fs_fixed_val = fs_energies[-1]
    
    matrix_data = {}
    max_steps = 0
    print("[*] Streamlining intermediate images convergence profiles...")
    for d in inter_dirs:
        energies = get_outcar_energies(d / "OUTCAR")
        matrix_data[d.name] = energies
        if len(energies) > max_steps:
            max_steps = len(energies)
            
    if max_steps == 0:
        max_steps = 1

    # Main Convergence Table Absolute Column Layout
    header = f" {'Step':^6} | {'IS (eV)':^12} |"
    for d in inter_dirs:
        header += f" {d.name + ' (eV)':^12} |"
    header += f" {'FS (eV)':^12} | {'Max-Min(eV)':^12} | {'Shape':^10} |"
    
    sep_len_main = len(header)
    print("\n" + "=" * sep_len_main)
    print(f" 📊 VASPFLOW NEB Pathway Stepwise Energy Convergence Table (Source: OUTCAR -> TOTEN)")
    print("=" * sep_len_main)
    print(header)
    print("-" * sep_len_main)
    
    all_deltas = []
    all_shapes = []
    
    for step_idx in range(max_steps):
        row_vals = [is_fixed_val]
        row_str = f" {step_idx + 1:^6} | {f'{is_fixed_val:.4f}':^12} |"
        
        for d in inter_dirs:
            eng_list = matrix_data[d.name]
            if not eng_list:
                row_str += f" {'N/A':^12} |"
            elif step_idx < len(eng_list):
                v = eng_list[step_idx]
                row_vals.append(v)
                row_str += f" {f'{v:.4f}':^12} |"
            else:
                v = eng_list[-1]
                row_vals.append(v)
                row_str += f" {f'{v:.4f}*':^12} |"
                
        row_vals.append(fs_fixed_val)
        
        delta_energy = max(row_vals) - min(row_vals)
        all_deltas.append(delta_energy)
        
        # 👑 🔍 High-Precision Discrete Derivative Topology Engine (Local Extrema Counter)
        num_peaks = 0
        num_valleys = 0
        
        # Scan through intermediate images to detect signs of direction changes
        for i in range(1, len(row_vals) - 1):
            left_v = row_vals[i - 1]
            mid_v = row_vals[i]
            right_v = row_vals[i + 1]
            
            if mid_v > left_v and mid_v > right_v:
                num_peaks += 1
            elif mid_v < left_v and mid_v < right_v:
                num_valleys += 1
                
        # Structural Topology Classification Decision Matrix
        if num_peaks == 1 and num_valleys == 0:
            shape_str = "Hump"
        elif num_peaks == 0 and num_valleys == 1:
            shape_str = "Valley"
        elif num_peaks > 1 or num_valleys > 0:
            shape_str = "Mixed"
        else:
            # Monotonic or absolute flat band
            shape_str = "Flat"
            
        all_shapes.append(shape_str)
        row_str += f" {f'{fs_fixed_val:.4f}':^12} | {f'{delta_energy:.4f}':^12} | {shape_str:^10} |"
        print(row_str)
        
    print("-" * sep_len_main)
    
    # Rolling Sliding Window Statistical Panel Console
    total_steps = len(all_deltas)
    if total_steps < win_size:
        print(f"[-] Info: Total ionic steps ({total_steps}) less than specified window size ({win_size}), skipping rolling analysis.")
    else:
        # Mode A: Last N steps tracking metrics
        last_window = all_deltas[-win_size:]
        mean_last = np.mean(last_window)
        std_last = np.std(last_window)
        amp_last = max(last_window) - min(last_window)
        
        # Mode B: Best N consecutive steps convergence window slice
        best_std = float('inf')
        best_window = None
        best_start_idx = 0
        
        for i in range(total_steps - win_size + 1):
            current_win = all_deltas[i : i + win_size]
            current_std = np.std(current_win)
            if current_std < best_std:
                best_std = current_std
                best_window = current_win
                best_start_idx = i
                
        mean_best = np.mean(best_window)
        amp_best = max(best_window) - min(best_window)
        
        w_type, w_steps, w_mean, w_std, w_amp = 16, 15, 13, 13, 14
        header_summary = f" {'Type':^{w_type}} | {'Steps':^{w_steps}} | {'Mean (eV)':^{w_mean}} | {'Std Dev (eV)':^{w_std}} | {'Amp (eV)':^{w_amp}} |"
        sep_len_summary = len(header_summary)
        
        print(f"\n📊 MEP Barrier Profile Rolling Convergence Dashboard (Window Block: {win_size} Steps)")
        print("=" * sep_len_summary)
        print(header_summary)
        print("-" * w_type)
        
        lbl_last = f"Last {win_size} Steps"
        range_last = f"{total_steps - win_size + 1} - {total_steps}"
        print(f" {lbl_last:<{w_type}} | {range_last:^{w_steps}} | {f'{mean_last:.4f}':^{w_mean}} | {f'{std_last:.6f}':^{w_std}} | {f'{amp_last:.4f}':^{w_amp}} |")
              
        lbl_best = f"Best {win_size} Steps"
        range_best = f"{best_start_idx + 1} - {best_start_idx + win_size}"
        print(f" {lbl_best:<{w_type}} | {range_best:^{w_steps}} | {f'{mean_best:.4f}':^{w_mean}} | {f'{best_std:.6f}':^{w_std}} | {f'{amp_best:.4f}':^{w_amp}} |")
        print("=" * sep_len_summary)

    # SYSTEM RECOMMENDATION FOR TRANSITION STATE ANALYSIS
    rec_step = total_steps
    rec_barrier = all_deltas[-1]
    rec_shape = all_shapes[-1]
    
    # Secure clean fallback layout length
    w_box = max(sep_len_main, 72)
    print(f"\n🎯 SYSTEM RECOMMENDATION FOR TRANSITION STATE ANALYSIS")
    print("=" * w_box)
    print(f"  Recommended Ionic Step : Step {rec_step} (Final fully-relaxed frame)")
    print(f"  Effective Energy Span  : {rec_barrier:.4f} eV (Global Max - Min)")
    print(f"  Path Topology Shape    : {rec_shape}")
    print("-" * w_box)
    
    if rec_shape == "Hump":
        print(f"  Scientific Note: Healthy single-peak profile verified. Ready for activation energy plotting.")
    elif rec_shape == "Valley":
        print(f"  🚨 WARNING: Deep thermodynamic sink detected! Ion is trapped in an intermediate stable phase.")
        print(f"              Extract the structure from path/04/CONTCAR and perform split-path NEB segmentation.")
    elif rec_shape == "Mixed":
        print(f"  ⚠️ WARNING: Fluctuating multi-peak profile detected. Local traps/valleys found inside the path.")
        print(f"              Run 'conv neb_traj' immediately to check for coordinate cross-over or multi-step phases.")
    else:
        print(f"  ⚠️ WARNING: Flat potential energy surface. Verify your initial magnetic moments or ionic constraints.")
    print("=" * w_box + "\n")


def run_conv_neb_workflow(args=None):
    """📊 Comprehensive Control Entry: Environment-Aware Automated Routing Switchboard"""
    base_dir = Path(".")
    is_dir, fs_dir, path_dir = None, None, None
    
    if (base_dir / "IS").exists() and (base_dir / "FS").exists():
        is_dir = base_dir / "IS"
        fs_dir = base_dir / "FS"
        path_dir = base_dir / "path" if (base_dir / "path").exists() else base_dir
    elif Path("../IS").exists() and Path("../FS").exists():
        is_dir = Path("../IS")
        fs_dir = Path("../FS")
        path_dir = base_dir
    else:
        print("[-] VASPFLOW Error: Could not locate standard endpoint [IS] and [FS] matrices in parent hierarchy!")
        return

    img_dirs = [d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)]
    img_dirs.sort(key=lambda x: x.name)
    
    if len(img_dirs) < 2:
        print("[-] VASPFLOW Error: Structural sequence directories (00, 01, 02...) missing from active path domain.")
        return
        
    inter_dirs = img_dirs[1:-1]

    if args and args[0] == 'neb_energy':
        win_size = 15
        if len(args) > 1 and args[1].isdigit():
            win_size = int(args[1])
            
        run_neb_energy_matrix(path_dir, is_dir, fs_dir, inter_dirs, win_size)
        return
    elif args and args[0] == 'neb_traj':
        run_neb_trajectory_stack(path_dir, is_dir, fs_dir, inter_dirs)
        return

    # --- Legacy OSZICAR Cross-Image Quantities Extractor Block (Preserved) ---
    dirs = [d.name for d in img_dirs]
    end_folder = dirs[-1]
    print("\n[Data Pivot] Select OSZICAR parameter to compare across images:\n  [1] F (Total Free Energy)\n  [2] E0 (Energy sigma->0)\n  [3] d E (Energy Step Delta)\n  [4] mag (Total Magnetic Moment)")
    choice = input("  Enter option index (Default 1): ").strip() or "1"
    
    mode_map = {
        "1": (r"F\s*=\s*([-\d\.E\+]+)", "F (Free Energy)", "eV"),
        "2": (r"E0\s*=\s*([-\d\.E\+]+)", "E0 (Energy sigma->0)", "eV"),
        "3": (r"d\s+E\s*=\s*([-\d\.E\+]+)", "d E (Delta Energy)", "eV"),
        "4": (r"mag\s*=\s*([-\d\.E\+]+)", "mag (Magnetic Moment)", "muB")
    }
    regex_str, target_name, suffix = mode_map.get(choice, mode_map["1"])
    pattern = re.compile(regex_str, re.IGNORECASE)
    
    data_matrix = {}
    max_steps = 0
    
    current_origin = Path.cwd()
    os.chdir(path_dir)
    
    for d in dirs:
        oszicar = Path(d) / "OSZICAR"
        if not oszicar.exists(): continue
        values = []
        with open(oszicar, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "F=" in line:
                    match = pattern.search(line)
                    if match: values.append(match.group(1))
        if not values: continue
        if d == dirs[0] or d == end_folder:
            data_matrix[d] = [values[-1]]
        else:
            data_matrix[d] = values
            if len(values) > max_steps: max_steps = len(values)
                
    if max_steps == 0: max_steps = 1
    header_str = f"{'Step':^6} |"
    for d in dirs:
        if d in data_matrix: header_str += f"{d + ' (' + suffix + ')':^15} |"
    print("\n" + "="*len(header_str) + f"\n 📊 VASPFLOW Convergence Pivot: [{target_name}]\n" + "="*len(header_str))
    print(header_str + "\n" + "-" * len(header_str))
    
    for step_idx in range(max_steps):
        row_str = f"{step_idx + 1:^6} |"
        for d in dirs:
            if d not in data_matrix: continue
            if d == dirs[0] or d == end_folder:
                val_str = data_matrix[d][0]
                try: row_str += f"{float(val_str):>13.4f}  |"
                except ValueError: row_str += f"{val_str:>13}  |"
            else:
                if step_idx < len(data_matrix[d]):
                    val_str = data_matrix[d][step_idx]
                    try: row_str += f"{float(val_str):>13.4f}  |"
                    except ValueError: row_str += f"{val_str:>13}  |"
                else:
                    val_str = data_matrix[d][-1]
                    try: row_str += f"{float(val_str):>12.4f}* |"
                    except ValueError: row_str += f"{val_str:>12}* |"
        print(row_str)
    print("-" * len(header_str))
    os.chdir(current_origin)