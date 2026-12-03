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
from ui import TaskSubmitter, job_is_running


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


def _ionic_steps_and_nsw(folder):
    """返回 (已完成的离子步数, NSW)；读不到时给 (0, None)。"""
    folder = Path(folder)
    nsw = None
    try:
        for line in (folder / "INCAR").read_text(encoding="utf-8", errors="ignore").splitlines():
            clean = line.split("#")[0].split("!")[0]
            if "=" not in clean:
                continue
            k, v = map(str.strip, clean.split("=", 1))
            if k.upper() == "NSW":
                m = re.match(r"\s*([-+]?\d+)", v)
                if m:
                    nsw = int(m.group(1))
    except OSError:
        return 0, None
    steps = 0
    try:
        for line in (folder / "OSZICAR").read_text(encoding="utf-8", errors="ignore").splitlines():
            if re.match(r"^\s*\d+\s+F=", line):
                steps += 1
    except OSError:
        return 0, nsw
    return steps, nsw


def wait_until_job_ends(job_id, interval=20):
    while job_is_running(job_id):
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
        is_running = job_is_running(path_jid)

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

    for idx, s_dir in enumerate(stage_dirs):
        orig = Path.cwd()
        os.chdir(s_dir)
        conv.run_neb_traj_workflow()
        os.chdir(orig)

        traj_f = s_dir / "POSCAR_traj"
        if not traj_f.exists():
            continue

        atoms_list = ase_read(str(traj_f), index=":")
        if not atoms_list:
            continue

        start_frame = 1 if idx > 0 else 0
        for atom_frame in atoms_list[start_frame:]:
            all_blocks.append(atom_frame)

    if all_blocks:
        ase_write(str(output_traj_file), all_blocks, format="vasp", direct=True)
        return True
    return False


def _daemon_multi_neb_loop(root_dir, state_names, stage_tuples, spring_val, nsw_val, interp_method, log_file_path=None):
    """后台多段流水线总督"""
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [VASPFLOW 多段链式 NEB 守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    规划阶段序列: {' -> '.join(state_names)}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        # 阶段 1: 确保所有端点状态优化收敛
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 阶段 1: 正在等待各端点态 (IS/TS.../FS) 结构弛豫收敛...\n")
        log.flush()

        force = os.environ.get("VASPFLOW_NEB_FORCE", "").strip() in ("1", "true", "yes", "y")
        for sname in state_names:
            s_dir = root_dir / sname
            waited = 0
            warned = False
            while True:
                has_c, reached = check_relaxation_converged(s_dir)
                if has_c and reached:
                    log.write(f"[√] 端点 [{sname}] 已收敛（reached required accuracy）\n")
                    log.flush()
                    break

                if has_c and not reached:
                    # CONTCAR 有了但没收敛：先看离子步是否已经用尽 NSW
                    steps, nsw = _ionic_steps_and_nsw(s_dir)
                    if not warned:
                        log.write(f"[!] 端点 [{sname}] 尚未收敛"
                                  f"（离子步 {steps}/{nsw}），暂停推进等待收敛\n")
                        log.flush()
                        warned = True
                    if nsw is not None and steps >= nsw:
                        msg = (f"端点 [{sname}] 用尽 NSW={nsw} 仍未收敛，"
                               f"不能用它做 NEB 端点。请提高 NSW 后重跑该端点。")
                        if force:
                            log.write(f"[!] {msg}（已设置 VASPFLOW_NEB_FORCE，强行继续）\n")
                            log.flush()
                            break
                        log.write(f"[-] {msg}\n")
                        log.write("[-] 流水线已停止：等该端点收敛后重跑 `neb multi` 即可续算。\n")
                        log.flush()
                        return

                waited += 20
                if waited % 600 == 0:
                    log.write(f"[…] 仍在等待端点 [{sname}] 收敛（已等 {waited // 60} 分钟）\n")
                    log.flush()
                time.sleep(20)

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

            path_dir.mkdir(parents=True, exist_ok=True)

            # 显式指定本段的起止结构，并让 neb2 直接输出到本段目录；
            # 否则 neb2 会写死到共享的 root/path/，与本段的 path_dir 失配。
            is_struct = root_dir / st_start / "CONTCAR"
            if not is_struct.exists() or is_struct.stat().st_size == 0:
                is_struct = root_dir / st_start / "POSCAR"
            fs_struct = root_dir / st_end / "CONTCAR"
            if not fs_struct.exists() or fs_struct.stat().st_size == 0:
                fs_struct = root_dir / st_end / "POSCAR"

            if not is_struct.exists() or not fs_struct.exists():
                log.write(f"[-] 错误: 段 [{st_start} -> {st_end}] 缺少有效的端点结构，中止。\n")
                log.flush()
                return

            run_neb2_workflow(
                args=[str(root_dir)],
                auto_mode=True,
                n_replicas=7,
                interp_method=interp_method,
                spring_val=spring_val,
                nsw_val=nsw_val,
                out_dir=str(path_dir),
                is_path=str(is_struct),
                fs_path=str(fs_struct)
            )

            neb_slurm = path_dir / "vasp_slurm.sh"
            if not neb_slurm.exists():
                log.write(f"[-] 错误: {path_dir}/vasp_slurm.sh 不存在，中止。\n")
                log.flush()
                return

            path_jid = TaskSubmitter.submit_job(path_dir, "vasp_slurm.sh", desc=seg_name, verbose=False)
            if not path_jid:
                log.write(f"[-] 提交失败，中止流水线。\n")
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

        final_traj = root_dir / "POSCAR_traj_all"
        if merge_multi_stage_trajectories(stage_dirs, final_traj):
            log.write(f"    [+] 全程连续结构迁移长轨迹已合成导出: {final_traj.resolve()}\n")

        log.write(f"\n🎉 多段链式 NEB 全流程已全部执行完成！\n")
        log.write(f"{'=' * 85}\n")
        log.flush()


def build_shared_endpoint_base(atoms, global_pts):
    """按统一锚点构造所有端点共用的基底结构。

    多段 NEB 的每个状态必须是"同一批原子、只有迁移原子位置不同"。旧实现为
    每个状态删除不同的位点集合，导致迁移原子落在不同的数组槽位；而 neb2 是
    按索引插值的，于是它会把不同物理原子配对，静默生成错误的路径与势垒。

    这里改为：固定一个锚点原子（取全局索引最小者），一次性删掉其余所有目标
    位点，得到所有状态共用的 base。

    返回 (base_atoms, anchor_slot)，anchor_slot 是锚点原子在 base 中的数组下标。
    """
    anchor_global = min(global_pts)
    other_globals = [g for g in global_pts if g != anchor_global]
    base_atoms = atoms.copy()
    del base_atoms[sorted(other_globals, reverse=True)]
    anchor_slot = anchor_global - sum(1 for g in other_globals if g < anchor_global)
    return base_atoms, anchor_slot


def build_endpoint_structure(atoms, base_atoms, anchor_slot, target_global):
    """把统一基底的锚点原子移动到 target_global 的坐标，得到单个端点结构。"""
    st_atoms = base_atoms.copy()
    positions = st_atoms.get_positions().copy()
    positions[anchor_slot] = atoms.get_positions()[target_global]
    st_atoms.set_positions(positions)
    return st_atoms


def run_multi_neb_workflow(args=None):
    """🚀 VASPFLOW 多段连续跳转 NEB 自动化构建与监督总控台"""
    base_dir = Path(".").resolve()

    # 工作目录：neb multi [文件夹名]，省略时用 neb_multi
    work_name = "neb_multi"
    for a in (args or []):
        if a.startswith("--name="):
            work_name = a.split("=", 1)[1].strip() or work_name
        elif not a.startswith("-") and a.strip():
            work_name = a.strip()
            break
    work_dir = base_dir / work_name
    work_dir.mkdir(parents=True, exist_ok=True)
    root_dir = work_dir                      # 之后所有产物都写进这里
    log_file = root_dir / "multi_neb_daemon.log"

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW 多段连续跃迁 NEB 流水线 (A -> B -> C ... 多位点智能解耦与平稳早停)")
    print("=" * 90)
    print(f"[*] 工作目录: {work_dir}")

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构操作强依赖 ASE 库，请先安装: pip install ase")
        return

    src_structure = base_dir / "CONTCAR" if (base_dir / "CONTCAR").exists() and (base_dir / "CONTCAR").stat().st_size > 0 else base_dir / "POSCAR"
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

    while True:
        pts_raw = input(f"[?] 2. 请输入连续迁移点位局部序号 (至少 3 个点，按迁移顺序用空格隔开，如 1 5 12): ").strip()
        pts = [int(x) for x in re.findall(r'\d+', pts_raw)]
        if len(pts) >= 3 and all(1 <= p <= total_count for p in pts) and len(set(pts)) == len(pts):
            break
        print("[-] 错误: 必须输入至少 3 个互不相同且在有效范围内的点位序号！")

    state_names = ["IS"] + [f"TS_{i+1}" for i in range(len(pts) - 2)] + ["FS"]
    stage_tuples = [(state_names[i], state_names[i+1]) for i in range(len(state_names) - 1)]

    print(f"\n[+] 状态拓扑链拆解完毕:")
    for sname, pt_idx in zip(state_names, pts):
        print(f"    • 构型 [{sname:^6s}]: 保留位点 #{pt_idx}，剔除其余所有指定位点")
    print(f"    • 规划路径分段: {' -> '.join([f'[{a}-{b}]' for a, b in stage_tuples])}")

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

    parent_has_spin = False
    shared_u_dict = {el: data['u_default'] for el, data in TM_DATA.items()}
    if (base_dir / "INCAR").exists():
        try:
            with open(base_dir / "INCAR", 'r', encoding='utf-8', errors='ignore') as f:
                for line in f:
                    line_clean = line.split('#')[0].split('!')[0].strip()
                    if '=' in line_clean:
                        k, v = map(str.strip, line_clean.split('=', 1))
                        if k.upper() != 'ISPIN':
                            continue
                        # v 常写成 "2               (Spin polarised DFT)"，
                        # 直接拿整串比较会永远不等 -> 误判成非自旋体系
                        m_spin = re.match(r'\s*([-+]?\d+)', v)
                        if m_spin and int(m_spin.group(1)) == 2:
                            parent_has_spin = True
        except Exception:
            pass

    grid = get_fft_grid_from_outcar(str(base_dir))
    global_pts = [el_indices[p - 1] for p in pts]
    job_queue = []

    # 所有端点共用同一基底与同一锚点原子，确保各端点的原子数组顺序一致
    base_atoms, anchor_slot = build_shared_endpoint_base(atoms, global_pts)

    print("\n[*] 正在生成各端点文件夹并按序提交优化计算...")
    print(f"    [索引对齐] 统一迁移原子锚点: 全局 #{min(global_pts) + 1} (数组槽位 {anchor_slot})；"
          f"各端点仅该原子位置不同，其余原子顺序完全一致。")
    for s_idx, (sname, current_global) in enumerate(zip(state_names, global_pts)):
        s_dir = root_dir / sname
        s_dir.mkdir(exist_ok=True)

        st_atoms = build_endpoint_structure(atoms, base_atoms, anchor_slot, current_global)

        ase_write(str(s_dir / "POSCAR"), st_atoms, format="vasp", direct=True)

        if (base_dir / "INCAR").exists():
            shutil.copy2(base_dir / "INCAR", s_dir / "INCAR")
        if (base_dir / "vasp_slurm.sh").exists():
            shutil.copy2(base_dir / "vasp_slurm.sh", s_dir / "vasp_slurm.sh")

        subprocess.run(['vaspkit'], cwd=s_dir, input="103\n", text=True, capture_output=True)
        subprocess.run(['vaspkit'], cwd=s_dir, input="102\n1\n1 1 1\n", text=True, capture_output=True)

        p_elements, p_counts, p_has_tm, _, p_only_metals = parse_poscar(s_dir / "POSCAR")
        overrides = {'IBRION': 2, 'NSW': 500, 'ISIF': 2, 'EDIFF': "1E-05", 'EDIFFG': "-3E-02"}
        to_disable = ["IMAGES", "SPRING", "LCLIMB", "IOPT", "ICHAIN", "POTIM"]

        if parent_has_spin and not p_only_metals:
            mag_str, ldaul, ldauu, ldauj = setup_magmom_and_u(p_elements, p_counts, p_has_tm, context_name=f"MULTI-{sname}", u_dict=shared_u_dict)
            overrides['ISPIN'] = 2
            # 无过渡金属时 helper 返回空串，绝不能写出无值的 MAGMOM 行
            if mag_str:
                overrides['MAGMOM'] = mag_str
            if p_has_tm:
                overrides.update({'LDAU': ".TRUE.", 'LDAUTYPE': 2, 'LDAUL': ldaul, 'LDAUU': ldauu, 'LDAUJ': ldauj})
        else:
            overrides['ISPIN'] = 1
            to_disable.extend(['MAGMOM', 'LDAU', 'LDAUTYPE', 'LDAUL', 'LDAUU', 'LDAUJ'])

        if grid:
            overrides.update(grid)
        smart_modify_incar(s_dir / "INCAR", overrides, to_disable)

        job_queue.append((sname, s_dir, f"Endpoint-{sname}"))

    # 统一批量提交各端点任务 (收归至 TaskSubmitter)
    submitted_records = TaskSubmitter.submit_batch(job_queue, "vasp_slurm.sh")
    if not submitted_records:
        print("[-] 提示: 没有任务被成功提交。")
        return

    job_ids = {name: jid for name, _, jid in submitted_records}
    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== 多段链式 NEB 自动化流水线启动 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"端点任务: {job_ids}\n")

    print("\n" + "-" * 90)
    print("  🚀 全量端点状态计算已按序派发！守护进程将自动执行：")
    print("      1. 等待全部端点优化收敛，校验有效 CONTCAR 资产；")
    print("      2. 依次生成多段 NEB 计算域并派发寻径作业；")
    print("      3. 动态监督势垒：连续 10 步波动 < 0.002 eV 自动早停并进入下一段；")
    print(f"      4. 全部完结后在 {work_name}/ 下导出 【MULTI_NEB_REPORT.txt】 及缝合长轨迹 【POSCAR_traj_all】。")
    print(f"  📄 实时守护日志记录在: {work_name}/{log_file.name}")
    print("  💡 控制权已释放，您可以继续在此窗口进行其他操作。")
    print("-" * 90)

    # 统一后台双重 fork 注入 (收归至 TaskSubmitter)
    TaskSubmitter.daemonize(
        _daemon_multi_neb_loop,
        root_dir,
        state_names,
        stage_tuples,
        spring_val,
        nsw_val,
        interp_method,
        log_file=log_file
    )