# -*- coding: utf-8 -*-
"""CP2KFLOW 作业脚本层（Level 1 脚本层）—— 全仓**唯一**写作业脚本的地方。

对应 vaspflow-ui 的 slurm_gen.py：那里"先探测集群，再渲染模板"。
本模块同样分三层：

    探测: _parse_scontrol_node / _parse_native_system / get_cluster_hardware_summary
    渲染: _render_ssmp_template / _render_psmp_template / _render_gpu_template
    入口: generate_slurm_script(script_type)

与 VASP 原版的刻意差异（技能 REFERENCE §5 / Common Mistakes 第 3 条）：
CP2K 二进制路径、模块加载、分区名**不再写死在模板字符串里**，全部集中在下面的
CONFIG 区块，可用环境变量覆盖 —— 换机器只改这一个地方。
"""

import os
import re
import shutil
import subprocess
from pathlib import Path

# ===========================================================================
# ⚙️ 配置区块（换机器只需要改这里；支持环境变量覆盖）
# ===========================================================================
CONFIG = {
    # CP2K 可执行文件；支持 ${SLURM_NTASKS} 之类的运行期变量
    "cp2k_exe": os.environ.get("CP2KFLOW_EXE", "/home/user/soft/cp2k/cp2k.ssmp"),
    # 备用/MPI 版可执行文件（psmp 模板用）
    "cp2k_mpi_exe": os.environ.get("CP2KFLOW_MPI_EXE", "/home/user/soft/cp2k/cp2k.psmp"),
    # 环境初始化钩子：模块加载 / source 脚本，多行用 \n 分隔。留空表示不需要
    "env_setup": os.environ.get("CP2KFLOW_ENV_SETUP", ""),
    # 默认分区与账户
    "partition": os.environ.get("CP2KFLOW_PARTITION", "cpu"),
    "account": os.environ.get("CP2KFLOW_ACCOUNT", ""),
    # 默认资源
    "ntasks": int(os.environ.get("CP2KFLOW_NTASKS", "32")),
    "mem": os.environ.get("CP2KFLOW_MEM", "64G"),
    "walltime": os.environ.get("CP2KFLOW_WALLTIME", "24:00:00"),
    # 输入/输出文件名（CP2K 用 -i / -o 显式指定）
    "inp_file": "cp2k.inp",
    "out_file": "cp2k.out",
    "script_name": "cp2k.slurm",
}


def get_cp2k_exe(mpi=False):
    """唯一的二进制路径出口。领域模块不得自行硬编码可执行文件。"""
    return CONFIG["cp2k_mpi_exe"] if mpi else CONFIG["cp2k_exe"]


# ===========================================================================
# 探测层
# ===========================================================================
def _parse_scontrol_node(node_name):
    """用 scontrol show node 读节点硬件与分配状态（无 Slurm 时返回空壳，不抛异常）。"""
    info = {
        "total_cpus": 0, "alloc_cpus": 0, "real_mem": "N/A",
        "total_gpus": 0, "alloc_gpus": 0, "gpu_type": "None",
        "state": "unknown", "partition": CONFIG["partition"],
    }
    try:
        res = subprocess.run(["scontrol", "show", "node", node_name], capture_output=True, text=True)
        if res.returncode != 0:
            return info
        text = res.stdout
        m = re.search(r"CPUTot=(\d+)", text)
        if m:
            info["total_cpus"] = int(m.group(1))
        m = re.search(r"CPUAlloc=(\d+)", text)
        if m:
            info["alloc_cpus"] = int(m.group(1))
        m = re.search(r"RealMemory=(\d+)", text)
        if m:
            info["real_mem"] = f"{round(int(m.group(1)) / 1024)}G"
        m = re.search(r"Partitions=([^\s]+)", text)
        if m:
            info["partition"] = m.group(1).split(",")[0].replace("*", "")
        m = re.search(r"State=([^\s]+)", text)
        if m:
            info["state"] = m.group(1)
        m = re.search(r"Gres=([^\s]+)", text)
        if m and "gpu" in m.group(1).lower():
            g = re.search(r"gpu:([^:]+):(\d+)", m.group(1), re.IGNORECASE)
            if g:
                info["gpu_type"], info["total_gpus"] = g.group(1), int(g.group(2))
            else:
                g2 = re.search(r"gpu:(\d+)", m.group(1), re.IGNORECASE)
                if g2:
                    info["total_gpus"], info["gpu_type"] = int(g2.group(1)), "GPU"
        m = re.search(r"AllocTRES=([^\s]+)", text)
        if m:
            ag = re.search(r"gres/gpu=(\d+)", m.group(1))
            if ag:
                info["alloc_gpus"] = int(ag.group(1))
    except Exception:
        pass
    return info


def _parse_native_system():
    """用 lscpu / free / nvidia-smi 兜底探测本机（每个调用都能安全失败）。"""
    hw = {
        "total_threads": os.cpu_count() or 8, "physical_cores": max(1, (os.cpu_count() or 8) // 2),
        "threads_per_core": 2, "mem_total": CONFIG["mem"], "gpus": 0, "gpu_model": "None",
    }
    try:
        res = subprocess.run(["lscpu"], capture_output=True, text=True)
        if res.returncode == 0:
            threads, tpc, cores_per_socket, sockets = 0, 1, 0, 1
            for line in res.stdout.splitlines():
                if re.match(r"^CPU\(s\):", line):
                    threads = int(line.split(":")[1].strip())
                elif re.match(r"^Thread\(s\) per core:", line):
                    tpc = int(line.split(":")[1].strip())
                elif re.match(r"^Core\(s\) per socket:", line):
                    cores_per_socket = int(line.split(":")[1].strip())
                elif re.match(r"^Socket\(s\):", line):
                    sockets = int(line.split(":")[1].strip())
            hw["total_threads"] = threads or hw["total_threads"]
            hw["threads_per_core"] = tpc
            hw["physical_cores"] = (cores_per_socket * sockets) if cores_per_socket and sockets \
                else max(1, hw["total_threads"] // max(1, tpc))
    except Exception:
        pass
    try:
        res = subprocess.run(["free", "-h"], capture_output=True, text=True)
        if res.returncode == 0:
            for line in res.stdout.splitlines():
                if line.startswith("Mem:"):
                    hw["mem_total"] = line.split()[1]
                    break
    except Exception:
        pass
    if shutil.which("nvidia-smi"):
        try:
            res = subprocess.run(["nvidia-smi", "--query-gpu=gpu_name", "--format=csv,noheader"],
                                 capture_output=True, text=True)
            names = [x.strip() for x in (res.stdout or "").strip().splitlines() if x.strip()]
            if names:
                hw["gpus"], hw["gpu_model"] = len(names), names[0]
        except Exception:
            pass
    return hw


def get_cluster_hardware_summary():
    """拼出节点资产表 {node: {...}}；无集群时退化为"本机单节点"，绝不抛异常。"""
    nodes = {}
    node_names = []
    try:
        res = subprocess.run(["sinfo", "-N", "-h", "-o", "%N %P %T"], capture_output=True, text=True)
        for line in (res.stdout or "").strip().splitlines():
            parts = line.split()
            if parts and parts[0] not in node_names:
                node_names.append(parts[0])
    except Exception:
        pass
    if not node_names:
        try:
            host = subprocess.run(["hostname", "-s"], capture_output=True, text=True).stdout.strip()
            node_names = [host or "localhost"]
        except Exception:
            node_names = ["localhost"]

    native = _parse_native_system()
    for name in node_names:
        slack = _parse_scontrol_node(name)
        total_cpus = slack["total_cpus"] or native["total_threads"]
        phy_cores = native["physical_cores"] if native["threads_per_core"] >= 2 else max(1, total_cpus)
        nodes[name] = {
            "partition": slack["partition"] if slack["partition"] != CONFIG["partition"] else CONFIG["partition"],
            "state": slack["state"],
            "total_cpus": total_cpus,
            "phy_cores": phy_cores,
            "alloc_cpus": slack["alloc_cpus"],
            "idle_cpus": max(0, total_cpus - slack["alloc_cpus"]),
            "total_gpus": slack["total_gpus"] or native["gpus"],
            "alloc_gpus": slack["alloc_gpus"],
            "gpu_model": slack["gpu_type"] if slack["gpu_type"] != "None" else native["gpu_model"],
            "mem": slack["real_mem"] if slack["real_mem"] != "N/A" else native["mem_total"],
        }
        nodes[name]["idle_gpus"] = max(0, nodes[name]["total_gpus"] - nodes[name]["alloc_gpus"])
    return nodes


# ===========================================================================
# 渲染层（统一签名：一个变体一个 _render_*_template）
# ===========================================================================
def _render_header(partition, account, node_name, job_name, mem, walltime, out_file):
    account_line = f"#SBATCH -A {account}\n" if account else ""
    node_line = f"#SBATCH -w {node_name}\n" if node_name else ""
    return (
        "#!/bin/bash\n"
        f"#SBATCH -p {partition}\n"
        f"{account_line}"
        "#SBATCH -N 1\n"
        f"{node_line}"
        f"#SBATCH -J {job_name}\n"
        f"#SBATCH --mem={mem}\n"
        f"#SBATCH -t {walltime}\n"
        f"#SBATCH -o {out_file}.%j.log\n"
        f"#SBATCH -e {out_file}.%j.err\n"
    )


def _render_env_block(inp_file):
    env_setup = CONFIG["env_setup"].strip()
    env_lines = "\n".join(env_setup.splitlines()) if env_setup else "# (无额外环境初始化)"
    return f"""
# ==========================================
# 1. 安全清理机制
# ==========================================
cleanup() {{
    echo "Caught signal, cleaning up child processes..."
    pkill -P $$
    exit
}}
trap cleanup EXIT SIGINT SIGTERM

# ==========================================
# 2. 环境配置（集中在 slurm_gen.CONFIG，不散落在各模块）
# ==========================================
{env_lines}
ulimit -s unlimited
"""


def _render_input_check(inp_file, required_files=()):
    """输入资产存在性检查（第 3 段）。inp_file 不在 required 里时自动补上。"""
    files = list(dict.fromkeys([inp_file] + [f for f in required_files if f]))
    checks = "".join(
        f'if [ ! -f "{f}" ]; then echo "Error: CP2K input/asset {f} not found!"; exit 1; fi\n'
        for f in files
    )
    return f"""
# ==========================================
# 3. 输入资产检查
# ==========================================
{checks}"""


def _render_ssmp_template(partition, account, node_name, cpus, mem, walltime, job_name,
                          inp_file=None, out_file=None, required_files=()):
    """单节点 OpenMP 版（cp2k.ssmp）：OMP 线程数 = 申请核数，直接跑，无需 MPI。"""
    inp_file = inp_file or CONFIG["inp_file"]
    out_file = out_file or CONFIG["out_file"]
    return (
        _render_header(partition, account, node_name, job_name, mem, walltime, out_file)
        + "\n#SBATCH --ntasks=1\n"
        + f"#SBATCH --cpus-per-task={cpus}\n"
        + _render_env_block(inp_file)
        + f"""
export OMP_NUM_THREADS=${{SLURM_CPUS_PER_TASK:-{cpus}}}
"""
        + _render_input_check(inp_file, required_files)
        + f"""
# ==========================================
# 4. 执行计算
# ==========================================
CP2K_EXE="{get_cp2k_exe()}"
echo "CP2K (ssmp/OpenMP) Job started at: $(date)"
echo "Running on node: ${{SLURM_JOB_NODELIST:-$(hostname)}}"
echo "Using executable: $CP2K_EXE (threads=$OMP_NUM_THREADS)"

srun $CP2K_EXE -i {inp_file} -o {out_file}
RC=$?

echo "CP2K Job finished at: $(date) (exit code $RC)"
exit $RC
"""
    )


def _render_psmp_template(partition, account, node_name, cpus, mem, walltime, job_name,
                          inp_file=None, out_file=None, required_files=()):
    """MPI+OpenMP 版（cp2k.psmp）：核数必须能被 MPI 进程数整除，否则直接报错退出。"""
    inp_file = inp_file or CONFIG["inp_file"]
    out_file = out_file or CONFIG["out_file"]
    return (
        _render_header(partition, account, node_name, job_name, mem, walltime, out_file)
        + f"\n#SBATCH --ntasks={cpus}\n#SBATCH --cpus-per-task=1\n"
        + _render_env_block(inp_file)
        + f"""
export OMP_NUM_THREADS=1
"""
        + _render_input_check(inp_file, required_files)
        + f"""
# ==========================================
# 4. 并行拓扑自检（CP2K 的硬约束，写进生成的 bash 便于人工复核）
# ==========================================
if [ $(( {cpus} % ${{SLURM_NTASKS:-{cpus}}} )) -ne 0 ]; then
    echo "Error: 核数 {cpus} 不能被 MPI 进程数整除，请重新配置！"
    exit 1
fi

CP2K_EXE="{get_cp2k_exe(mpi=True)}"
echo "CP2K (psmp/MPI) Job started at: $(date)"
echo "Running on node: ${{SLURM_JOB_NODELIST:-$(hostname)}}"
echo "Using executable: $CP2K_EXE (mpi=${{SLURM_NTASKS:-{cpus}}})"

srun --mpi=pmi2 $CP2K_EXE -i {inp_file} -o {out_file}
RC=$?

echo "CP2K Job finished at: $(date) (exit code $RC)"
exit $RC
"""
    )


def _render_gpu_template(partition, account, node_name, gpus, cpus_per_gpu, mem, walltime, job_name,
                         inp_file=None, out_file=None, required_files=()):
    """GPU 版（cp2k.gpu / psmp+CUDA）：1 卡绑 1 个 MPI 进程。"""
    inp_file = inp_file or CONFIG["inp_file"]
    out_file = out_file or CONFIG["out_file"]
    return (
        _render_header(partition, account, node_name, job_name, mem, walltime, out_file)
        + f"\n#SBATCH --ntasks={gpus}\n#SBATCH --cpus-per-task={cpus_per_gpu}\n"
        + f"#SBATCH --gres=gpu:{gpus}\n"
        + _render_env_block(inp_file)
        + f"""
export OMP_NUM_THREADS=${{SLURM_CPUS_PER_TASK:-{cpus_per_gpu}}}
"""
        + _render_input_check(inp_file, required_files)
        + f"""
# ==========================================
# 4. 执行计算
# ==========================================
CP2K_EXE="{get_cp2k_exe(mpi=True)}"
echo "CP2K GPU Job started at: $(date)"
echo "Using executable: $CP2K_EXE (gpus={gpus}, threads=$OMP_NUM_THREADS)"

srun --mpi=pmi2 $CP2K_EXE -i {inp_file} -o {out_file}
RC=$?

echo "CP2K Job finished at: $(date) (exit code $RC)"
exit $RC
"""
    )


RENDERERS = {
    "ssmp": _render_ssmp_template,
    "cpu": _render_ssmp_template,
    "psmp": _render_psmp_template,
    "mpi": _render_psmp_template,
    "gpu": _render_gpu_template,
}
TYPE_LABELS = {
    "ssmp": "CP2K 单节点 OpenMP 计算 (cp2k.ssmp)",
    "cpu": "CP2K 单节点 OpenMP 计算 (cp2k.ssmp)",
    "psmp": "CP2K MPI+OpenMP 计算 (cp2k.psmp)",
    "mpi": "CP2K MPI+OpenMP 计算 (cp2k.psmp)",
    "gpu": "CP2K GPU 加速计算",
}


def render_slurm_script(script_type="ssmp", node_name=None, cpus=None, mem=None,
                        walltime=None, jobname="cp2k", inp_file=None, out_file=None,
                        required_files=()):
    """纯函数渲染入口：不提问、不写盘。离线回归直接调它做断言。"""
    script_type = (script_type or "ssmp").lower()
    if script_type not in RENDERERS:
        raise ValueError(f"未支持的脚本类型: {script_type} (可选: {', '.join(sorted(RENDERERS))})")
    cpus = int(cpus or CONFIG["ntasks"])
    ctx = {
        "partition": CONFIG["partition"],
        "account": CONFIG["account"],
        "node_name": node_name or "",
        "mem": mem or CONFIG["mem"],
        "walltime": walltime or CONFIG["walltime"],
        "job_name": jobname,
        "inp_file": inp_file or CONFIG["inp_file"],
        "out_file": out_file or CONFIG["out_file"],
        "required_files": tuple(required_files),
    }
    if script_type == "gpu":
        return _render_gpu_template(gpus=cpus, cpus_per_gpu=max(1, (cpus or 8) // 4), **ctx)
    return RENDERERS[script_type](cpus=cpus, **ctx)


def write_slurm_script(target_dir, script_type="ssmp", name=None, jobname="cp2k", **kwargs):
    """把渲染结果写到目标目录，返回脚本路径。"""
    content = render_slurm_script(script_type, jobname=jobname, **kwargs)
    dest = Path(target_dir) / (name or CONFIG["script_name"])
    dest.write_text(content, encoding="utf-8")
    return dest


def write_default_slurm(target_dir, jobname=None, script_type="ssmp", name=None, **kwargs):
    """按集中配置生成默认作业脚本（继承不到母版脚本时的兜底出口）。"""
    required = [CONFIG["inp_file"]] if not kwargs.get("required_files") else kwargs.pop("required_files")
    return write_slurm_script(target_dir, script_type=script_type, name=name,
                              jobname=jobname or Path(target_dir).name,
                              required_files=required, **kwargs)


# ===========================================================================
# 交互入口
# ===========================================================================
def generate_slurm_script(script_type="ssmp"):
    """探测节点 -> 交互选节点/核数 -> 写 cp2k.slurm（对应 vaspflow 的同名入口）。"""
    script_type = (script_type or "ssmp").lower()
    label = TYPE_LABELS.get(script_type, "CP2K 标准计算")
    print("\n" + "=" * 100)
    print(f" 🖥️ CP2KFLOW SLURM SCRIPT GENERATOR ➡️ [ 目标架构: {label} ]")
    print("=" * 100)
    print("[*] 正在通过 scontrol/sinfo/lscpu/nvidia-smi 精密透视集群节点硬件配置与负载...")

    nodes_info = get_cluster_hardware_summary()
    node_list = list(nodes_info.keys())
    header_txt = (f" {'序号':^6} | {'节点':^14} | {'分区':^10} | {'CPU (空闲/总逻辑/物理)':^26} | "
                  f"{'GPU (空闲/总卡)':^18} | {'内存':^8} | {'状态':^10} |")
    print("-" * len(header_txt))
    print(header_txt)
    print("-" * len(header_txt))
    for idx, name in enumerate(node_list):
        info = nodes_info[name]
        cpu_str = f"{info['idle_cpus']}/{info['total_cpus']} (物理:{info['phy_cores']})"
        gpu_str = f"{info['idle_gpus']}/{info['total_gpus']}" if info["total_gpus"] else "无 GPU"
        print(f" {idx + 1:^6d} | {name:^14s} | {info['partition']:^10s} | {cpu_str:^26s} | "
              f"{gpu_str:^18s} | {info['mem']:^8s} | {info['state']:^10s} |")
    print("-" * len(header_txt))

    while True:
        choice = input(f"\n1. 请选择运行计算的目标节点 [1-{len(node_list)}, 回车默认 1]: ").strip() or "1"
        if choice.isdigit() and 1 <= int(choice) <= len(node_list):
            selected = node_list[int(choice) - 1]
            break
        print("[-] 输入无效，请输入有效序号！")
    sel = nodes_info[selected]
    print(f"  [√] 已锁定节点: 【{selected}】 (当前状态: {sel['state']})")

    if script_type == "gpu":
        default_cpus = max(1, sel["phy_cores"] // 2)
    else:
        print(f"\n2. CPU 并行核数配置 (总逻辑线程: {sel['total_cpus']} | 物理核心数: {sel['phy_cores']})")
        print(f"   💡 [最佳实践] 单节点 OpenMP 版建议直接调用物理核心数 【{sel['phy_cores']}】 核。")
        default_cpus = sel["phy_cores"]
    cpu_in = input(f"   请输入并行核数 [回车默认 {default_cpus}]: ").strip() or str(default_cpus)
    req_cpus = int(cpu_in) if cpu_in.isdigit() else default_cpus

    content = render_slurm_script(
        script_type, node_name=selected, cpus=req_cpus,
        mem=sel["mem"] if sel["mem"] != "N/A" else CONFIG["mem"],
        walltime=CONFIG["walltime"], jobname="cp2k",
        inp_file=CONFIG["inp_file"], out_file=CONFIG["out_file"],
        required_files=(CONFIG["inp_file"],),
    )
    out_file = Path(CONFIG["script_name"])
    out_file.write_text(content, encoding="utf-8")

    print("\n" + "=" * 100)
    print(f"[√] 🎉 Slurm 启动脚本已成功生成至: {out_file.resolve()}")
    print(f"    • 目标节点: {selected} (分区: {sel['partition']})")
    print(f"    • 并行核数: {req_cpus} | CP2K 可执行文件: {get_cp2k_exe(script_type in ('psmp', 'mpi', 'gpu'))}")
    print("=" * 100 + "\n")
