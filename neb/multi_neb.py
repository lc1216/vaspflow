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
        if not Path(s_dir).is_dir():
            continue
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


def detect_node_resources():
    """检测本节点 CPU 核数与 GPU 数量 -> dict(cores, gpus, gpu_model, node)。"""
    import subprocess
    cores = os.cpu_count() or 1
    gpus, gpu_model, node = 0, "", ""
    try:
        node = subprocess.run(["hostname", "-s"], capture_output=True,
                              text=True, timeout=10).stdout.strip()
    except Exception:
        node = ""
    try:
        out = subprocess.run(["scontrol", "show", "node", node or "localhost"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"CPUTot=(\d+)", out)
        if m:
            cores = max(cores, int(m.group(1)))
        m = re.search(r"Gres=([^\s]*)", out)
        if m:
            mg = re.search(r"gpu:([^:]+):(\d+)", m.group(1))
            if mg:
                gpu_model, gpus = mg.group(1), int(mg.group(2))
            else:
                mg = re.search(r"gpu:(\d+)", m.group(1))
                if mg:
                    gpus = int(mg.group(1))
    except Exception:
        pass
    return {"cores": cores, "gpus": gpus, "gpu_model": gpu_model, "node": node}


def recommend_neb_layout(n_conf, cores, gpus):
    """给出推荐配置：每构型 1 rank，GPU 尽量每构型 1 张，CPU 平均分。"""
    ranks = max(1, n_conf)
    gpu_use = min(gpus, ranks) if gpus > 0 else 0
    cpt = max(1, cores // ranks) if cores else 1
    return {"ntasks": ranks, "cpus_per_task": cpt, "gpus": gpu_use}


def retune_slurm_script(script, ntasks, cpus_per_task=None, gpus=None, cores=None, mem_gb=None):
    """把 vasp_slurm.sh 的资源行改成给定配置。

    关键点：Slurm 里 `-n` / `--ntasks`（总任务数）优先于 `--ntasks-per-node`，
    脚本里若残留多个 tasks 行，会被旧值覆盖。所以这里**删掉所有** tasks 相关行，
    再插入唯一一条规范行；cpus-per-task 与 gres 同理。
    """
    script = Path(script)
    if not script.is_file():
        return False
    lines = script.read_text(encoding="utf-8", errors="ignore").splitlines()

    pat_ntasks = re.compile(r"^\s*#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\b")
    pat_cpus = re.compile(r"^\s*#SBATCH\s+(?:--cpus-per-task|-c)\b")
    pat_gres = re.compile(r"^\s*#SBATCH\s+--gres\b")
    pat_mem = re.compile(r"^\s*#SBATCH\s+(?:--mem\b|--mem-per-cpu\b)")

    out, insert_at = [], None
    for line in lines:
        if pat_ntasks.match(line) or pat_cpus.match(line) or pat_gres.match(line) or pat_mem.match(line):
            if insert_at is None:
                insert_at = len(out)          # 记住第一条资源行的位置
            continue                          # 全部丢弃，稍后统一插入
        # mpirun：核数统一成 $SLURM_NTASKS，并改成「每 rank 绑一张卡」的包装。
        # 脚本级 export 只执行一次、被所有 rank 继承 -> 全挤 device 0（GPU0 显存爆满、其它卡空闲）。
        if re.match(r"^\s*(mpirun|srun)\b", line):
            mm = re.search(r"(>\s*\S+)\s*$", line)
            redir = f" {mm.group(1)}" if mm else ""
            m_exe = re.search(r"(\$\{?VASP_EXE\}?|/\S*vasp\S*)", line)
            exe = m_exe.group(1) if m_exe else "$VASP_EXE"
            if gpus:
                out.append('echo "MPI ranks (SLURM_NTASKS): $SLURM_NTASKS, GPUs: '
                           '${SLURM_GPUS_ON_NODE:-1}"')
                out.append("mpirun -np $SLURM_NTASKS bash -c "
                           "'export CUDA_VISIBLE_DEVICES=$(( ${OMPI_COMM_WORLD_LOCAL_RANK:-0} "
                           "% ${SLURM_GPUS_ON_NODE:-1} )); exec " + exe + "'" + redir)
            else:
                out.append('echo "MPI ranks (SLURM_NTASKS): $SLURM_NTASKS"')
                out.append(f"mpirun -np $SLURM_NTASKS {exe}{redir}")
            continue
        # VASP_EXE 必须 export：mpirun 的 bash -c 子进程要靠环境变量拿到它
        if re.match(r"^\s*VASP_EXE\s*=", line) and not line.lstrip().startswith("export"):
            out.append(re.sub(r"^(\s*)VASP_EXE\s*=", r"\1export VASP_EXE=", line))
            continue
        # OMP 线程跟随 SLURM_CPUS_PER_TASK
        if re.match(r"^\s*export\s+OMP_NUM_THREADS", line) and cpus_per_task:
            out.append("export OMP_NUM_THREADS=${SLURM_CPUS_PER_TASK:-%d}" % cpus_per_task)
            continue
        out.append(line)

    block = [f"#SBATCH --ntasks-per-node={ntasks}"]
    if cpus_per_task:
        block.append(f"#SBATCH --cpus-per-task={cpus_per_task}")
    if gpus:
        block.append(f"#SBATCH --gres=gpu:{gpus}")
    if mem_gb:
        block.append(f"#SBATCH --mem={int(mem_gb)}G")

    if insert_at is None:
        # 没有资源行：插到最后一个 #SBATCH 之后
        last = max((i for i, l in enumerate(out) if l.startswith("#SBATCH")), default=0)
        insert_at = last + 1
    out[insert_at:insert_at] = block

    script.write_text("\n".join(out) + "\n", encoding="utf-8")
    return True


def retune_endpoints(root_dir, gpus=0, cpus_per_task=None, cores=None):
    """把端点目录（IS/TS_n/FS）的 vasp_slurm.sh 调成结构优化的资源设置。

    端点是一次普通弛豫（不含 IMAGES），所以 ntasks 不必受 IMAGES 约束：
    默认 1 rank / GPU，CPU 线程按用户设置；保证 ntasks × cpt ≤ 节点核数。
    """
    root_dir = Path(root_dir)
    names = [n for n in ("IS", "FS") ] + sorted(
        (p.name for p in root_dir.glob("TS_*") if p.is_dir()),
        key=lambda s: (len(s), s))
    done = []
    for name in names:
        script = root_dir / name / "vasp_slurm.sh"
        if not script.is_file():
            continue
        ntasks = max(1, gpus if gpus else min(2, cores or 2))
        cpt = max(1, cpus_per_task or ((cores // ntasks) if cores else 32))
        if cores:
            cpt = min(cpt, max(1, cores // ntasks))
        if retune_slurm_script(script, ntasks, cpt, gpus or None):
            done.append((name, ntasks, cpt, gpus))
    return done


def retune_existing_scripts(root_dir, images_count=None, gpus=None, cpus_per_task=None,
                            cores=None, mem_gb=None, log=print):
    """把 root_dir 下已有 NEB 路径目录（*_path）的脚本改成合适配置。"""
    root_dir = Path(root_dir)
    done = []
    for path_dir in sorted(root_dir.glob("*_path")):
        script = path_dir / "vasp_slurm.sh"
        if not script.is_file():
            continue
        n_conf = None
        incar = path_dir / "INCAR"
        if incar.is_file():
            for line in incar.read_text(encoding="utf-8", errors="ignore").splitlines():
                clean = line.split("#")[0].strip()
                if clean.upper().startswith("IMAGES"):
                    m = re.search(r"=\s*(\d+)", clean)
                    if m:
                        n_conf = int(m.group(1))   # IMAGES 本身，不是 +2
        if n_conf is None:
            n_conf = images_count if images_count else None
        if not n_conf:
            continue
        cpt = cpus_per_task or (max(1, cores // n_conf) if cores else None)
        if retune_slurm_script(script, n_conf, cpt, gpus, cores, mem_gb=mem_gb):
            done.append((path_dir.name, n_conf, cpt, gpus))
    return done


def check_neb_script_layout(script, n_images):
    """检查 NEB 脚本的 rank 数是否合法（必须是 IMAGES 的整数倍）。

    VASP 实测规则：rank 数分给 IMAGES 个可动像，端点由主 rank 处理，
    所以 ntasks 必须是 IMAGES 的整数倍，给 IMAGES+2 会报 M_divide。
    -> (ok, ntasks, message)
    """
    script = Path(script)
    if not script.is_file():
        return False, None, "脚本不存在"
    text = script.read_text(encoding="utf-8", errors="ignore")
    ntasks = None
    m = re.search(r"#SBATCH\s+(?:--ntasks-per-node|--ntasks|-n)\s*=?\s*(\d+)", text)
    if m:
        ntasks = int(m.group(1))
    mp = re.search(r"mpirun\b[^\n]*?\s-(?:np|n)\s+(\d+)", text)
    hard = int(mp.group(1)) if mp else None
    if ntasks is None:
        return False, None, "脚本里没有 #SBATCH --ntasks-per-node"
    if hard is not None:
        return False, ntasks, f"mpirun 里写死了 -np {hard}（会覆盖 Slurm 分配），已改为 $SLURM_NTASKS 后重试"
    if ntasks < n_images:
        return False, ntasks, (f"ntasks={ntasks} < IMAGES({n_images})，VASP 至少需要 {n_images} 个 rank")
    if ntasks % n_images:
        return False, ntasks, (f"ntasks={ntasks} 不是 IMAGES({n_images}) 的整数倍 —— "
                               f"VASP 会报 'M_divide: can not subdivide {ntasks} nodes by {n_images}'")
    return True, ntasks, f"ntasks={ntasks} = IMAGES({n_images}) × {ntasks // n_images}"


def _state_sort_key(name):
    """IS < TS_1 < TS_2 < ... < FS 的排序键。"""
    if name == "IS":
        return (0, 0)
    if name == "FS":
        return (2, 0)
    m = re.match(r"^TS_(\d+)$", name)
    if m:
        return (1, int(m.group(1)))
    return (3, name)


def scan_existing_endpoints(*dirs):
    """在给定目录里找已存在的端点目录（IS / TS_n / FS），返回有序的 {name: Path}。"""
    pat = re.compile(r"^(IS|FS|TS_\d+)$")
    found = {}
    for base in dirs:
        if base is None:
            continue
        base = Path(base)
        if not base.is_dir():
            continue
        for child in base.iterdir():
            if child.is_dir() and pat.match(child.name) and child.name not in found:
                found[child.name] = child
    return {k: found[k] for k in sorted(found, key=_state_sort_key)}


def _endpoint_status(s_dir):
    """-> (has_contcar, converged, steps, nsw, last_mtime)。"""
    s_dir = Path(s_dir)
    has_c = (s_dir / "CONTCAR").is_file() and (s_dir / "CONTCAR").stat().st_size > 0
    _hc, reached = check_relaxation_converged(s_dir)
    steps, nsw = _ionic_steps_and_nsw(s_dir)
    mtime = 0.0
    for name in ("OSZICAR", "OUTCAR", "CONTCAR"):
        p = s_dir / name
        if p.is_file():
            mtime = max(mtime, p.stat().st_mtime)
    return has_c, reached, steps, nsw, mtime


def _ensure_endpoint_converged(s_dir, name, log, poll=20, idle_min=60):
    """等该端点收敛：
         已收敛                -> True
         NSW 用完仍不收敛       -> False（坚决不用它建过渡态）
         长时间没有任何输出更新 -> False（看起来没在算）
    """
    s_dir = Path(s_dir)
    idle_min = float(os.environ.get("VASPFLOW_NEB_IDLE_MIN", idle_min) or idle_min)
    if not s_dir.is_dir():
        log.write(f"[-] 端点目录不存在: {s_dir}\n"); log.flush()
        return False
    waited = 0
    last_size = -1
    idle = 0
    while True:
        has_c, reached, steps, nsw, mtime = _endpoint_status(s_dir)
        if reached:
            log.write(f"[√] 端点 [{name}] 已收敛（离子步 {steps}）\n")
            log.flush()
            return True
        if has_c and nsw is not None and steps >= nsw:
            log.write(f"[-] 端点 [{name}] 用尽 NSW={nsw} 仍未收敛 -> 不构建该段过渡态\n")
            log.flush()
            return False
        # 判断是否还在推进（OSZICAR 大小在变）
        try:
            size = (s_dir / "OSZICAR").stat().st_size if (s_dir / "OSZICAR").is_file() else 0
        except OSError:
            size = 0
        if size == last_size:
            idle += poll
        else:
            idle = 0
            last_size = size
        if idle >= idle_min * 60:
            log.write(f"[-] 端点 [{name}] 已有 {idle_min:.0f} 分钟没有任何输出更新，"
                      f"判定未在计算 -> 跳过依赖它的段（可用 VASPFLOW_NEB_IDLE_MIN 调整）\n")
            log.flush()
            return False
        waited += poll
        if waited % 600 == 0:
            state = "已生成 CONTCAR 但未收敛" if has_c else "尚未生成 CONTCAR"
            log.write(f"[…] 等待端点 [{name}] 收敛（{state}，离子步 {steps}"
                      f"{'/' + str(nsw) if nsw else ''}，已等 {waited // 60} 分钟）\n")
            log.flush()
        time.sleep(poll)


def _daemon_multi_neb_loop(root_dir, state_names, stage_tuples, spring_val, nsw_val, interp_method, log_file_path=None, neb_gpus=0, neb_cpt=None, neb_images=None):
    """后台多段流水线总督"""
    with open(log_file_path, "a", encoding="utf-8") as log:
        log.write(f"\n{'=' * 85}\n")
        log.write(f"⏱️  [VASPFLOW 多段链式 NEB 守护进程已激活] PID: {os.getpid()}\n")
        log.write(f"    规划阶段序列: {' -> '.join(state_names)}\n")
        log.write(f"{'=' * 85}\n")
        log.flush()

        # 每个端点是否收敛由「逐段门禁」在下面按段检查：
        # 只有某段两端的端点都收敛，才为这一段建 NEB；否则跳过该段。
        force = os.environ.get("VASPFLOW_NEB_FORCE", "").strip() in ("1", "true", "yes", "y")
        skipped_segments = []
        log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] 端点收敛情况：\n")
        for sname in state_names:
            has_c, reached, steps, nsw, _mt = _endpoint_status(root_dir / sname)
            flag = "已收敛" if reached else ("有 CONTCAR 未收敛" if has_c else "未生成 CONTCAR")
            log.write(f"    · {sname:<6s} {flag}（离子步 {steps}"
                      f"{'/' + str(nsw) if nsw else ''}）\n")
        log.flush()

        stage_results = []
        stage_dirs = []

        # 阶段 2: 链式推进各段 NEB
        for seg_idx, (st_start, st_end) in enumerate(stage_tuples):
            seg_name = f"{st_start}_{st_end}_path"
            path_dir = root_dir / seg_name

            # ---- 门禁：本段两端都必须结构优化完成 ----
            ok_a = _ensure_endpoint_converged(root_dir / st_start, st_start, log)
            if not ok_a and force:
                log.write(f"[!] 端点 [{st_start}] 未收敛，但 VASPFLOW_NEB_FORCE 已设置，强行继续\n")
                log.flush()
                ok_a = True
            ok_b = _ensure_endpoint_converged(root_dir / st_end, st_end, log)
            if not ok_b and force:
                log.write(f"[!] 端点 [{st_end}] 未收敛，但 VASPFLOW_NEB_FORCE 已设置，强行继续\n")
                log.flush()
                ok_b = True
            if not (ok_a and ok_b):
                miss = [n for n, ok in ((st_start, ok_a), (st_end, ok_b)) if not ok]
                log.write(f"[-] 跳过第 {seg_idx + 1} 段 [{st_start} -> {st_end}]："
                          f"端点 {', '.join(miss)} 未完成结构优化，不能构建过渡态\n")
                log.flush()
                skipped_segments.append(f"[{st_start} -> {st_end}]（缺 {', '.join(miss)}）")
                continue

            stage_dirs.append(path_dir)

            # 该段已有可用结果 -> 直接复用，不重复提交
            if path_dir.is_dir():
                try:
                    done_hist = get_current_neb_barrier_history(path_dir)
                except Exception:
                    done_hist = []
                if done_hist:
                    log.write(f"[√] 第 {seg_idx + 1} 段 [{st_start} -> {st_end}] 已有能垒数据，"
                              f"直接复用（{path_dir.name}）\n")
                    log.flush()
                    stage_results.append((seg_name, done_hist[-1]))
                    continue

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
                n_replicas=(int(neb_images) + 2) if neb_images else 7,
                interp_method=interp_method,
                spring_val=spring_val,
                nsw_val=nsw_val,
                out_dir=str(path_dir),
                is_path=str(is_struct),
                fs_path=str(fs_struct)
            )

            # 按「构型数 = IMAGES + 2」把新脚本的资源行改成合适配置
            if neb_gpus or neb_cpt:
                try:
                    retune_existing_scripts(root_dir, gpus=neb_gpus or None,
                                            cpus_per_task=neb_cpt,
                                            log=lambda *a, **k: None)
                    log.write(f"    [√] 已按构型数调整 {path_dir.name}/vasp_slurm.sh"
                              f"（gpu={neb_gpus or '-'}, cpus-per-task={neb_cpt}）\n")
                    log.flush()
                except Exception as exc:
                    log.write(f"    [!] 调整脚本失败: {exc}\n"); log.flush()

            neb_slurm = path_dir / "vasp_slurm.sh"
            # 提交前校验 rank 数与构型数的关系（7 个构型不能只给 5 个 rank）
            _n_conf = None
            _inc = path_dir / "INCAR"
            if _inc.is_file():
                for _l in _inc.read_text(encoding="utf-8", errors="ignore").splitlines():
                    _c = _l.split("#")[0].strip()
                    if _c.upper().startswith("IMAGES"):
                        _m = re.search(r"=\s*(\d+)", _c)
                        if _m:
                            _n_conf = int(_m.group(1))   # 规则是 IMAGES 的倍数
            if _n_conf:
                ok_layout, nt, msg = check_neb_script_layout(neb_slurm, _n_conf)
                log.write(f"    [{'√' if ok_layout else '!'}] {msg}\n")
                log.flush()
                if not ok_layout:
                    if "写死了" in msg:
                        # 已经自动修好 mpirun，再校验一次
                        ok2, nt2, msg2 = check_neb_script_layout(neb_slurm, _n_conf)
                        log.write(f"    [{'√' if ok2 else '!'}] 复检: {msg2}\n"); log.flush()
                        if not ok2:
                            skipped_segments.append(f"[{st_start} -> {st_end}]（{msg2}）")
                            continue
                    else:
                        skipped_segments.append(f"[{st_start} -> {st_end}]（{msg}）")
                        continue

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

            if skipped_segments:
                rf.write("\n⚠️  以下分段因端点未完成结构优化而被跳过（未构建过渡态）：\n")
                for s in skipped_segments:
                    rf.write(f"    · {s}\n")
                rf.write("    处理：把对应端点 NSW 调大后重跑，收敛后重新执行 neb multi 即可补齐。\n")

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


def _estimate_multi_images(root_dir):
    """从已有 *_path/INCAR 里读 IMAGES（中间像数）；读不到返回 5。"""
    root_dir = Path(root_dir)
    for incar in sorted(root_dir.glob("*_path/INCAR")) + sorted(root_dir.glob("path/INCAR")):
        try:
            for line in incar.read_text(encoding="utf-8", errors="ignore").splitlines():
                clean = line.split("#")[0].strip()
                if clean.upper().startswith("IMAGES"):
                    m = re.search(r"=\s*(\d+)", clean)
                    if m:
                        return max(1, int(m.group(1)))
        except OSError:
            continue
    return 5


def run_multi_neb_workflow(args=None):
    """🚀 VASPFLOW 多段连续跳转 NEB 自动化构建与监督总控台"""
    base_dir = Path(".").resolve()

    # 工作目录：neb multi [文件夹名]，省略时用 neb_multi
    work_name = "neb_multi"
    images_arg = None          # --images=N（中间像数）；--n-replicas=R 则 N = R-2
    for a in (args or []):
        if a.startswith("--name="):
            work_name = a.split("=", 1)[1].strip() or work_name
        elif a.startswith("--images="):
            try:
                images_arg = max(1, int(a.split("=", 1)[1]))
            except ValueError:
                images_arg = None
        elif a.startswith("--n-replicas=") or a.startswith("--replicas="):
            try:
                images_arg = max(1, int(a.split("=", 1)[1]) - 2)
            except ValueError:
                images_arg = None
        elif not a.startswith("-") and a.strip():
            work_name = a.strip()
            break
    # 当前目录本身已经是 NEB 工作目录（已有 IS/TS_n/FS）时，就地工作，不再套一层
    if len(scan_existing_endpoints(base_dir)) >= 2:
        work_dir = base_dir
        work_name = base_dir.name or "neb_multi"
        print(f"[i] 当前目录已含端点（{work_name}/），就地续算，不再创建子目录")
    elif (base_dir / work_name).resolve() == base_dir:
        work_dir = base_dir
    else:
        work_dir = base_dir / work_name
        work_dir.mkdir(parents=True, exist_ok=True)
    root_dir = work_dir                      # 之后所有产物都写进这里
    log_file = root_dir / "multi_neb_daemon.log"

    print("\n" + "=" * 90)
    print(" 🧭 VASPFLOW 多段连续跃迁 NEB 流水线 (A -> B -> C ... 多位点智能解耦与平稳早停)")
    print("=" * 90)
    print(f"[*] 工作目录: {work_dir}")

    # ---- 资源检测：结构优化与过渡态分别设置 CPU/GPU ----
    hw = detect_node_resources()
    cores, total_gpus = hw["cores"], hw["gpus"]
    n_img = images_arg if images_arg else _estimate_multi_images(root_dir)
    if images_arg:
        print(f"[i] 使用命令行指定的 IMAGES = {n_img}（n_replicas = {n_img + 2}）")
    elif n_img != 5:
        print(f"[i] 从已有路径目录的 INCAR 读到 IMAGES = {n_img}")
    else:
        print(f"[i] 使用默认 IMAGES = 5（n_replicas = 7）；可加 --images=N 修改")
    print(f"[*] 节点资源: {hw['node'] or '本地'}  {cores} 核"
          f"{'，' + str(total_gpus) + ' × ' + (hw['gpu_model'] or 'GPU') if total_gpus else '（未检测到 GPU）'}")

    def _ask_pair(title, gpu_default, cpu_default, gpu_hint="", cpu_hint=""):
        print(f"\n[*] {title}")
        if gpu_hint:
            print(f"    {gpu_hint}")
        if total_gpus > 0:
            raw = input(f"  [?] 使用几张 GPU (1-{total_gpus}, 回车默认 {gpu_default}): ").strip()
            try:
                g = int(raw) if raw else gpu_default
            except ValueError:
                g = gpu_default
            g = max(1, min(total_gpus, g))
        else:
            g = 0
            print("    [i] 没有 GPU，将用纯 CPU 运行")
        if cpu_hint:
            print(f"    {cpu_hint}")
        raw = input(f"  [?] 每个 rank 的 CPU 线程数 (回车默认 {cpu_default}): ").strip()
        try:
            c = int(raw) if raw else cpu_default
        except ValueError:
            c = cpu_default
        return g, max(1, c)

    # ① 端点结构优化（普通弛豫，一个构型一个作业）
    ep_gpus, ep_cpt = _ask_pair(
        "① 端点结构优化（IS / TS_n / FS 的弛豫）",
        gpu_default=min(total_gpus, 2) if total_gpus else 0,
        cpu_default=max(1, cores // 2) if cores else 32,
        gpu_hint="每个端点是一个独立的单点弛豫作业，1 个 rank 对应 1 张卡。",
        cpu_hint=f"建议 {cores} 核分给 2 个 rank（每 rank {max(1, cores // 2)} 线程）。")

    # ② 过渡态 NEB 路径（每个作业跑 IMAGES 个像）
    neb_gpus, neb_cpt = _ask_pair(
        f"② 过渡态 NEB 路径（每个作业跑 IMAGES={n_img} 个可动像）",
        gpu_default=min(total_gpus, n_img) if total_gpus else 0,
        cpu_default=max(1, cores // n_img),
        gpu_hint=f"VASP 把 rank 分给 {n_img} 个像，ntasks 必须是 {n_img} 的整数倍（给 IMAGES+2 会报 M_divide）。",
        cpu_hint=f"建议每像 1 rank（ntasks={n_img}），CPU = 核数 / {n_img}。")
    neb_cpt = max(1, min(neb_cpt, cores // n_img)) if cores else neb_cpt

    print(f"\n  [√] 结构优化: --gres=gpu:{ep_gpus or '-'}，--cpus-per-task={ep_cpt}")
    print(f"  [√] 过渡态  : --gres=gpu:{neb_gpus or '-'}，--cpus-per-task={neb_cpt}"
          f"（ntasks={n_img}，{n_img} × {neb_cpt} = {n_img * neb_cpt} 核）")

    if not ASE_AVAILABLE:
        print("[-] 核心错误: 结构操作强依赖 ASE 库，请先安装: pip install ase")
        return

    # ---------- 断点续算：执行目录里已有 IS/TS_n/FS ----------
    existing = scan_existing_endpoints(work_dir, base_dir)
    if len(existing) >= 2:
        state_names = list(existing.keys())
        stage_tuples = [(state_names[i], state_names[i + 1])
                        for i in range(len(state_names) - 1)]
        print(f"\n[*] 检测到已有端点目录（断点续算模式，不重新生成、不重复提交）:")
        all_ready = True
        for name, sdir in existing.items():
            has_c, reached, steps, nsw, _mt = _endpoint_status(sdir)
            if reached:
                tag = "已收敛 -> 可用"
            elif has_c and nsw and steps >= nsw:
                tag = f"未收敛（NSW={nsw} 用尽）-> 跳过依赖它的段"
                all_ready = False
            elif has_c:
                tag = f"有 CONTCAR 未收敛（离子步 {steps}）-> 等待"
                all_ready = False
            else:
                tag = "尚无 CONTCAR -> 等待"
                all_ready = False
            print(f"    · {name:<6s} {tag}")
        print(f"    规划阶段序列: {' -> '.join(state_names)}")
        print(f"    将建路径的分段: {' -> '.join(f'[{a}-{b}]' for a, b in stage_tuples)}")
        if not all_ready:
            print("    [i] 未收敛的端点不会用于构建过渡态；其余段正常推进。")

        print("\n" + "-" * 70)
        print(" 🕹️  NEB 动力学参数（仅影响本次新建的路径段）")
        choice = input("  [?] 插值算法 ([1] Linear / [2] IDPP, 回车默认 1): ").strip() or "1"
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

        with open(log_file, "a", encoding="utf-8") as log:
            log.write(f"\n=== 断点续算启动 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
            log.write(f"已有端点: {', '.join(state_names)}\n")
        # 端点脚本按「结构优化」的设置重调
        eps = retune_endpoints(root_dir, gpus=ep_gpus, cpus_per_task=ep_cpt, cores=cores)
        for name, nt, cpt, gpu in eps:
            print(f"    [√] 端点 {name}/vasp_slurm.sh -> ntasks={nt}, "
                  f"cpus-per-task={cpt}, gres=gpu:{gpu or '-'}")

        # 已存在的路径目录按「过渡态」的设置重调
        fixed = retune_existing_scripts(root_dir, gpus=neb_gpus or None,
                                        cpus_per_task=neb_cpt)
        for name, n_conf, cpt, gpu in fixed:
            print(f"    [√] {name}/vasp_slurm.sh -> ntasks={n_conf}, "
                  f"cpus-per-task={cpt}, gres=gpu:{gpu or '-'}")
        print(f"\n  📄 守护日志: {work_name}/{log_file.name}")
        TaskSubmitter.daemonize(
            _daemon_multi_neb_loop,
            root_dir, state_names, stage_tuples,
            spring_val, nsw_val, interp_method,
            log_file=log_file,
            neb_gpus=neb_gpus, neb_cpt=neb_cpt,
        )
        print("  [√] 后台守护进程已启动（断点续算）")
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
    # 新生成的端点脚本按「结构优化」的设置重调
    eps = retune_endpoints(root_dir, gpus=ep_gpus, cpus_per_task=ep_cpt, cores=cores)
    for name, nt, cpt, gpu in eps:
        print(f"    [√] 端点 {name}/vasp_slurm.sh -> ntasks={nt}, "
              f"cpus-per-task={cpt}, gres=gpu:{gpu or '-'}")

    submitted_records = TaskSubmitter.submit_batch(job_queue, "vasp_slurm.sh")
    if not submitted_records:
        print("[-] 提示: 没有任务被成功提交。")
        return

    job_ids = {name: jid for name, _, jid in submitted_records}
    with open(log_file, "w", encoding="utf-8") as log:
        log.write(f"=== 多段链式 NEB 自动化流水线启动 ({time.strftime('%Y-%m-%d %H:%M:%S')}) ===\n")
        log.write(f"端点任务: {job_ids}\n")

    fixed = retune_existing_scripts(root_dir, gpus=neb_gpus or None, cpus_per_task=neb_cpt)
    for name, n_conf, cpt, gpu in fixed:
        print(f"  [√] {name}/vasp_slurm.sh -> ntasks={n_conf}, cpus-per-task={cpt}, "
              f"gres=gpu:{gpu or '-'}")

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
        log_file=log_file,
        neb_gpus=neb_gpus,
        neb_cpt=neb_cpt,
    )