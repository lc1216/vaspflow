# -*- coding: utf-8 -*-
import shutil
from pathlib import Path
from .common import deploy_single_cell_calc
from ui import TaskSubmitter


def run_cell_workflow(args=None):
    base_dir = Path(".")
    print("\n" + "=" * 80)
    print(" ⚙️  VASPFLOW 变胞晶格体积完全弛豫控制台 (ISIF=3)")
    print("=" * 80)

    if not (base_dir / "POSCAR").exists():
        print("[-] VASPFLOW 错误: 当前执行目录下缺失核心母版 POSCAR 文件！")
        return

    is_folder_mode = bool(args and len(args) > 0)
    target_dir = base_dir / args[0] if is_folder_mode else base_dir

    parent_ldauu_vals = None
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as inf:
                ilines = inf.readlines()
            for iline in ilines:
                iline_clean = iline.replace('\xa0', ' ').split('#')[0].split('!')[0].split('(')[0].strip()
                if '=' in iline_clean:
                    k, v = map(str.strip, iline_clean.split('=', 1))
                    if k.upper() == 'LDAUU':
                        parent_ldauu_vals = v.split()
                        break
        except Exception:
            pass

    print("-" * 80)
    spin_choice = input("[?] 是否为本次变胞弛豫开启自旋极化? (y/n, 默认 y): ").strip().lower() or 'y'

    print("-" * 80)
    print(" 🕹️️  VASPFLOW CELL 收敛参数交互向导面板 (直接敲击回车应用默认值)")
    print("-" * 80)
    user_inputs = {
        'algo': input("  -> 输入电子步电子优化器 ALGO (Normal/Fast/VeryFast, 默认 Normal): ").strip() or "Normal",
        'nelm': input("  -> 输入最大电子步 SCF 迭代步数 NELM (默认 200): ").strip() or "200",
        'nsw': input("  -> 输入最大离子步弛豫步数 NSW (默认 200): ").strip() or "200",
        'ediff': input("  -> 输入电子步能量收敛阈值 EDIFF (默认 1E-05): ").strip() or "1E-05",
        'ediffg': input("  -> 输入离子步力学收敛阈值 EDIFFG (负值代表力, 默认 -3E-02): ").strip() or "-3E-02",
        'isym': input("  -> 输入对称性控制开关 ISYM (0=关闭, 2=GGA, 默认 0): ").strip() or "0",
        'lreal': input("  -> 输入真实空间投影算符 LREAL (Auto/.FALSE./.TRUE., 默认 Auto): ").strip() or "Auto",
        'kspace': input("  -> 输入 Gamma 方案下的 K-Spacing 步长 (键入 0 代表锁定单 Gamma 点 1x1x1, 默认 0): ").strip() or "0"
    }
    print("-" * 80)

    if is_folder_mode:
        print(f"[*] 📂 [文件夹模式激活] 正在为您部署专属隔离工作区: ./{args[0]}/")
        target_dir.mkdir(exist_ok=True)
        shutil.copy2(base_dir / "POSCAR", target_dir / "POSCAR")
    else:
        print(f"[*] 🚀 [原位模式激活] 将直接在当前 POSCAR 同级目录下原位生成/覆写计算输入文件。")

    deploy_single_cell_calc(target_dir, base_dir, spin_choice, user_inputs, parent_ldauu_vals)
    print("=" * 80 + f"\n[√] 🎉 变胞晶格体积完全弛豫环境部署就绪！\n")

    # 统一使用 TaskSubmitter 处理提交
    if (target_dir / "vasp_slurm.sh").exists():
        sub_choice = input("[?] 是否立即提交 CELL 变胞优化作业？ (y/n, 回车默认 y): ").strip().lower() or 'y'
        if sub_choice == 'y':
            TaskSubmitter.submit_job(target_dir, "vasp_slurm.sh", desc="CELL Relaxation")