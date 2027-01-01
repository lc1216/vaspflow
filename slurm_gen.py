# -*- coding: utf-8 -*-
import json
import os
import posixpath
import sys
import re
import shutil
import subprocess
from pathlib import Path


# ============================================================================
# 机器配置（二进制路径、分区、账户、启动方式等机器相关项的**唯一出口**）
#
# 默认值 = 旧集群的行为，因此在没有配置文件时，生成的脚本与历史版本**逐字节一致**。
# 换机器时**不要改代码**，而是放一个 vaspflow.conf.json：
#
#   加载顺序（前者优先）：
#     1. 环境变量 VASPFLOW_CONFIG 指向的文件
#     2. 当前工作目录的 ./vaspflow.conf.json        （按项目覆盖）
#     3. ~/.config/vaspflow/vaspflow.conf.json      （按机器覆盖）
#     4. 下面的 DEFAULT_CONFIG                      （旧集群）
#
#   示例（新服务器 / OpenMPI + gfortran 编译的 VASP）：
#     {
#       "vasp_exe": {"cpu": "/opt/vasp/vasp.6.5.0/bin/vasp_std",
#                    "vtst": "/opt/vasp/vasp.6.5.0/bin/vasp_std"},
#       "launcher": "mpirun",
#       "account": null,
#       "account_from_node": false,
#       "pin_node": true,
#       "prelude": ["source $HOME/env-vasp.sh"]
#     }
# ============================================================================
DEFAULT_CONFIG = {
    # 各脚本类型的 VASP 可执行文件（None 表示沿用模板里写死的旧路径）
    "vasp_exe": {
        "cpu": None,
        "sol": None,
        "gpu": None,
        "vtst": None,
        "w90": None,
    },
    # 只覆盖"目录"、保留原文件名（vasp_std / vasp_gam / vasp_ncl）。
    # 用于**继承自母版**的作业脚本：不知道它属于哪种类型，但能确定二进制在哪个目录。
    "vasp_bin_dir": None,
    # 启动方式：srun（Slurm 原生，配合 --mpi=）或 mpirun（OpenMPI/MPICH 直接启动）
    "launcher": "srun",
    # srun 的 --mpi 参数：Intel MPI 用 pmi2，OpenMPI 用 pmix（或不设）
    "srun_mpi": "pmi2",
    # 账户：None 表示沿用"用节点名当账户"的旧行为（见 account_from_node）
    "account": None,
    # True = 旧行为（-A <节点名>）；False = 不写 -A
    "account_from_node": True,
    # 是否用 -w 把作业钉到具体节点（单节点机器建议 True）
    "pin_node": True,
    # 墙钟
    "walltime": "72:00:00",
    # 分区（分区队列）；None 表示沿用各模板内置的旧分区
    "partition": None,
    # LOBSTER 后处理脚本的内存申请；None 表示沿用旧模板的 "350G"
    "lobster_mem": None,
    # 环境行：追加在 ulimit 之后（可选）
    "prelude": [],
    # 整体替换"2. 环境配置"整段（可选）。
    #   null            -> 用模板内置的环境块（旧集群行为）
    #   ["行", ...]     -> 所有脚本类型都用这段
    #   {"gpu": [...], "default": [...]} -> 按脚本类型分别指定
    # 用途：模板里的 NVHPC/CUDA/OneAPI 版本路径是写死的，换机器后必须整段换掉
    # （典型症状：OPAL_PREFIX 指向不存在的目录 -> OpenMPI 直接崩）。
    "env_block": None,
    # 控制台标题里的"目标架构"文字（机器相关，默认沿用旧集群的写法）
    #   {"cpu": "CPU 标准计算 (VASP 6.5.0)", "gpu": "GPU 加速计算 (VASP 6.5.0 + CUDA 13.0)"}
    "type_labels": {},
}

# 匹配模板里的"2. 环境配置"整段：从 `# 2. 环境配置` 到 `# 3. ` 之前（含分隔线）
_ENV_BLOCK_RE = re.compile(r'(?ms)^# 2\. 环境配置.*?\n(?=# 3\. )')

CONFIG = dict(DEFAULT_CONFIG)


def _config_paths():
    # 机器配置专用环境变量优先；兼容旧的 VASPFLOW_CONFIG（若它指向工具配置会在加载时忽略）
    machine_env = os.environ.get("VASPFLOW_MACHINE_CONFIG")
    if machine_env:
        yield Path(machine_env)
    env = os.environ.get("VASPFLOW_CONFIG")
    if env:
        yield Path(env)
    yield Path("vaspflow.conf.json")
    yield Path.home() / ".config" / "vaspflow" / "vaspflow.conf.json"


def _deep_merge(base, extra):
    out = dict(base or {})
    for k, v in (extra or {}).items():
        if isinstance(v, dict) and isinstance(out.get(k), dict):
            out[k] = _deep_merge(out[k], v)
        else:
            out[k] = v
    return out


def _load_config(verbose=True):
    """按优先级加载机器配置；找不到就用内置默认（旧集群行为）"""
    global CONFIG
    cfg = _deep_merge(DEFAULT_CONFIG, {})
    src = "内置默认（旧集群）"
    for p in _config_paths():
        if not p.is_file():
            continue
        try:
            data = json.loads(p.read_text(encoding='utf-8'))
            if not isinstance(data, dict):
                raise ValueError("配置根节点必须是 JSON 对象")
            # 兼容误把工具配置（.vaspflow.json，含 tools 段）设成 VASPFLOW_CONFIG 的情况
            if "tools" in data and not any(k in data for k in (
                    "vasp_exe", "vasp_bin_dir", "launcher", "account",
                    "account_from_node", "pin_node", "walltime", "partition",
                    "lobster_mem", "prelude",
                    "env_block", "type_labels")):
                print(f"[!] {p} 看起来是外部工具配置（.vaspflow.json），已跳过机器配置加载")
                continue
            cfg = _deep_merge(cfg, data)
            src = str(p.resolve())
            break
        except Exception as e:                       # noqa: BLE001
            print(f"[!] 配置解析失败，已忽略 {p}: {e!r}")
    CONFIG = cfg
    if verbose:
        print(f"[*] 机器配置: {src}")
    return cfg


def _apply_machine_profile(text, script_type="cpu"):
    """把 CONFIG 叠加到渲染好的脚本文本上。

    默认配置下所有替换条件都不成立，因此返回值与入参**完全一致**——
    这是"旧机器行为不变"的保证。
    """
    cfg = CONFIG or DEFAULT_CONFIG

    # ------------------ VASP 可执行文件 ------------------
    # 分两种情况，规则不同：
    #
    # ① 生成器路径（script_type 明确，如 vaspflow.py gpu）：按 vasp_exe[类型]
    #    **无条件**替换 —— 那是用户在配置里显式指定的，属于权威设置。
    #
    # ② 继承来的脚本（script_type=None，只知道 vasp_bin_dir）：**必须带存在性守卫**
    #    原路径在本机存在就绝不动它。因为 CPU 版与 GPU 版都叫 vasp_std，只是目录
    #    不同（vasp.6.5.0/bin 与 vasp.6.5.0-gpu/bin），而 vasp_bin_dir 只有一个
    #    全局值 —— 无脑改目录会把正确的 GPU 脚本改成 CPU 脚本，作业就跑在 CPU 上、
    #    GPU 全程 0%。多版本共存（6.3.2 / 6.4.3 / 6.5.0）时同理。
    exe_by_type = (cfg.get('vasp_exe') or {}).get(script_type)
    bin_dir = cfg.get('vasp_bin_dir')
    _EXE_RE = r'(?m)^(VASP_EXE=")([^"]*)(")'
    _EXE_COMMENTED_RE = r'(?m)^(#\s*VASP_EXE=")([^"]*)(")'

    # 继承来的脚本不知道类型：若所有非空 vasp_exe 都指向同一目录，可安全派生 bin_dir
    if not bin_dir and script_type is None:
        _dirs = {posixpath.dirname(str(v).replace("\\", "/"))
                 for v in (cfg.get('vasp_exe') or {}).values() if v}
        if len(_dirs) == 1:
            bin_dir = next(iter(_dirs))

    if exe_by_type:
        # 生效行使用用户配置的完整可执行文件名；被注释的备用行（如 vasp_gam）只换目录
        def _retarget_active(m):
            return f'{m.group(1)}{exe_by_type}{m.group(3)}'

        def _retarget_commented(m):
            new_path = posixpath.join(posixpath.dirname(exe_by_type),
                                      posixpath.basename(m.group(2)))
            return f'{m.group(1)}{new_path}{m.group(3)}'
        text = re.sub(_EXE_RE, _retarget_active, text)
        text = re.sub(_EXE_COMMENTED_RE, _retarget_commented, text)

    elif bin_dir:
        def _retarget_guarded(m):
            old = m.group(2)
            if Path(old).is_file():          # 原路径在本机有效 -> 保持不动
                return m.group(0)
            cand = posixpath.join(bin_dir, posixpath.basename(old))
            if Path(cand).is_file():         # 新路径有效 -> 才替换
                return f'{m.group(1)}{cand}{m.group(3)}'
            return m.group(0)                # 新路径也不存在 -> 保守不动
        text = re.sub(_EXE_RE, _retarget_guarded, text)
        text = re.sub(_EXE_COMMENTED_RE, _retarget_guarded, text)

    # 2) 启动方式
    launcher = (cfg.get('launcher') or '').lower()
    if launcher == 'mpirun':
        text = re.sub(r'(?m)^srun --mpi=\S+\s+\$VASP_EXE',
                      'mpirun -np $SLURM_NTASKS $VASP_EXE', text)
    elif launcher == 'srun' and cfg.get('srun_mpi'):
        text = re.sub(r'(?m)^srun --mpi=\S+\s+\$VASP_EXE',
                      f'srun --mpi={cfg["srun_mpi"]} $VASP_EXE', text)

    # 3) 账户（-A）
    acct = cfg.get('account')
    if acct:
        text = re.sub(r'(?m)^#SBATCH -A \S+', f'#SBATCH -A {acct}', text)
    elif acct is not None or not cfg.get('account_from_node', True):
        text = re.sub(r'(?m)^#SBATCH -A \S+.*$',
                      '# 未设置账户（account=null 且 account_from_node=false）', text)

    # 4) 是否钉节点（-w）
    if cfg.get('pin_node', True) is False:
        text = re.sub(r'(?m)^#SBATCH -w \S+.*$', '# 未固定节点（pin_node=false）', text)

    # 4.5) 分区（-p）
    part = cfg.get('partition')
    if part:
        text = re.sub(r'(?m)^#SBATCH -p \S+', f'#SBATCH -p {part}', text)

    # 5) 墙钟
    if cfg.get('walltime'):
        text = re.sub(r'(?m)^#SBATCH -t \S+.*$',
                      f'#SBATCH -t {cfg["walltime"]}             # 最大运行时间', text)

    # 5.5) 整体替换"2. 环境配置"整段（模板里的 NVHPC/CUDA/OneAPI 路径是写死的）
    eb = cfg.get('env_block')
    if isinstance(eb, dict):
        eb = eb.get(script_type) or eb.get('default')
    if eb and _ENV_BLOCK_RE.search(text):
        block = ("# 2. 环境配置（由 vaspflow 机器配置覆盖）\n"
                 "# ==========================================\n"
                 + ''.join(f'{ln}\n' for ln in eb)
                 + "# ==========================================\n")
        text = _ENV_BLOCK_RE.sub(lambda _m: block, text, count=1)

    # 6) 追加环境行（例如 source $HOME/env-vasp.sh）；已存在的行不重复添加
    #    支持按类型区分：{"cpu": [...], "gpu": [...]}；列表形式则对所有类型生效
    prelude = cfg.get('prelude') or []
    if isinstance(prelude, dict):
        prelude = prelude.get(script_type) or []
    if prelude:
        marker = 'ulimit -s unlimited\n'
        missing = [ln for ln in prelude if ln not in text]
        if marker in text and missing:
            block = ''.join(f'{ln}\n' for ln in missing)
            text = text.replace(marker, marker + block, 1)

    return text


def patch_job_script(work_dir, script_name="vasp_slurm.sh"):
    """对**已存在**的作业脚本就地应用当前机器配置。

    用于所有"复制母版脚本"的流程（cell / geo_opt / defect_opt / dos / bader / neb /
    aimd / freq / wf ...）：母版脚本是在旧机器上生成的，直接拷到新机器会指向不存在的
    二进制、用错 MPI 启动方式。这里只改机器相关的那几行（VASP 路径、启动方式、
    账户、钉节点、墙钟、环境注入），其余内容原样保留。

    默认配置（旧集群）下不改动任何字节；重复调用是幂等的。
    返回 True 表示文件被改动。
    """
    p = Path(work_dir) / script_name
    if not p.is_file() or p.stat().st_size == 0:
        return False
    _load_config(verbose=False)
    try:
        old = p.read_text(encoding='utf-8', errors='ignore')
    except Exception:
        return False
    # script_type=None：不走 vasp_exe[类型]，只走 vasp_bin_dir 等通用项
    new = _apply_machine_profile(old, None)
    if new == old:
        return False
    try:
        p.write_text(new, encoding='utf-8')
        return True
    except Exception:
        return False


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


def _ask_mem_request(sel_info):
    """把探测到的节点内存摆出来，让用户决定 --mem 申请多少。

    返回 "NG" 或 None（None = 不设限制，交 Slurm 分配整节点内存）。
    上限取节点 Slurm RealMemory 的 95%（和自动推荐一致，避免申请不到）。
    """
    cap_str = sel_info.get('mem_request') or ''
    cap = 0
    if cap_str.endswith('G') and cap_str[:-1].isdigit():
        cap = int(cap_str[:-1])
    node_mem = sel_info.get('mem', 'N/A')
    print(f"\n3. 内存配置（节点内存 {node_mem}"
          + (f"，Slurm 可申请上限约 {cap}G" if cap else "，未探测到上限") + "）")
    if cap:
        print(f"   直接回车 = {cap}G（推荐，留 5% 给系统）；输入 0 = 不设限制")
        raw = input(f"   -> 申请内存 --mem (GB) [回车默认 {cap}]: ").strip()
        if raw == '0':
            print("   [√] 不设 --mem 限制（整节点内存）")
            return None
        if not raw:
            print(f"   [√] --mem={cap}G")
            return f"{cap}G"
        if raw.isdigit() and 1 <= int(raw) <= cap:
            print(f"   [√] --mem={int(raw)}G")
            return f"{int(raw)}G"
        print(f"   [!] 超出可申请范围，改用 {cap}G")
        return f"{cap}G"
    raw = input("   -> 申请内存 --mem (GB，回车不设限制): ").strip()
    if raw.isdigit() and int(raw) > 0:
        print(f"   [√] --mem={int(raw)}G")
        return f"{int(raw)}G"
    print("   [√] 不设 --mem 限制")
    return None


def _sbatch_mem_line(mem):
    """生成 ``#SBATCH --mem`` 那一行；``mem`` 为空时**不设内存限制**。

    探测不到节点的 Slurm ``RealMemory`` 时，宁可让 Slurm 分配整节点内存，
    也不要写死一个（如 350G）可能超过节点的数——那正是提交被拒的另一个来源。
    """
    if not mem:
        return "#SBATCH --mem 未设置：交由 Slurm 分配整节点内存"
    return f"#SBATCH --mem={mem}              # 内存限制（默认取节点 RealMemory 的 95%，可交互调整）"


def _parse_scontrol_node(node_name):
    """通过 scontrol show node 精确读取 Slurm 登记的节点硬件与分配状态"""
    info = {
        'ok': False,
        'total_cpus': 0,
        'alloc_cpus': 0,
        'real_mem': 'N/A',
        'real_mem_mb': 0,
        'total_gpus': 0,
        'alloc_gpus': 0,
        'gpu_type': 'None',
        'state': 'unknown',
        'partition': 'debug',
        'threads_per_core': 0
    }
    try:
        res = subprocess.run(["scontrol", "show", "node", node_name], capture_output=True, text=True)
        if res.returncode == 0 and res.stdout.strip():
            info['ok'] = True
            text = res.stdout
            
            m_cpu = re.search(r'CPUTot=(\d+)', text)
            if m_cpu: info['total_cpus'] = int(m_cpu.group(1))

            m_tpc = re.search(r'ThreadsPerCore=(\d+)', text)
            if m_tpc: info['threads_per_core'] = int(m_tpc.group(1))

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


def lspci_gpu_details():
    """解析 `lspci -nnk -d 10de:` 得到每张 NVIDIA 卡的驱动绑定情况。

    返回 [{'bus','model','driver'}]；driver 可能是 'nvidia'、'vfio-pci' 或 ''（未绑定）。
    """
    try:
        res = subprocess.run(["lspci", "-nnk", "-d", "10de:"], capture_output=True, text=True, timeout=10)
        if res.returncode != 0:
            return []
        devices = []
        for line in res.stdout.splitlines():
            if line and not line[0].isspace():
                m = re.match(r"^([0-9a-fA-F:.]+)\s+.*?NVIDIA Corporation\s+(.*)$", line)
                if not m:
                    continue
                desc = re.sub(r"\s*\[[0-9a-fA-F]{4}:[0-9a-fA-F]{4}\].*$", "", m.group(2)).strip()
                m_mod = re.search(r"\[([^\]]+)\]\s*(?:\(rev .*\))?$", desc)
                devices.append({
                    "bus": m.group(1),
                    "model": m_mod.group(1) if m_mod else "NVIDIA GPU",
                    "driver": "",
                })
            elif "Kernel driver in use:" in line and devices:
                devices[-1]["driver"] = line.split(":", 1)[1].strip()
        return devices
    except Exception:
        return []


def lspci_gpus():
    """通过 lspci 识别 NVIDIA 显卡（驱动未加载时也能知道硬件数量）。

    返回 (count, model)；其中 model 取型号方括号里的短名（如 A10）。
    """
    details = lspci_gpu_details()
    if not details:
        return 0, ""
    return len(details), details[0]["model"]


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

    # 3. nvidia-smi（驱动可用时）；失败则用 lspci 识别硬件数量与驱动绑定
    hw['gpu_driver_ok'] = False
    hw['gpu_mismatch'] = None
    hw['gpu_binding'] = None
    if shutil.which("nvidia-smi"):
        try:
            res = subprocess.run(["nvidia-smi", "--query-gpu=gpu_name", "--format=csv,noheader"], capture_output=True, text=True)
            if res.returncode == 0:
                gpu_names = [x.strip() for x in res.stdout.strip().splitlines() if x.strip()]
                if gpu_names:
                    hw['gpus'] = len(gpu_names)
                    hw['gpu_model'] = gpu_names[0]
                    hw['gpu_driver_ok'] = True
        except Exception:
            pass

    details = lspci_gpu_details()
    if details:
        binding = {"nvidia": 0, "vfio": 0, "none": 0}
        for d in details:
            drv = d["driver"].lower()
            if drv.startswith("nvidia"):
                binding["nvidia"] += 1
            elif "vfio" in drv:
                binding["vfio"] += 1
            else:
                binding["none"] += 1
        hw['gpu_binding'] = binding
        n_cards, model = len(details), details[0]["model"]
        if hw['gpus'] == 0:
            hw['gpus'] = n_cards
            hw['gpu_model'] = model
        elif n_cards > hw['gpus']:
            # 驱动已加载但暴露的卡数少于 lspci 硬件数（如部分卡被 vfio-pci 接管/初始化失败）
            hw['gpu_mismatch'] = (hw['gpus'], n_cards)

    return hw


def get_cluster_hardware_summary():
    """综合 Slurm 与原生硬件信息，生成准确的节点资产清单"""
    nodes = {}

    # 获取所有注册的节点列表
    node_names = []
    sinfo_fallback = {}
    try:
        res = subprocess.run(["sinfo", "-N", "-h", "-o", "%N|%P|%T|%G"], capture_output=True, text=True)
        for line in res.stdout.strip().splitlines():
            parts = line.split("|")
            if len(parts) >= 4:
                n = parts[0].strip()
                sinfo_fallback[n] = {
                    'partition': parts[1].strip().rstrip('*'),
                    'state': parts[2].strip(),
                    'gres': parts[3].strip(),
                }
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
        fb = sinfo_fallback.get(n)
        if fb:
            if slurm_info['state'] == 'unknown':
                slurm_info['state'] = fb.get('state') or slurm_info['state']
            if slurm_info['partition'] == 'debug' and fb.get('partition'):
                slurm_info['partition'] = fb['partition']
            if slurm_info['total_gpus'] == 0:
                gres = fb.get('gres', '')
                if "gpu" in gres.lower():
                    mg = re.search(r'gpu:([^:]+):(\d+)', gres, re.IGNORECASE)
                    if mg:
                        slurm_info['gpu_type'] = mg.group(1)
                        slurm_info['total_gpus'] = int(mg.group(2))
                    else:
                        mg = re.search(r'gpu:(\d+)', gres, re.IGNORECASE)
                        if mg:
                            slurm_info['total_gpus'] = int(mg.group(1))
                            slurm_info['gpu_type'] = "GPU"
        
        # 融合与校准
        tot_cpu = slurm_info['total_cpus'] if slurm_info['total_cpus'] > 0 else native_hw['total_threads']
        alloc_cpu = slurm_info['alloc_cpus']
        idle_cpu = max(0, tot_cpu - alloc_cpu)
        
        # 物理核数按“该节点自己的 CPUTot / ThreadsPerCore”计算（不能拿登录节点的
        # lscpu 结果套到所有节点）；只有 Slurm 没有返回时才退回本机探测值。
        node_tpc = slurm_info.get('threads_per_core') or 0
        if slurm_info['total_cpus'] > 0:
            if node_tpc <= 0:
                node_tpc = native_hw['threads_per_core'] if len(node_names) == 1 else 1
            phy_cores = max(1, tot_cpu // max(1, node_tpc))
        else:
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
            'gpu_driver_ok': native_hw.get('gpu_driver_ok', True),
            'gpu_mismatch': native_hw.get('gpu_mismatch'),
            'gpu_binding': native_hw.get('gpu_binding'),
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
    # 先加载机器配置：标题里的"目标架构"文字也来自配置，顺序不能颠倒
    _load_config()

    type_map = {
        'cpu': 'CPU 标准计算 (VASP 6.5.1)',
        'sol': 'VASPsol 溶剂化计算 (VASP 6.3.2)',
        'gpu': 'GPU 加速计算 (VASP 6.6.0 + CUDA 13.1)',
        'vtst': 'VTST NEB 过渡态计算 (VASP 6.4.3)',
        'w90': 'Wannier90 能带插值计算 (VASP 6.6.0)'
    }
    
    if script_type.lower() not in type_map:
        print(f"[-] 未知的脚本类型 '{script_type}'；可选: {', '.join(type_map)}")
        return 1
    label = (CONFIG.get('type_labels') or {}).get(
        script_type.lower(), type_map.get(script_type.lower(), 'CPU 标准计算'))
    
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
            warn = "" if info.get('gpu_driver_ok', True) else " ⚠"
            gpu_str = f"{info['idle_gpus']}/{info['total_gpus']} ({info['gpu_model'][:12]}){warn}"
        else:
            gpu_str = "无 GPU"
        print(f" {idx+1:^6d} | {n:^10s} | {info['partition']:^9s} | {cpu_str:^24s} | {gpu_str:^26s} | {info['mem']:^8s} | {info['state']:^9s} |")

    print("-" * sep_len)

    for _n, _info in nodes_info.items():
        if _info['total_gpus'] > 0 and not _info.get('gpu_driver_ok', True):
            print(f"[!] 节点 {_n}: 检测到 {_info['total_gpus']} 张 GPU（{_info['gpu_model']}），"
                  f"但 nvidia-smi 不可用 —— NVIDIA 驱动未加载/异常，GPU 作业目前无法运行。")
        elif _info['total_gpus'] == 0 and not _info['gpu_driver_ok']:
            print(f"[!] 节点 {_n}: 未识别到 GPU（nvidia-smi 不可用，lspci 也没列出 NVIDIA 显卡）。")
        if _info.get('gpu_mismatch'):
            _smi_n, _lspci_n = _info['gpu_mismatch']
            print(f"[!] 节点 {_n}: nvidia-smi 仅暴露 {_smi_n} 张 GPU，但 lspci 显示 {_lspci_n} 张 NVIDIA 卡 —— "
                  f"部分卡未被驱动接管（如 vfio-pci）或初始化失败。")
        if _info.get('gpu_binding'):
            _b = _info['gpu_binding']
            if _b['vfio'] or (_b['none'] and not _info['gpu_driver_ok']) or _b['nvidia'] < _info['total_gpus']:
                print(f"[!] 节点 {_n}: lspci GPU 驱动绑定: nvidia {_b['nvidia']} 张, "
                      f"vfio-pci {_b['vfio']} 张, 未绑定 {_b['none']} 张"
                      f"（vfio-pci/未绑定 的卡当前不能用于 VASP 计算）。")
        if _info.get('state') == 'unknown':
            print(f"[!] 节点 {_n}: 无法从 Slurm 读取节点状态（scontrol/sinfo 无有效返回），"
                  f"提交后可能一直 PD (ReqNodeNotAvail)；请检查 scontrol show node {_n}。")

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
        if sel_info['total_gpus'] > 0 and sel_info['idle_gpus'] == 0:
            print("  [!] 当前节点没有空闲 GPU（已被占用）；作业会排队等待 GPU 空闲。")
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

        sel_info['mem_request'] = _ask_mem_request(sel_info)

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

        sel_info['mem_request'] = _ask_mem_request(sel_info)

        if script_type.lower() == 'sol':
            content = _render_sol_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime=CONFIG.get('walltime') or "72:00:00",
                job_name="vaspsol_calc"
            )
        elif script_type.lower() == 'vtst':
            content = _render_vtst_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime=CONFIG.get('walltime') or "72:00:00",
                job_name="vasp_neb"
            )
        elif script_type.lower() == 'w90':
            content = _render_w90_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime=CONFIG.get('walltime') or "72:00:00",
                job_name="vasp_w90"
            )
        else:
            content = _render_cpu_template(
                partition=sel_info['partition'],
                account=selected_node,
                node_name=selected_node,
                cpus=req_cpus,
                mem=sel_info.get('mem_request'),
                walltime=CONFIG.get('walltime') or "72:00:00",
                job_name="vasp_calculation"
            )

    out_file = Path("vasp_slurm.sh")
    content = _apply_machine_profile(content, script_type.lower())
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
    return 0
