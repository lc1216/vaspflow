# -*- coding: utf-8 -*-
import os
import sys
import re
import shutil
import subprocess
from pathlib import Path


def _slurm_safe_mem_gb(real_mem_mb):
    """把 scontrol 的 ``RealMemory``(MB) 换算成**一定不会超**的 ``--mem``(GiB)。

    Slurm 的 ``--mem`` 按 GiB 解释（1G = 1024M），而 ``RealMemory`` 以 MB 计。
    这里必须**向下取整并留余量**：旧实现用 ``round(mb/1024)``，一向上取整就多要
    1 GiB，sbatch 立刻报
    ``Memory specification can not be satisfied / Requested node configuration is not available``。
    留 5% 余量还能容纳 Slurm 自身的记账开销与节点上已有分配。
    """
    try:
        real_mem_mb = int(real_mem_mb)
    except (TypeError, ValueError):
        return None
    if real_mem_mb <= 0:
        return None
    return max(1, int(real_mem_mb * 0.95) // 1024)


def _sbatch_mem_line(mem):
    """生成 ``#SBATCH --mem`` 那一行；``mem`` 为空时**不设内存限制**。

    探测不到节点的 Slurm ``RealMemory`` 时，宁可让 Slurm 分配整节点内存，
    也不要写死一个（如 350G）可能超过节点的数——那正是提交被拒的另一个来源。
    """
    if not mem:
        return "#SBATCH --mem 未设置：未探测到节点 RealMemory，交由 Slurm 分配整节点内存"
    return f"#SBATCH --mem={mem}              # 内存限制（节点 RealMemory 的 95% 向下取整）"


def _parse_scontrol_node(node_name):
    """通过 scontrol show node 精确读取 Slurm 登记的节点硬件与分配状态"""
    info = {
        'total_cpus': 0,
        'alloc_cpus': 0,
        'real_mem': 'N/A',
        'real_mem_mb': 0,
        'total_gpus': 0,
        'alloc_gpus': 0,
        'gpu_type': 'None',
        'state': 'unknown',
        'partition': 'debug'
    }
    try:
        res = subprocess.run(["scontrol", "show", "node", node_name], capture_output=True, text=True)
        if res.returncode == 0:
            text = res.stdout
            
            m_cpu = re.search(r'CPUTot=(\d+)', text)
            if m_cpu: info['total_cpus'] = int(m_cpu.group(1))

            m_acpu = re.search(r'CPUAlloc=(\d+)', text)
            if m_acpu: info['alloc_cpus'] = int(m_acpu.group(1))

            m_mem = re.search(r'RealMemory=(\d+)', text)
            if m_mem:
                mem_mb = int(m_mem.group(1))
                info['real_mem_mb'] = mem_mb
                # 展示用：向下取整，避免把节点内存显示得比实际大
                info['real_mem'] = f"{mem_mb // 1024}G"

            m_part = re.search(r'Partitions=([^\s]+)', text)
            if m_part: info['partition'] = m_part.group(1).split(',')[0].replace('*', '')

            m_state = re.search(r'State=([^\s]+)', text)
            if m_state: info['state'] = m_state.group(1)

            # 解析 GPU (Gres / CfgTRES / AllocTRES)
            m_gres = re.search(r'Gres=([^\s]+)', text)
            if m_gres and "gpu" in m_gres.group(1).lower():
                gres_str = m_gres.group(1)
                m_g = re.search(r'gpu:([^:]+):(\d+)', gres_str, re.IGNORECASE)
                if m_g:
                    info['gpu_type'] = m_g.group(1)
                    info['total_gpus'] = int(m_g.group(2))
                else:
                    m_g2 = re.search(r'gpu:(\d+)', gres_str, re.IGNORECASE)
                    if m_g2:
                        info['total_gpus'] = int(m_g2.group(1))
                        info['gpu_type'] = "GPU"

            # 解析已占用的 GPU
            m_at = re.search(r'AllocTRES=([^\s]+)', text)
            if m_at:
                m_ag = re.search(r'gres/gpu=(\d+)', m_at.group(1))
                if m_ag:
                    info['alloc_gpus'] = int(m_ag.group(1))
    except Exception:
        pass
    return info


def _parse_native_system():
    """通过系统原生工具 (lscpu, free, nvidia-smi) 兜底并提取超线程架构"""
    hw = {
        'total_threads': 128,
        'physical_cores': 64,
        'threads_per_core': 2,
        'mem_total': '350G',
        'gpus': 0,
        'gpu_model': 'None'
    }

    # 1. lscpu
    try:
        res = subprocess.run(["lscpu"], capture_output=True, text=True)
        if res.returncode == 0:
            lines = res.stdout.splitlines()
            threads = 0
            sockets = 1
            cores_per_socket = 0
            tpc = 1
            for l in lines:
                if re.match(r'^CPU\(s\):', l):
                    threads = int(l.split(':')[1].strip())
                elif re.match(r'^Thread\(s\) per core:', l):
                    tpc = int(l.split(':')[1].strip())
                elif re.match(r'^Core\(s\) per socket:', l):
                    cores_per_socket = int(l.split(':')[1].strip())
                elif re.match(r'^Socket\(s\):', l):
                    sockets = int(l.split(':')[1].strip())

            hw['total_threads'] = threads if threads > 0 else os.cpu_count() or 128
            hw['threads_per_core'] = tpc
            if cores_per_socket > 0 and sockets > 0:
                hw['physical_cores'] = cores_per_socket * sockets
            else:
                hw['physical_cores'] = max(1, hw['total_threads'] // tpc)
    except Exception:
        hw['total_threads'] = os.cpu_count() or 128
        hw['physical_cores'] = max(1, hw['total_threads'] // 2)

    # 2. free -h
    try:
        res = subprocess.run(["free", "-h"], capture_output=True, text=True)
        if res.returncode == 0:
            for l in res.stdout.splitlines():
                if l.startswith("Mem:"):
                    hw['mem_total'] = l.split()[1]
                    break
    except Exception:
        pass

    # 3. nvidia-smi
    if shutil.which("nvidia-smi"):
        try:
            res = subprocess.run(["nvidia-smi", "--query-gpu=gpu_name", "--format=csv,noheader"], capture_output=True, text=True)
            if res.returncode == 0:
                gpu_names = [x.strip() for x in res.stdout.strip().splitlines() if x.strip()]
                if gpu_names:
                    hw['gpus'] = len(gpu_names)
                    hw['gpu_model'] = gpu_names[0]
        except Exception:
            pass

    return hw


def get_cluster_hardware_summary():
    """综合 Slurm 与原生硬件信息，生成准确的节点资产清单"""
    nodes = {}

    # 获取所有注册的节点列表
    node_names = []
    try:
        res = subprocess.run(["sinfo", "-N", "-h", "-o", "%N %P %T"], capture_output=True, text=True)
        for line in res.stdout.strip().splitlines():
            parts = line.split()
            if parts:
                n = parts[0]
                if n not in node_names:
                    node_names.append(n)
    except Exception:
        pass

    # 若未取到，默认取本机 hostname
    if not node_names:
        try:
            h = subprocess.run(["hostname", "-s"], capture_output=True, text=True).stdout.strip()
            node_names = [h if h else "slurm1"]
        except Exception:
            node_names = ["slurm1"]

    native_hw = _parse_native_system()

    for n in node_names:
        slurm_info = _parse_scontrol_node(n)
        
        # 融合与校准
        tot_cpu = slurm_info['total_cpus'] if slurm_info['total_cpus'] > 0 else native_hw['total_threads']
        alloc_cpu = slurm_info['alloc_cpus']
        idle_cpu = max(0, tot_cpu - alloc_cpu)
        
        # 物理核数计算：默认基于超线程架构（物理核 = 总逻辑核的一半）
        # 未开启超线程时逻辑线程数即为物理核数（旧实现的 //2 会把核数少算一半）
        phy_cores = native_hw['physical_cores'] if native_hw['threads_per_core'] >= 2 else max(1, tot_cpu)

        tot_gpu = slurm_info['total_gpus'] if slurm_info['total_gpus'] > 0 else native_hw['gpus']
        alloc_gpu = slurm_info['alloc_gpus']
        idle_gpu = max(0, tot_gpu - alloc_gpu)
        gpu_name = slurm_info['gpu_type'] if slurm_info['gpu_type'] != 'None' else native_hw['gpu_model']
        
        mem_str = slurm_info['real_mem'] if slurm_info['real_mem'] != 'N/A' else native_hw['mem_total']
        # 给 Slurm 的 --mem 用"保证能放下"的值；探测不到就留 None（不设限制）
        mem_request_gb = _slurm_safe_mem_gb(slurm_info.get('real_mem_mb', 0))
        mem_request = f"{mem_request_gb}G" if mem_request_gb else None

        nodes[n] = {
            'partition': slurm_info['partition'],
            'state': slurm_info['state'],
            'total_cpus': tot_cpu,
            'phy_cores': phy_cores,
            'alloc_cpus': alloc_cpu,
            'idle_cpus': idle_cpu,
            'threads_per_core': native_hw['threads_per_core'],
            'total_gpus': tot_gpu,
            'alloc_gpus': alloc_gpu,
            'idle_gpus': idle_gpu,
            'gpu_model': gpu_name,
            'mem': mem_str,
            'mem_request': mem_request
        }

    return nodes


def _render_cpu_template(partition, account, node_name, cpus, mem, walltime, job_name):
    mem_line = _sbatch_mem_line(mem)
    return f"""#!/bin/bash
#SBATCH -p {partition}                # 分区（队列）
#SBATCH -A {account}               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH -w {node_name}                 # 指定运行节点
#SBATCH --ntasks-per-node={cpus}   # 物理核心数并行（超线程最佳优化）
{mem_line}
#SBATCH -t {walltime}             # 最大运行时间
#SBATCH -J {job_name}     # 作业名称
#SBATCH -o vasp_%j.out          # 标准输出
#SBATCH -e vasp_%j.err          # 错误输出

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
# 2. 环境配置 (针对 OneAPI 2025.1)
# ==========================================
# source /opt/intel/oneapi/setvars.sh > /dev/null 2>&1

ulimit -s unlimited

# MPI 与 MKL 并行设置
export I_MPI_HYDRA_BOOTSTRAP=slurm
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1

# 针对 VASP 优化：避免高核数下的通信延迟
export I_MPI_ADAPTIVE_PROGRESS=1

# ==========================================
# 3. 路径与程序
# ==========================================
VASP_EXE="/home/user/conda3/vasp.6.5.1/bin_cpu/vasp_std"
# VASP_EXE="/home/user/conda3/vasp.6.5.1/bin/vasp_gam"

# ==========================================
# 4. 执行计算
# ==========================================
echo "VASP Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Using executable: $VASP_EXE"

for file in INCAR POSCAR POTCAR KPOINTS; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found!"
        exit 1
    fi
done

srun --mpi=pmi2 $VASP_EXE > vasp.log

echo "VASP Job finished at: $(date)"
"""


def _render_sol_template(partition, account, node_name, cpus, mem, walltime, job_name):
    mem_line = _sbatch_mem_line(mem)
    return f"""#!/bin/bash
#SBATCH -p {partition}                # 分区（队列）
#SBATCH -A {account}               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH -w {node_name}                 # 指定运行节点
#SBATCH --ntasks-per-node={cpus}   # 物理核心数并行
{mem_line}
#SBATCH -t {walltime}             # 最大运行时间
#SBATCH -J {job_name}         # 作业名称
#SBATCH -o vasp_%j.out          # 标准输出
#SBATCH -e vasp_%j.err          # 错误输出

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
# 2. 环境配置 (针对 AMD CPU + OneAPI 2025.1)
# ==========================================
source /opt/intel/oneapi/setvars.sh > /dev/null 2>&1

ulimit -s unlimited

# 🚀 【AMD 核心性能优化】：强制解锁 Intel MKL 在 AMD 芯片上的 AVX2/AVX-512 高速内核
export MKL_DEBUG_CPU_TYPE=5

export I_MPI_HYDRA_BOOTSTRAP=slurm
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export I_MPI_ADAPTIVE_PROGRESS=1

# ==========================================
# 3. 路径与程序（指向带 VASPsol 补丁的 6.3.2）
# ==========================================
VASP_EXE="/home/user/conda3/vasp.6.3.2/bin/vasp_std"
# VASP_EXE="/home/user/conda3/vasp.6.3.2/bin/vasp_gam"

# ==========================================
# 4. 执行计算
# ==========================================
echo "=========================================="
echo "VASP+VASPsol Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Total CPU Cores: $SLURM_NTASKS"
echo "Using executable: $VASP_EXE"
echo "=========================================="

for file in INCAR POSCAR POTCAR KPOINTS; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found!"
        exit 1
    fi
done

if ! grep -iq "LSOL" INCAR; then
    echo "[!] 提示: INCAR 中未检测到 'LSOL' 关键字，将以常规气相/真空态计算运行。"
fi

mpirun -np $SLURM_NTASKS $VASP_EXE > vasp.log

echo "VASP+VASPsol Job finished at: $(date)"
"""


def _render_gpu_template(partition, account, node_name, gpus, cpus_per_gpu, mem, walltime, job_name):
    mem_line = _sbatch_mem_line(mem)
    return f"""#!/bin/bash
#SBATCH -p {partition}                # 分区
#SBATCH -A {account}               # 账户名
#SBATCH -N 1                    # 节点数
#SBATCH -w {node_name}                 # 指定运行节点
#SBATCH --ntasks-per-node={gpus}     # 1 块显卡绑定 1 个 MPI 进程
#SBATCH --cpus-per-task={cpus_per_gpu}      # 每卡配备 CPU 核心，通过 OpenMP 并行喂饱 GPU
#SBATCH --gres=gpu:{gpus}            # 请求 GPU 卡数
{mem_line}
#SBATCH -t {walltime}             # 最大运行时间
#SBATCH -J {job_name}        # 作业名称
#SBATCH -o vasp_%j.out          # 标准输出
#SBATCH -e vasp_%j.err          # 错误输出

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
# 2. 环境配置 (针对 NVHPC 26.1 + MKL 2025.3 + CUDA 13.1)
# ==========================================
conda deactivate > /dev/null 2>&1

export NV_MPI_OMPI=/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/ompi
export PATH=$NV_MPI_OMPI/bin:$PATH
export LD_LIBRARY_PATH=$NV_MPI_OMPI/lib:$LD_LIBRARY_PATH
export OPAL_PREFIX=$NV_MPI_OMPI

export LD_LIBRARY_PATH=/opt/intel/oneapi/mkl/2025.3/lib:$LD_LIBRARY_PATH

ulimit -s unlimited

export OMP_NUM_THREADS=$SLURM_CPUS_PER_TASK
export MKL_NUM_THREADS=$SLURM_CPUS_PER_TASK
export OMP_STACKSIZE=512m

# ==========================================
# 3. 路径与程序 (GPU 版)
# ==========================================
VASP_EXE="/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin/vasp_std"
# VASP_EXE="/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin/vasp_gam"

# ==========================================
# 4. 执行计算
# ==========================================
echo "VASP GPU Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Using executable: $VASP_EXE"
echo "Using CPU Cores per Node: $SLURM_CPUS_PER_TASK (OpenMP threads)"

for file in INCAR POSCAR POTCAR KPOINTS; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found!"
        exit 1
    fi
done

mpirun -np $SLURM_NTASKS $VASP_EXE > vasp.log

echo "VASP GPU Job finished at: $(date)"
"""


def _render_vtst_template(partition, account, node_name, cpus, mem, walltime, job_name):
    mem_line = _sbatch_mem_line(mem)
    return f"""#!/bin/bash
#SBATCH -p {partition}                # 分区（队列）
#SBATCH -A {account}               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH -w {node_name}                 # 指定运行节点
#SBATCH --ntasks-per-node={cpus}   # 核数必须能被 IMAGES 整除
{mem_line}
#SBATCH -t {walltime}             # 最大运行时间
#SBATCH -J {job_name}             # 作业名称
#SBATCH -o neb_%j.out           # 标准输出
#SBATCH -e neb_%j.err           # 错误输出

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
# 2. 环境配置 (针对 Intel OneAPI 2025)
# ==========================================
source /opt/intel/oneapi/setvars.sh > /dev/null 2>&1

ulimit -s unlimited

export I_MPI_HYDRA_BOOTSTRAP=slurm
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export I_MPI_ADAPTIVE_PROGRESS=1

# ==========================================
# 3. 路径与程序 (VASP 6.4.3 + VTST)
# ==========================================
VASP_EXE="/home/user/conda3/vasp.6.4.3/bin/vasp_std"
# VASP_EXE="/home/user/conda3/vasp.6.4.3/bin/vasp_gam"

# ==========================================
# 4. 执行计算与 NEB 目录校验
# ==========================================
echo "VASP+VTST Job started at: $(date)"
echo "Running on nodes: $SLURM_JOB_NODELIST"
echo "Total MPI ranks: $SLURM_NTASKS"
echo "Using executable: $VASP_EXE"

for file in INCAR POTCAR KPOINTS; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found in root directory!"
        exit 1
    fi
done

if ! grep -q "^[[:space:]]*IMAGES" INCAR; then
    echo "Warning: IMAGES tag not found in INCAR. Ensure this is an NEB run."
else
    IMAGES=$(grep "^[[:space:]]*IMAGES" INCAR | awk -F'=' '{{print $2}}' | awk '{{print $1}}')
    echo "Detected IMAGES = $IMAGES"

    if [ $((SLURM_NTASKS % IMAGES)) -ne 0 ]; then
        echo "Error: Total tasks ($SLURM_NTASKS) cannot be evenly divided by IMAGES ($IMAGES)!"
        exit 1
    fi

    if [ ! -f "00/POSCAR" ]; then
        echo "Error: Initial image 00/POSCAR not found!"
        exit 1
    fi
fi

srun --mpi=pmi2 $VASP_EXE > vasp.log

echo "VASP+VTST Job finished at: $(date)"
"""


def _render_w90_template(partition, account, node_name, cpus, mem, walltime, job_name):
    mem_line = _sbatch_mem_line(mem)
    return f"""#!/bin/bash
#SBATCH -p {partition}                # 分区（队列）
#SBATCH -A {account}               # 账户/项目名
#SBATCH -N 1                    # 节点数
#SBATCH -w {node_name}                 # 指定运行节点
#SBATCH --ntasks-per-node={cpus}   # 每节点进程数
{mem_line}
#SBATCH -t {walltime}             # 最大运行时间
#SBATCH -J {job_name}             # 作业名称
#SBATCH -o vasp_%j.out          # 标准输出
#SBATCH -e vasp_%j.err          # 错误输出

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
# 2. 环境配置 (适配 Intel OneAPI 2025.3)
# ==========================================
ulimit -s unlimited

export LD_LIBRARY_PATH=/home/user/conda3/wannier90-3.1.0:/opt/intel/oneapi/mkl/2025.3/lib/intel64:$LD_LIBRARY_PATH

export I_MPI_HYDRA_BOOTSTRAP=slurm
export OMP_NUM_THREADS=1
export MKL_NUM_THREADS=1
export I_MPI_ADAPTIVE_PROGRESS=1

# ==========================================
# 3. 程序路径 (VASP 6.6.0 + Wannier90 3.1.0)
# ==========================================
VASP_EXE="/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin/vasp_std"
# VASP_EXE="/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin/vasp_ncl"

# ==========================================
# 4. 执行计算与完整性检查
# ==========================================
echo "=========================================="
echo "VASP + Wannier90 Job started at: $(date)"
echo "Running on node: $SLURM_JOB_NODELIST"
echo "Allocated CPU cores: $SLURM_NTASKS"
echo "Using VASP: $VASP_EXE"
echo "=========================================="

for file in INCAR POSCAR POTCAR KPOINTS; do
    if [ ! -f "$file" ]; then
        echo "Error: $file not found!"
        exit 1
    fi
done

if grep -iq "LWANNIER90[ ]*=[ ]*\\.TRUE\\." INCAR; then
    echo "LWANNIER90 is set to .TRUE. in INCAR"
    if [ ! -f "wannier90.win" ]; then
        echo "Warning: wannier90.win not detected in current directory!"
    fi
fi

srun --mpi=pmi2 $VASP_EXE > vasp.log

echo "=========================================="
echo "VASP + Wannier90 Job finished at: $(date)"
echo "=========================================="
"""


def generate_slurm_script(script_type="cpu"):
    """智能透视集群各节点并交互生成定制 Slurm 脚本"""
    type_map = {
        'cpu': 'CPU 标准计算 (VASP 6.5.1)',
        'sol': 'VASPsol 溶剂化计算 (VASP 6.3.2)',
        'gpu': 'GPU 加速计算 (VASP 6.6.0 + CUDA 13.1)',
        'vtst': 'VTST NEB 过渡态计算 (VASP 6.4.3)',
        'w90': 'Wannier90 能带插值计算 (VASP 6.6.0)'
    }
    
    label = type_map.get(script_type.lower(), 'CPU 标准计算')
    
    print("\n" + "=" * 105)
    print(f" 🖥️ VASPFLOW SLURM SCRIPT GENERATOR ➡️ [ 目标架构: {label} ]")
    print("=" * 105)

    print("[*] 正在通过 scontrol/lscpu/nvidia-smi 精密透视集群节点硬件配置与负载...")
    nodes_info = get_cluster_hardware_summary()
    node_list = list(nodes_info.keys())

    header = f" {'序号':^6} | {'节点':^10} | {'分区':^9} | {'CPU (空闲/总逻辑/物理)':^24} | {'GPU (空闲/总卡/型号)':^26} | {'内存':^8} | {'状态':^9} |"
    sep_len = len(header)
    print("-" * sep_len)
    print(header)
    print("-" * sep_len)

    for idx, n in enumerate(node_list):
        info = nodes_info[n]
        cpu_str = f"{info['idle_cpus']}/{info['total_cpus']} (物理:{info['phy_cores']})"
        if info['total_gpus'] > 0:
            gpu_str = f"{info['idle_gpus']}/{info['total_gpus']} ({info['gpu_model'][:12]})"
        else:
            gpu_str = "无 GPU"
        print(f" {idx+1:^6d} | {n:^10s} | {info['partition']:^9s} | {cpu_str:^24s} | {gpu_str:^26s} | {info['mem']:^8s} | {info['state']:^9s} |")

    print("-" * sep_len)

    # 1. 交互选择节点
    while True:
        choice = input(f"\n1. 请选择运行计算的目标节点 [1-{len(node_list)}, 回车默认 1]: ").strip() or "1"
        if choice.isdigit() and 1 <= int(choice) <= len(node_list):
            selected_node = node_list[int(choice) - 1]
            break
        print("[-] 输入无效，请输入有效序号！")

    sel_info = nodes_info[selected_node]
    print(f"  [√] 已锁定节点: 【{selected_node}】 (当前状态: {sel_info['state']})")

    # 2. 核心调度与超线程对齐
    phy_cores = sel_info['phy_cores']
    total_threads = sel_info['total_cpus']

    if script_type.lower() == 'gpu':
        max_gpus = sel_info['total_gpus'] if sel_info['total_gpus'] > 0 else 1
        free_g = max(1, sel_info['idle_gpus']) if sel_info['total_gpus'] > 0 else 1
        default_gpu_req = min(1, free_g)
        
        while True:
            gpu_in = input(f"\n2. 请输入申请的 GPU 卡数 [1-{max_gpus}, 回车默认 {default_gpu_req}]: ").strip() or str(default_gpu_req)
            if gpu_in.isdigit() and 1 <= int(gpu_in) <= max_gpus:
                req_gpus = int(gpu_in)
                break
            print("[-] GPU 数量不合法，请重新输入。")
            
        def_cpus_per_gpu = max(1, phy_cores // req_gpus)
        cpu_in = input(f"   -> 每张 GPU 配备的 CPU OpenMP 线程数 [回车推荐物理核均分: {def_cpus_per_gpu}]: ").strip() or str(def_cpus_per_gpu)
        req_cpus_per_gpu = int(cpu_in) if cpu_in.isdigit() else def_cpus_per_gpu
        
        content = _render_gpu_template(
            partition=sel_info['partition'],
            account=selected_node,
            node_name=selected_node,
            gpus=req_gpus,
            cpus_per_gpu=req_cpus_per_gpu,
            mem=sel_info.get('mem_request'),
            walltime="72:00:00",
            job_name="vasp_gpu_calc"
        )
    else:
        print(f"\n2. CPU 并行核数配置 (当前总逻辑线程: {total_threads} | 物理核心数: {phy_cores})")
        print(f"   💡 [超线程最佳实践推荐]: 调用物理核心数 【{phy_cores}】 核以彻底避免多进程抢占与缓存颠簸。")
        cpu_in = input(f"   请输入并行核数 ntasks-per-node [回车默认物理核数: {phy_cores}]: ").strip() or str(phy_cores)
        req_cpus = int(cpu_in) if cpu_in.isdigit() else phy_cores

        if script_type.lower() == 'sol':
            content = _render_sol_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime="72:00:00",
                job_name="vaspsol_calc"
            )
        elif script_type.lower() == 'vtst':
            content = _render_vtst_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime="72:00:00",
                job_name="vasp_neb"
            )
        elif script_type.lower() == 'w90':
            content = _render_w90_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime="72:00:00",
                job_name="vasp_w90"
            )
        else:
            content = _render_cpu_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime="72:00:00",
                job_name="vasp_calculation"
            )

    out_file = Path("vasp_slurm.sh")
    with open(out_file, 'w', encoding='utf-8') as f:
        f.write(content)

    print("\n" + "=" * 105)
    print(f"[√] 🎉 Slurm 启动脚本已成功生成至: {out_file.resolve()}")
    print(f"    • 目标节点: {selected_node} (分区: {sel_info['partition']})")
    if script_type.lower() == 'gpu':
        print(f"    • GPU/CPU 配比: {req_gpus} 张显卡 | 每卡分配 {req_cpus_per_gpu} 核心 OpenMP 线程")
    else:
        print(f"    • CPU 并行核数: {req_cpus} (严格对齐物理核心数，发挥超线程最佳性能)")
    print("=" * 105 + "\n")