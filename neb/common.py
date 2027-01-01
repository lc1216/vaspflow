# -*- coding: utf-8 -*-
"""NEB 公共助手：节点资源探测、作业脚本资源行改写与 rank 校验。

原本这些函数散落在 multi_neb / auto_neb / neb2 三个模块里，auto_neb 甚至反过来
import multi_neb。集中到本模块后，两者都只依赖 common，彼此不再互相 import。
"""

import os
import re
import subprocess
from pathlib import Path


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
    if gpus == 0:
        try:
            from slurm_gen import lspci_gpus
            n_cards, model = lspci_gpus()
            if n_cards:
                gpus, gpu_model = n_cards, model
        except Exception:
            pass
    return {"cores": cores, "gpus": gpus, "gpu_model": gpu_model, "node": node}


def recommend_neb_layout(n_conf, cores, gpus):
    """给出推荐配置：每构型 1 rank，GPU 尽量每构型 1 张，CPU 平均分。"""
    ranks = max(1, n_conf)
    gpu_use = min(gpus, ranks) if gpus > 0 else 0
    cpt = max(1, cores // ranks) if cores else 1
    return {"ntasks": ranks, "cpus_per_task": cpt, "gpus": gpu_use}


def _node_cpu_total():
    """取本节点 CPU 总核数（优先 scontrol 的 CPUTot，退回 os.cpu_count()）。"""
    cores = os.cpu_count() or 0
    try:
        node = subprocess.run(["hostname", "-s"], capture_output=True, text=True, timeout=10).stdout.strip()
        out = subprocess.run(["scontrol", "show", "node", node or "localhost"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"CPUTot=(\d+)", out)
        if m:
            return int(m.group(1))
    except Exception:
        pass
    return cores


def _node_mem_gb():
    """节点物理内存（GB）；优先 scontrol 的 RealMemory(MB)。"""
    try:
        node = subprocess.run(["hostname", "-s"], capture_output=True, text=True, timeout=10).stdout.strip()
        out = subprocess.run(["scontrol", "show", "node", node or "localhost"],
                             capture_output=True, text=True, timeout=10).stdout
        m = re.search(r"RealMemory=(\d+)", out)
        if m:
            return int(m.group(1)) / 1024.0
    except Exception:
        pass
    try:
        import psutil
        return psutil.virtual_memory().total / (1024 ** 3)
    except Exception:
        return 0.0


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
        drop_mem = (mem_gb is not None) and pat_mem.match(line)
        if pat_ntasks.match(line) or pat_cpus.match(line) or pat_gres.match(line) or drop_mem:
            if insert_at is None:
                insert_at = len(out)          # 记住第一条资源行的位置
            continue                          # 丢弃旧资源行，稍后统一插入
        if pat_mem.match(line):
            # 调用方没给新 mem_gb 时保留原有 --mem/--mem-per-cpu，不能静默删掉
            out.append(line)
            continue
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
