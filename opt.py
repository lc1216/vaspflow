import math
import shutil
import subprocess
from pathlib import Path
from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, smart_modify_incar

def run_cell_workflow():
    print("=== [V-MATE MODE: CELL] 全胞优化初始化 (单胞 + 离子位置弛豫) ===")
    elements, counts, has_tm, total_atoms, only_metals = parse_poscar("POSCAR")
    
    if only_metals:
        print("  [+] 【检测提示】当前体系判定为 [纯金属/合金体系]，自动关闭自旋极化 (ISPIN=1)，不启用 DFT+U 修正。")
        mag_str, ldaul, ldauu, ldauj = "", "", "", ""
        has_tm_for_spin = False
    else:
        has_tm_for_spin = has_tm
        mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(elements, counts, has_tm_for_spin, "CELL")
    
    subprocess.run(['vaspkit'], input="103\n", text=True, capture_output=True)
    
    enmax = []
    with open("POTCAR", 'r') as f:
        for line in f:
            m = re.search(r"ENMAX\s*=\s*([\d\.]+)", line) if 're' in globals() else None # 兜底环境
            import re; m = re.search(r"ENMAX\s*=\s*([\d\.]+)", line)
            if m: enmax.append(float(m.group(1)))
    encut = math.ceil(max(enmax) * 1.3)
    
    ks = "0" if total_atoms >= 80 else input(f"  [?] 输入 K-Spacing (默认 0.04): ").strip() or "0.04"
    subprocess.run(['vaspkit'], input=f"102\n2\n{ks}\n", text=True, capture_output=True)
    
    task_str = "MGPUSRLR" if has_tm_for_spin else "SRLR"
    subprocess.run(['vaspkit'], input=f"101\n{task_str}\n", text=True, capture_output=True)
    
    ismear_val = int(input("  [?] 请输入 ISMEAR 值 (回车默认使用金属推荐值 1): ").strip() or 1)
    sigma_val = float(input("  [?] 请输入 SIGMA 值 (回车默认使用金属推荐值 0.2): ").strip() or 0.2)
    nsw_val = int(input("  [?] 请输入 NSW 值 (晶格弛豫步数上限, 回车默认使用 200): ").strip() or 200)
    algo_val = input("  [?] 请输入 ALGO 值 (如 Normal, Fast, VeryFast, 回车默认使用 Fast): ").strip() or "Fast"
    
    overrides = {
        'NELM': 400, 'EDIFF': "1E-05", 'ISIF': 3,
        'EDIFFG': "-3E-02", 'ISYM': 0, 'ENCUT': encut, 'LREAL': "Auto",
        'ISMEAR': ismear_val, 'SIGMA': sigma_val, 'NSW': nsw_val, 'ALGO': algo_val
    }
    if has_tm_for_spin:
        overrides.update({'ISPIN': 2, 'MAGMOM': mag_str, 'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
    elif only_metals:
        overrides.update({'ISPIN': 1})
        
    smart_modify_incar("INCAR", overrides)
    print("[√] V-MATE CELL 全胞弛豫环境配置完成！")

def run_geo_workflow():
    print("=== [V-MATE MODE: GEO] 建立定胞几何优化子目录 ===")
    target_dir = Path("geo")
    target_dir.mkdir(exist_ok=True)
    
    if Path("CONTCAR").exists() and Path("CONTCAR").stat().st_size > 0:
        shutil.copy2("CONTCAR", target_dir / "POSCAR")
        print("  [+] 完美提取全胞优化成果: ./CONTCAR ➡️ ./geo/POSCAR")
    elif Path("POSCAR").exists():
        shutil.copy2("POSCAR", target_dir / "POSCAR")
        print("  [-] 警告: 未检测到 CONTCAR，降级复制初始结构: ./POSCAR ➡️ ./geo/POSCAR")
    else:
        import sys; print("[-] V-MATE 错误: 当前目录下缺少有效的 POSCAR/CONTCAR 文件！"); sys.exit(1)
        
    for f in ["KPOINTS", "POTCAR", "WAVECAR", "CHGCAR", "vasp_slurm.sh", "INCAR"]:
        if Path(f).exists():
            shutil.copy2(f, target_dir / f)
            print(f"  [+] 成功继承基态资产: {f} ➡️ ./geo/{f}")

    grid = get_fft_grid_from_outcar(".")
    overrides = {'ISIF': 2, 'IBRION': 2, 'NSW': 500, 'EDIFFG': "-3E-02"}
    if grid:
        overrides.update(grid)
        print(f"  [√] 成功捕获基态高精网格数据并锁死注入: {grid}")
    smart_modify_incar(target_dir / "INCAR", overrides)
    print(f"[√] 🎉 独立定胞弛豫文件夹 ./geo 创建成功！")