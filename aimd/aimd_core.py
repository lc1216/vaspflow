# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path

try:
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import smart_modify_incar, parse_poscar, setup_magmom_and_u, TM_DATA
from external import run_vaspkit
from ui import TaskSubmitter


def write_poscar_without_velocity(src_structure, dest_poscar):
    """把 CONTCAR 写成 POSCAR，但**去掉末尾的速度块**。

    CONTCAR 结尾总会带一段速度（非 MD 计算里全是 0）。VASP 只要在 POSCAR 里
    看到速度块，就**用它代替 TEBEG 初始化**，于是 TEBEG=900 被忽略、体系从 0 K
    起步，靠受力自己升温，容易一步比一步热、最后能量爆掉。
    这里只保留 头部 + 坐标，让 VASP 按 TEBEG 重新生成麦克斯韦速度分布。
    """
    lines = Path(src_structure).read_text(encoding="utf-8", errors="ignore").splitlines()
    if len(lines) < 8:
        return False
    try:
        first6 = lines[5].split()
        if first6 and first6[0].isalpha():
            counts = [int(x) for x in lines[6].split()]
            scan_from = 7
        else:
            counts = [int(x) for x in first6]
            scan_from = 6
    except Exception:
        return False
    n = sum(counts)
    coord_start = None
    for k in range(scan_from, min(len(lines), scan_from + 4)):
        s = lines[k].strip().lower()
        if s.startswith(("d", "c", "k", "f")) and "=" not in s and not s[:1].isdigit():
            coord_start = k + 1
            break
    if coord_start is None:
        return False
    keep = lines[: coord_start + n]
    Path(dest_poscar).write_text("\n".join(keep) + "\n", encoding="utf-8")
    return True


def run_aimd_workflow(args=None):
    """VASPFLOW AIMD: 动力学前置特定原子精准剥离与高级运行矩阵控制台"""
    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW AIMD: 动力学前置特定原子精准剥离与高级运行矩阵控制台")
    print("=" * 90)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: AIMD 模块强依赖 ase 模块分析结构！\n    👉 请先在超算 Python 环境中执行: pip install ase")
        return

    base_dir = Path(".")
    target_folder = args[0] if (args and len(args) > 0) else "aimd"
    tp = base_dir / target_folder

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] VASPFLOW 错误: 当前执行目录下未检测到任何有效的 CONTCAR 或 POSCAR 资产！")
        return

    print(f"[*] 正在从物理资产 【{src_structure.name}】 中精密流式反演超胞晶格...")
    atoms = ase_read(str(src_structure))

    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))
    print(f"当前超胞包含的可用元素列表: {', '.join(unique_elements)}")

    tp.mkdir(parents=True, exist_ok=True)
    strip_choice = input("\n[?] 是否需要剥离/剔除特定原子以构建缺陷动力学初态？ (y/n, 回车默认 n 直接保留完整体系): ").strip().lower() or 'n'

    mutated_atoms = atoms.copy()
    if strip_choice == 'y':
        while True:
            chosen_el = input("  [?] 请输入准备实施原子切除的手术目标元素符号 (如 Na): ").strip()
            if chosen_el in unique_elements:
                break
            print(f"  [-] 错误: 元素 '{chosen_el}' 并不存在于当前晶格结构中，请重新输入。")

        el_global_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == chosen_el]
        total_el_count = len(el_global_indices)
        print(f"  [+] 成功锁定元素 【{chosen_el}】，超胞内共包含 {total_el_count} 个该原子 (局部序号: 1 到 {total_el_count})。")

        user_input = input(f"  [?] 请输入打算切除的 {chosen_el} 原子序号 (支持多选，用逗号或空格分隔，如 2,5): ").strip()
        tokens = [t for t in re.split(r'[\s,，]+', user_input) if t.strip()]
        target_local_indices = []

        for token in tokens:
            if token.isdigit():
                val = int(token)
                if 1 <= val <= total_el_count:
                    target_local_indices.append(val)
                else:
                    print(f"  [-] 警告: 局部序号 {val} 已经超出该元素的最大边界 (1-{total_el_count})，已自动过滤。")

        if target_local_indices:
            unique_local_indices = list(set(target_local_indices))
            global_indices_to_del = sorted([el_global_indices[local_idx - 1] for local_idx in unique_local_indices], reverse=True)
            print(f"[*] 正在执行晶格手术，无损剔除指定的 {len(global_indices_to_del)} 个 {chosen_el} 局域格点...")
            for g_idx in global_indices_to_del:
                del mutated_atoms[g_idx]
            ase_write(str(tp / "POSCAR"), mutated_atoms, format="vasp", direct=True)
            print(f"  [√] 结构剥离完成！全新动力学初态已导至: ./{target_folder}/POSCAR")
        else:
            print("  [-] 提示: 未输入有效序号，自动保留完整晶格结构。")
            write_poscar_without_velocity(src_structure, tp / "POSCAR")
    else:
        print("  [√] 跳过原子剥离，继承完整母版构型。")
        write_poscar_without_velocity(src_structure, tp / "POSCAR")

    print("\n" + "-" * 90)
    print(" 🕹️  AIMD 专属运行与控温参数设定 (其余电子自洽与泛函参数完全从母版 INCAR 继承)")
    print("-" * 90)

    temp_raw = input("  [?] 输入模拟温度区间 [起始, 结束] (例如 [300, 600] 或 300 600, 回车默认 [300, 300]): ").strip()
    tebeg_val, teend_val = 300.0, 300.0
    if temp_raw:
        temp_nums = [float(x) for x in re.findall(r'[\d\.]+', temp_raw)]
        if len(temp_nums) >= 2:
            tebeg_val, teend_val = temp_nums[0], temp_nums[1]
        elif len(temp_nums) == 1:
            tebeg_val, teend_val = temp_nums[0], temp_nums[0]

    potim_raw = input("  [?] 输入时间步长 POTIM (单位 fs, 回车默认 1.0): ").strip()
    potim_val = float(potim_raw) if potim_raw else 1.0

    nsw_raw = input("  [?] 输入模拟总离子步数 NSW (回车默认 1000): ").strip()
    nsw_val = int(nsw_raw) if nsw_raw else 1000

    print("\n  =================== 📊 离子步几何轨迹写入频率 (NBLOCK) ===================")
    nblock_raw = input("  [?] 请输入每隔多少个离子步写入一次轨迹 (回车默认 1, 长跑建议 10): ").strip()
    nblock_val = int(nblock_raw) if nblock_raw.isdigit() else 1

    print("\n  ===================== 🧬 控温算法矩阵 (MDALGO) =====================")
    print("   [1] Andersen 控温器 : 随机碰撞洗牌速度，前期升温稳定。")
    print("   [2] Nosé-Hoover     : 扩展拉格朗日量，物理波动真实，标准 NVT 首选。")
    print("   [3] Langevin 控温器 : 粘滞阻尼与随机力，适合液相与非平衡输运。")
    mdalgo_raw = input("  [?] 请选择动力学控温算法序号 (1/2/3, 回车默认 2): ").strip()
    mdalgo_val = int(mdalgo_raw) if mdalgo_raw in ['1', '2', '3'] else 2

    # ---- 电子自洽设置：AIMD 每步都要重新收敛，母版的设置未必合适，允许这里覆盖 ----
    print("\n  ===================== ⚡ 电子自洽与收敛精度 =====================")
    print("   ALGO 说明：MD 每步都从头收敛，Normal 偏保守；Fast 通常快 1.5-3 倍。")
    print("              母版若不是这几个值（如 VeryFast/Damped）可回车沿用。")
    print("   [1] Fast      [2] Normal    [3] VeryFast    [0] 沿用母版")
    algo_raw = input("  [?] 选择 ALGO (1/2/3/0, 回车默认 1=Fast): ").strip() or "1"
    algo_map = {'0': None, '1': 'Fast', '2': 'Normal', '3': 'VeryFast'}
    if algo_raw not in algo_map:
        print(f"  [!] 无法识别 {algo_raw}，用 Fast")
        algo_raw = '1'
    algo_val = algo_map[algo_raw]

    ediff_raw = input("  [?] 电子步能量收敛 EDIFF (回车默认 1E-04；MD 不必 1E-05): ").strip()
    ediff_val = ediff_raw if ediff_raw else "1E-04"
    try:
        float(ediff_val)
    except ValueError:
        print(f"  [!] 无法解析 {ediff_val}，用 1E-04")
        ediff_val = "1E-04"

    nelm_raw = input("  [?] 每步最大电子步 NELM (回车默认沿用母版，常用 60-120): ").strip()
    nelm_val = int(nelm_raw) if nelm_raw.isdigit() and int(nelm_raw) > 0 else None

    nelmin_raw = input("  [?] 最小电子步 NELMIN (回车默认沿用母版，MD 常用 4): ").strip()
    nelmin_val = int(nelmin_raw) if nelmin_raw.isdigit() and int(nelmin_raw) > 0 else None

    print("\n   💡 精度：PREC=Accurate + ADDGRID 对 MD 是明显浪费（网格更密、FFT 更贵）。")
    print("            MD 用 PREC=Normal 且不开 ADDGRID 是通行做法，力误差可忽略。")
    prec_raw = input("  [?] PREC (1=Normal 推荐 MD / 2=Accurate / 0=沿用母版, 回车默认 1=Normal): ").strip() or "1"
    prec_map = {'0': None, '1': 'Normal', '2': 'Accurate'}
    if prec_raw not in prec_map:
        print(f"  [!] 无法识别 {prec_raw}，用 Normal")
        prec_raw = '1'
    prec_val = prec_map[prec_raw]
    addgrid_raw = input("  [?] 关闭 ADDGRID？(y=关闭 / 回车沿用母版): ").strip().lower()

    print("\n   💡 展宽：金属/缺陷体系用 ISMEAR=1 能显著减少电子步并降低力噪声。")
    ismear_raw = input("  [?] ISMEAR (输入 1 用 Methfessel-Paxton，回车沿用母版): ").strip()
    sigma_raw = input("  [?] SIGMA  (配合 ISMEAR=1 常用 0.1，回车沿用母版): ").strip()

    if (base_dir / "vasp_slurm.sh").exists():
        shutil.copy2(base_dir / "vasp_slurm.sh", tp / "vasp_slurm.sh")

    print(f"  [*] 正在 [./{target_folder}] 子目录下调用 vaspkit (103) 生成匹配 POTCAR...")
    ok, msg = run_vaspkit(tp, "103\n")
    if not ok:
        print(f"  [!] vaspkit 生成 POTCAR 失败: {msg}")

    print(f"  [*] 正在 [./{target_folder}] 子目录下配置 Gamma 单点 KPOINTS (1 1 1)...")
    ok, msg = run_vaspkit(tp, "102\n1\n1 1 1\n")
    if not ok:
        print(f"  [!] vaspkit 生成 KPOINTS 失败: {msg}")

    parent_incar = base_dir / "INCAR"
    dest_incar = tp / "INCAR"
    if parent_incar.exists():
        shutil.copy2(parent_incar, dest_incar)
    else:
        dest_incar.touch()

    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    if parent_incar.exists():
        try:
            with open(parent_incar, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ISPIN' and v.split() and v.split()[0].split('(')[0] == '2':
                            parent_has_spin = True
        except Exception:
            pass

    aimd_overrides = {
        'IBRION': 0,
        'NSW': nsw_val,
        'POTIM': potim_val,
        'TEBEG': tebeg_val,
        'TEEND': teend_val,
        'MDALGO': mdalgo_val,
        'NWRITE': 0,
        'NBLOCK': nblock_val,
        'ISIF': 2,
        'ISYM': 0,
        'LCHARG': ".FALSE.",
        'LWAVE': ".FALSE.",
        'KBLOCK': 1
    }
    if algo_val:
        aimd_overrides['ALGO'] = algo_val
    aimd_overrides['EDIFF'] = ediff_val
    if nelm_val is not None:
        aimd_overrides['NELM'] = nelm_val
    if nelmin_val is not None:
        aimd_overrides['NELMIN'] = nelmin_val
    if ismear_raw:
        try:
            aimd_overrides['ISMEAR'] = int(ismear_raw)
        except ValueError:
            print(f"  [!] ISMEAR 无法解析 {ismear_raw}，沿用母版")
    if sigma_raw:
        try:
            aimd_overrides['SIGMA'] = f"{float(sigma_raw):g}"
        except ValueError:
            print(f"  [!] SIGMA 无法解析 {sigma_raw}，沿用母版")
    if prec_val:
        aimd_overrides['PREC'] = prec_val
    if addgrid_raw == 'y':
        aimd_overrides['ADDGRID'] = ".FALSE."

    print("\n  [√] 电子自洽设置：", end="")
    print(f"ALGO={aimd_overrides.get('ALGO', '沿用母版')}  "
          f"EDIFF={aimd_overrides['EDIFF']}  "
          f"NELM={aimd_overrides.get('NELM', '沿用母版')}  "
          f"NELMIN={aimd_overrides.get('NELMIN', '沿用母版')}  "
          f"ISMEAR={aimd_overrides.get('ISMEAR', '沿用母版')}  "
          f"SIGMA={aimd_overrides.get('SIGMA', '沿用母版')}  "
          f"PREC={aimd_overrides.get('PREC', '沿用母版')}  "
          f"ADDGRID={aimd_overrides.get('ADDGRID', '沿用母版')}")

    p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(tp / "POSCAR")

    if mdalgo_val == 1:
        aimd_overrides['ANDERSEN_PROB'] = 0.5
    elif mdalgo_val == 2:
        aimd_overrides['SMASS'] = 0
    elif mdalgo_val == 3:
        aimd_overrides['LANGEVIN_GAMMA'] = " ".join(["10.0"] * len(p_elements))

    to_disable = ['EDIFFG', 'SPRING', 'IMAGES', 'LCLIMB', 'ICHAIN', 'IOPT']

    # 修复缺陷 7: 仅在存在过渡金属且 mag_str 非空时才注入 MAGMOM 与 LDAU
    if parent_has_spin and not p_only_metals:
        mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name="AIMD-Run", u_dict=shared_u_dict)
        if mag_str:
            aimd_overrides['MAGMOM'] = mag_str
        if p_has_tm:
            aimd_overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})

    smart_modify_incar(dest_incar, aimd_overrides, to_disable=to_disable)

    # 含 f 元素自动把 LMAXMIX 提到 6
    from core import apply_f_block_lmaxmix
    if apply_f_block_lmaxmix(dest_incar, p_elements):
        print("  [√] 检测到 f 区元素 -> LMAXMIX 自动设为 6")
    print(f"  [√] 母版 INCAR 静态参数继承完毕，AIMD 控制参数注入成功！")

    print("\n" + "=" * 90)
    print(f"[√] 🎉 AIMD 动力学环境构筑完毕！目标区域: ./{target_folder}/")
    print("=" * 90)

    # 统一使用 TaskSubmitter 处理提交
    slurm_script = tp / "vasp_slurm.sh"
    if slurm_script.exists():
        if TaskSubmitter.confirm_submit("[?] 是否立即调用 sbatch 提交该作业？ (y/n, 回车默认 y): "):
            TaskSubmitter.submit_job(tp, "vasp_slurm.sh", desc="AIMD Calculation")
    return 0
