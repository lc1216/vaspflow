# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path
import numpy as np

try:
    from ase import Atoms
    from ase.io import read as ase_read
    from ase.io import write as ase_write
    from ase.geometry import find_mic
    try:
        from ase.mep import NEB
    except ImportError:
        from ase.neb import NEB
    ASE_AVAILABLE = True
except ImportError:
    ASE_AVAILABLE = False

from core import parse_poscar, setup_magmom_and_u, get_fft_grid_from_outcar, smart_modify_incar, TM_DATA
from .neb2 import run_neb2_workflow
import conv


def parse_job_id(text):
    m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', text, re.IGNORECASE)
    return m.group(1) if m else None


def check_relaxation_converged(folder_path):
    contcar = folder_path / "CONTCAR"
    outcar = folder_path / "OUTCAR"
    has_contcar = contcar.exists() and contcar.stat().st_size > 0
    reached = False
    if outcar.exists():
        with open(outcar, 'r', encoding='utf-8', errors='ignore') as f:
            for line in f:
                if "reached required accuracy" in line:
                    reached = True
                    break
    return has_contcar, reached


def wait_until_job_ends(job_id, interval=20):
    while True:
        res = subprocess.run(["squeue", "-j", str(job_id)], capture_output=True, text=True)
        if str(job_id) not in res.stdout:
            break
        time.sleep(interval)


def get_current_neb_barrier_history(path_dir):
    """从各镜像 OUTCAR 中流式提取离子步能量并计算能垒历史"""
    img_dirs = sorted([d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)])
    if len(img_dirs) < 2:
        return []

    energies_per_image = []
    min_steps = 999999

    for d in img_dirs:
        outcar = d / "OUTCAR"
        e_list = []
        if outcar.exists():
            with open(outcar, 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    if "free  energy   TOTEN" in line:
                        parts = line.strip().split()
                        try:
                            e_list.append(float(parts[4]))
                        except (IndexError, ValueError):
                            pass
        energies_per_image.append(e_list)
        if len(e_list) < min_steps:
            min_steps = len(e_list)

    if min_steps == 0 or min_steps == 999999:
        return []

    barrier_history = []
    for step in range(min_steps):
        step_energies = [energies_per_image[img_idx][step] for img_idx in range(len(img_dirs))]
        ref_e = step_energies[0]
        barrier = max(step_energies) - ref_e
        barrier_history.append((step + 1, step_energies, barrier))

    return barrier_history


def monitor_and_early_stop_neb(path_dir, path_jid, log, check_interval=20):
    """监督单段 NEB，若连续 10 步能垒波动 < 0.002 eV 则自动早停"""
    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 启动 NEB 监督 (Job ID: {path_jid}, 早停判定: 连续 10 步 ΔE < 0.002 eV)...\n")
    log.flush()

    while True:
        sq = subprocess.run(["squeue", "-j", str(path_jid)], capture_output=True, text=True)
        is_running = str(path_jid) in sq.stdout

        history = get_current_neb_barrier_history(path_dir)
        if len(history) >= 10:
            last_10_barriers = [h[2] for h in history[-10:]]
            fluctuation = max(last_10_barriers) - min(last_10_barriers)

            if fluctuation < 0.002:
                log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [🎯 早停触发] 连续 10 步能垒极差波动为 {fluctuation:.5f} eV (< 0.002 eV)！\n")
                log.write(f"    当前最优平稳能垒: {last_10_barriers[-1]:.4f} eV。正在终止当前作业 (scancel {path_jid})...\n")
                log.flush()
                subprocess.run(["scancel", str(path_jid)])
                time.sleep(5)
                return history[-1]

        if not is_running:
            log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] NEB 作业 {path_jid} 已从队列退出。\n")
            log.flush()
            if history:
                return history[-1]
            return None

        time.sleep(check_interval)


def merge_multi_stage_trajectories(stage_dirs, output_traj_file):
    """将多段 NEB 各段生成的 POSCAR_traj 合并为单一大轨迹 POSCAR_traj_all"""
    all_blocks = []
    base_header = []

    for idx, s_dir in enumerate(stage_dirs):
        # 确保各段生成了局部轨迹
        orig = Path.cwd()
        os.chdir(s_dir)
        conv.run_neb_traj_workflow()
        os.chdir(orig)

        traj_f = s_dir / "POSCAR_traj"
        if not traj_f.exists():
            continue

        with open(traj_f, 'r', encoding='utf-8') as f:
            content = f.read()

        # 分割各镜像帧（每帧以 direct 或 cartesian 结构组织）
        # 简单按两端结构切分或者保留原子并按段合并
        atoms_list = ase_read(str(traj_f), index=":")
        if not atoms_list:
            continue

        # 第 2 段及以后跳过第 0 帧（与上一段的终点完全重合）
        start_frame = 1 if idx > 0 else 0
        for atom_frame in atoms_list[start_frame:]:
            all_blocks.append(atom_frame)

    if all_blocks:
        ase_write(str(output_traj_file), all_blocks, format="vasp", direct=True)
        return True
    return False


def _daemon_multi_neb_loop(root_dir, state_names, stage_tuples, spring_val, nsw_val, interp_method, log_file):
    """后台多段流水线总督"""
    with open(log_file, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [VASPFLOW 多段链式 NEB 守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    规划阶段序列: {' -> '.join(state_names)}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        # 阶段 1: 确保所有端点状态优化收敛
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 1: 正在等待各端点态 (IS/TS.../FS) 结构弛豫收敛...\n")
        log.flush()

        for sname in state_names:
            s_dir = root_dir / sname
            has_c, reached = check_relaxation_converged(s_dir)
            if not has_c:
                log.write(f"[-] [熔断终止] 端点 {sname} 未能生成有效 CONTCAR！流程安全退出。\n")
                log.flush()
                return

        stage_results = []
        stage_dirs = []

        # 阶段 2: 链式推进各段 NEB
        for seg_idx, (st_start, st_end) in enumerate(stage_tuples):
            seg_name = f"{st_start}_{st_end}_path"
            path_dir = root_dir / seg_name
            stage_dirs.append(path_dir)

            log.write(f"\n{'-' * 70}\n")
            log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 🚀 正在启动第 {seg_idx + 1}/{len(stage_tuples)} 段 NEB: [{st_start} -> {st_end}]\n")
            log.flush()

            # 构筑临时两端接口并调用 neb2
            path_dir.mkdir(exist_ok=True)
            run_neb2_workflow(
                args=[str(root_dir)],
                auto_mode=True,
                n_replicas=7,
                interp_method=interp_method,
                spring_val=spring_val,
                nsw_val=nsw_val
            )

            # 更新两端真实初末态 CONTCAR 资产
            is_c = root_dir / st_start / "CONTCAR"
            fs_c = root_dir / st_end / "CONTCAR"
            if is_c.exists() and fs_c.exists():
                shutil.copy2(is_c, path_dir / "00" / "POSCAR")
                img_dirs = sorted([d for d in path_dir.iterdir() if d.is_dir() and re.match(r'^\d\d$', d.name)])
                if img_dirs:
                    shutil.copy2(fs_c, path_dir / img_dirs[-1].name / "POSCAR")

            # 提交当前段计算
            neb_slurm = path_dir / "vasp_slurm.sh"
            if not neb_slurm.exists():
                log.write(f"[-] 错误: {path_dir}/vasp_slurm.sh 不存在，中止。\n")
                log.flush()
                return

            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=path_dir, capture_output=True, text=True)
            path_jid = parse_job_id(res.stdout)
            if not path_jid:
                log.write(f"[-] 提交失败: {res.stderr}\n")
                log.flush()
                return

            log.write(f"    [+] 作业已提交: Job ID {path_jid}，进入平稳能垒监督...\n")
            log.flush()

            # 动态能垒监督与早停
            best_stat = monitor_and_early_stop_neb(path_dir, path_jid, log, check_interval=20)
            stage_results.append((seg_name, best_stat))

        # 阶段 3: 归档数据大表与多段轨迹融合
        log.write(f"\n{'=' * 85}\n")
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 3: 生成综合收敛大表与融合完整长程迁移轨迹...\n")
        log.flush()

        # 生成 MULTI_NEB_REPORT.txt
        report_file = root_dir / "MULTI_NEB_REPORT.txt"
        with open(report_file, "w", encoding="utf-8") as rf:
            rf.write("=" * 95 + "\n")
            rf.write(f" 🧭 VASPFLOW 多段链式 NEB 综合跃迁势垒报告 ({time.strftime('%Y-%m-%d %H:%M:%S')})\n")
            rf.write("=" * 95 + "\n\n")

            all_max_barriers = []
            for sname, stat in stage_results:
                rf.write(f"▶ 阶段区间: [{sname}]\n")
                if stat:
                    step, e_list, barrier = stat
                    all_max_barriers.append(barrier)
                    rf.write(f"  • 锁定最优步数 : Step {step}\n")
                    rf.write(f"  • 有效活化能垒 : {barrier:.4f} eV\n")
                    rf.write("  • 路径各点能量 : " + " -> ".join([f"{e:.4f}" for e in e_list]) + " (eV)\n")
                else:
                    rf.write("  • 状态         : 未能成功提取收敛能垒数据\n")
                rf.write("-" * 95 + "\n")

            if all_max_barriers:
                rf.write(f"\n🏆 全程决速步能垒 (Rate-Determining Barrier): {max(all_max_barriers):.4f} eV\n")
            rf.write("=" * 95 + "\n")

        log.write(f"    [+] 综合分析报告已保存至: {report_file.resolve()}\n")

        # 合并生成多段拼接长轨迹 POSCAR_traj_all
        final_traj = root_dir / "POSCAR_traj_all"
        if merge_multi_stage_trajectories(stage_dirs, final_traj):
            log.write(f"    [+] 全程连续结构迁移长轨迹已合成导出: {final_traj.resolve()}\n")

        log.write(f"\n🎉 多段链式 NEB 全流程已全部执行完成！\n")
        log.write(f"{'=' * 85}\n")
        log.flush()


def run_multi_neb_workflow(args=None):
    """🚀 VASPFLOW 多段连续跳转 NEB 自动化构建与监督总控台"""
    root_dir = Path(".").resolve()
    log_file = root_dir / "multi_neb_daemon.log"

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW 多段连续跃迁 NEB 流水线 (A -> B -> C ... 多位点智能解耦与平稳早停)")
    print("=" * 90)

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构操作强依赖 ASE 库，请先安装: pip install ase")
        return

    src_structure = root_dir / "CONTCAR" if (root_dir / "CONTCAR").exists() and (root_dir / "CONTCAR").stat().st_size > 0 else root_dir / "POSCAR"
    if not src_structure.exists() or src_structure.stat().st_size == 0:
        print("[-] 错误: 当前目录下未检测到有效 POSCAR 或 CONTCAR！")
        return

    print(f"[*] 成功提取构型母版: {src_structure.name}")
    atoms = ase_read(str(src_structure))
    chemical_symbols = atoms.get_chemical_symbols()
    unique_elements = sorted(list(set(chemical_symbols)))

    print(f"当前晶胞包含元素列表: {', '.join(unique_elements)}")
    while True:
        target_el = input("\n[?] 1. 请输入准备进行长程多段迁移的目标元素符号 (如 Na): ").strip()
        if target_el in unique_elements:
            break
        print(f"[-] 错误: 元素 '{target_el}' 不存在于晶格中，请重新输入。")

    el_indices = [idx for idx, sym in enumerate(chemical_symbols) if sym == target_el]
    total_count = len(el_indices)
    print(f"  [+] 锁定元素 【{target_el}】 (局部坐标序号范围: 1 - {total_count})")

    # 依次输入迁移位点（>=3 个）
    while True:
        pts_raw = input(f"[?] 2. 请输入连续迁移点位局部序号 (至少 3 个点，按迁移顺序用空格隔开，如 1 5 12): ").strip()
        pts = [int(x) for x in re.findall(r'\d+', pts_raw)]
        if len(pts) >= 3 and all(1 <= p <= total_count for p in pts) and len(set(pts)) == len(pts):
            break
        print("[-] 错误: 必须输入至少 3 个互不相同且在有效范围内的点位序号！")

    # 命名中间态
    state_names = []
    if len(pts) == 3:
        state_names = ["IS", "TS", "FS"]
    else:
        state_names = ["IS"] + [f"TS_{i+1}" for i in range(len(pts) - 2)] + ["FS"]

    stage_tuples = []
    for i in range(len(state_names) - 1):
        stage_tuples.append((state_names[i], state_names[i+1]))

    print(f"\n[+] 状态拓扑链拆解完毕:")
    for sname, pt_idx in zip(state_names, pts):
        print(f"    • 构型 [{sname:^6s}]: 保留位点 #{pt_idx}，剔除其余所有指定位点")
    print(f"    • 规划路径分段: {' -> '.join([f'[{a}-{b}]' for a, b in stage_tuples])}")

    # 插值算法与动力学参数
    print("\n" + "-" * 70)
    print(" 🕹️  NEB 动力学参数控制")
    choice = input("  [?] 插值算法方案选择 ([1] Linear / [2] IDPP, 回车默认 1): ").strip() or "1"
    interp_method = 'idpp' if choice == '2' else 'linear'

    try:
        spring_val = float(input("  [?] 弹簧力常量 SPRING (回车默认 -5.0): ").strip() or -5.0)
    except ValueError:
        spring_val = -5.0

    try:
        nsw_val = int(input("  [?] 最大离子弛豫步数 NSW (回车默认 500): ").strip() or 500)
    except ValueError:
        nsw_val = 500
    print("-" * 70)

    # 继承母版 INCAR 特征
    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    if (root_dir / "INCAR").exists():
        try:
            with open(root_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() == 'ISPIN' and v == '2':
                            parent_has_spin = True
        except Exception:
            pass

    grid = get_fft_grid_from_outcar(".")

    # 生成 IS, TS..., FS 文件夹及结构
    global_pts = [el_indices[p - 1] for p in pts]
    job_ids = {}

    print("\n[*] 正在生成各端点文件夹并按序提交优化计算...")
    for s_idx, (sname, current_global) in enumerate(zip(state_names, global_pts)):
        s_dir = root_dir / sname
        s_dir.mkdir(exist_ok=True)

        # 剔除本状态以外的所有候选迁移原子（空位互斥构建）
        other_globals = [g for g in global_pts if g != current_global]
        st_atoms = atoms.copy()
        del st_atoms[sorted(other_globals, reverse=True)]

        ase_write(str(s_dir / "POSCAR"), st_atoms, format="vasp", direct=True)

        if (root_dir / "INCAR").exists():
            shutil.copy2(root_dir / "INCAR", s_dir / "INCAR")
        if (root_dir / "vasp_slurm.sh").exists():
            shutil.copy2(root_dir / "vasp_slurm.sh", s_dir / "vasp_slurm.sh")

        subprocess.run(['vaspkit'], cwd=s_dir, input="103\n", text=True, capture_output=True)
        subprocess.run(['vaspkit'], cwd=s_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)

        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(s_dir / "POSCAR")
        overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 2, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
        to_disable = ["IMAGES", "SPRING", "LCLIMB", "IOPT", "ICHAIN", "POTIM"]

        if parent_has_spin and not p_only_metals:
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name=f"MULTI-{sname}", u_dict=shared_u_dict)
            overrides.update({'ISPIN': 2, 'MAGMOM': mag_str})
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        else:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

        if grid:
            overrides.update(grid)
        smart_modify_incar(s_dir / "INCAR", overrides, to_disable)

        # 按顺序提交 IS -> TS... -> FS
        if (s_dir / "vasp_slurm.sh").exists():
            res = subprocess.run(["sbatch", "vasp_slurm.sh"], cwd=s_dir, capture_output=True, text=True)
            jid = parse_job_id(res.stdout)
            job_ids[sname] = jid
            print(f"  [√] 状态 【{sname}】 构筑完毕并提交集群 -> Job ID: {jid}")

    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== 多段链式 NEB 自动化流水线启动 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"端点任务: {job_ids}\n")

    print("\n" + "-" * 90)
    print("  🚀 全量端点状态计算已按序派发！守护进程将自动执行：")
    print("      1. 等待全部端点优化收敛，校验有效 CONTCAR 资产；")
    print("      2. 依次生成多段 NEB 计算域并派发寻径作业；")
    print("      3. 动态监督势垒：连续 10 步波动 < 0.002 eV 自动早停并进入下一段；")
    print("      4. 全部完结后在根目录导出 【MULTI_NEB_REPORT.txt】 及缝合长轨迹 【POSCAR_traj_all】。")
    print(f"  📄 实时守护日志记录在: ./{log_file.name}")
    print("  💡 控制权已释放，您可以继续在此窗口进行其他操作。")
    print("-" * 90)

    try:
        pid = os.fork()
        if pid > 0:
            print(f"[√] 后台守护进程注入成功 (Daemon PID: {pid})！退出当前前台会话。\n")
            return
    except OSError as e:
        print(f"[-] Fork 失败，回退至前台执行: {e}")
        _daemon_multi_neb_loop(root_dir, state_names, stage_tuples, spring_val, nsw_val, interp_method, log_file)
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
    with open(os.devnull, 'r') as devnull_r, open(log_file, 'a') as devnull_w:
        os.dup2(devnull_r.fileno(), sys.stdin.fileno())
        os.dup2(devnull_w.fileno(), sys.stdout.fileno())
        os.dup2(devnull_w.fileno(), sys.stderr.fileno())

    _daemon_multi_neb_loop(root_dir, state_names, stage_tuples, spring_val, nsw_val, interp_method, log_file)
    sys.exit(0)