# -*- coding: utf-8 -*-
"""Level 1 脚本层 —— 探测集群 + 渲染/写出作业脚本。

**全仓唯一写作业脚本的地方**（``write_job_script``）。领域层只允许
「继承母版脚本」或「调 ``write_job_script`` 生成一份」，不得自己拼 bash 字符串。

三层结构：

* 探测：``probe_cluster`` / ``get_cluster_hardware_summary``（``scontrol``/``sinfo``/
  ``lscpu``/``nvidia-smi``；全都没有时返回空表并告警，绝不抛异常——离线可跑）
* 渲染：``_render_ssmp_template`` / ``_render_psmp_template`` / ``_render_gpu_template``
  / ``_render_popt_template``，**统一签名**
  ``(partition, account, node_name, cpus, mem, walltime, job_name, **kw)``
* 入口：``write_job_script``（程序化写文件）、``generate_slurm_script``（CLI 交互入口）

二进制路径 / module / 分区名**一处都不在本文件里**：全部来自 ``cp2kflow.conf.json``
（skill 记录的 ``slurm_gen.py`` 硬编码债，这里刻意不继承）。
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

CONFIG_ENV = "FLOW_CONFIG"
CONFIG_NAME = "cp2kflow.conf.json"
DEFAULT_SCRIPT_NAME = "cp2k.slurm"

_CONFIG_CACHE = {}


# ---------------------------------------------------------------------------
# 配置（唯一来源）
# ---------------------------------------------------------------------------


def config_path():
    env = os.environ.get(CONFIG_ENV)
    if env:
        return Path(env)
    return Path(__file__).resolve().parent / CONFIG_NAME


def load_config(path=None, refresh=False):
    """读集群配置。URL/路径只在这里解析，其余模块一律用返回的 dict。"""
    p = Path(path) if path else config_path()
    key = str(p.resolve())
    if refresh or key not in _CONFIG_CACHE:
        if not p.exists():
            raise FileNotFoundError(f"缺少集群配置 {p}（可用 {CONFIG_ENV} 指向别的 JSON）")
        with open(p, "r", encoding="utf-8") as fh:
            _CONFIG_CACHE[key] = json.load(fh)
    return _CONFIG_CACHE[key]


def cluster_config(cfg=None):
    return (cfg or load_config()).get("cluster", {})


def profile(name=None, cfg=None):
    """取一个资源档案（cpu/mpi/gpu）；``name`` 为空时用 ``default_profile``。"""
    cl = cluster_config(cfg)
    profiles = cl.get("profiles", {})
    name = name or cl.get("default_profile") or "cpu"
    if name not in profiles:
        raise KeyError(f"未知资源档案 '{name}'，可选: {sorted(profiles)}")
    merged = dict(profiles[name])
    merged["profile"] = name
    return merged


def _executable_expr(script_type, cl):
    """返回 shell 表达式：``$CP2K_ROOT/bin/cp2k.<variant>``（路径来自配置，不写死）。"""
    exe_rel = cl.get("executables", {}).get(script_type)
    if not exe_rel:
        raise KeyError(f"配置里没有 script_type='{script_type}' 的可执行文件")
    return f'${cl.get("root_env", "CP2K_ROOT")}/{exe_rel}'


# ---------------------------------------------------------------------------
# 探测层
# ---------------------------------------------------------------------------


def _run(argv):
    import subprocess

    try:
        res = subprocess.run(argv, capture_output=True, text=True, errors="replace")
        return res.returncode, res.stdout or ""
    except (OSError, ValueError):
        return 127, ""


def _parse_scontrol_nodes(text):
    nodes = []
    for block in re.split(r"\n(?=NodeName=)", text.strip()):
        if not block.strip():
            continue
        fields = dict(re.findall(r"(\w+)=(\S+)", block.replace("\n", " ")))
        if "NodeName" not in fields:
            continue
        gres = fields.get("Gres", "")
        m = re.search(r"gpu:(\d+)", gres)
        nodes.append(
            {
                "name": fields["NodeName"],
                "partitions": [p.rstrip("*") for p in fields.get("Partitions", "").split(",") if p],
                "state": fields.get("State", "?"),
                "cpus": int(fields.get("CPUTot", "0") or 0),
                "cpus_alloc": int(fields.get("CPUAlloc", "0") or 0),
                "mem_mb": int(fields.get("RealMemory", "0") or 0),
                "gpus": int(m.group(1)) if m else 0,
                "source": "scontrol",
            }
        )
    return nodes


def _parse_sinfo(text):
    nodes = []
    for line in text.splitlines():
        tok = line.split()
        if len(tok) < 5:
            continue
        name, part, state, cpus, mem = tok[0], tok[1], tok[2], tok[3], tok[4]
        gpus = 0
        if len(tok) > 5:
            m = re.search(r"gpu:(\d+)", tok[-1])
            gpus = int(m.group(1)) if m else 0
        try:
            cpus_i, mem_i = int(cpus), int(float(mem))
        except ValueError:
            continue
        nodes.append(
            {
                "name": name,
                "partitions": [part.rstrip("*")],
                "state": state,
                "cpus": cpus_i,
                "cpus_alloc": 0,
                "mem_mb": mem_i,
                "gpus": gpus,
                "source": "sinfo",
            }
        )
    return nodes


def _probe_local():
    """没有 Slurm 时的本机兜底探测（离线环境也能给出一行可用资源）。"""
    code, out = _run(["nproc"])
    cpus = int(out.strip()) if code == 0 and out.strip().isdigit() else (os.cpu_count() or 1)
    gpus = 0
    code, out = _run(["nvidia-smi", "--query-gpu=name", "--format=csv,noheader"])
    if code == 0:
        gpus = len([line for line in out.splitlines() if line.strip()])
    return [
        {
            "name": "localhost",
            "partitions": ["(local)"],
            "state": "idle",
            "cpus": cpus,
            "cpus_alloc": 0,
            "mem_mb": 0,
            "gpus": gpus,
            "source": "local",
        }
    ]


def probe_cluster():
    """返回节点表（可能为空）。优先 ``scontrol show node``，退化到 ``sinfo``，再退化到本机。"""
    code, out = _run(["scontrol", "show", "node"])
    nodes = _parse_scontrol_nodes(out) if code == 0 else []
    if not nodes:
        code, out = _run(["sinfo", "-h", "-N", "-o", "%N %P %t %c %m %G"])
        nodes = _parse_sinfo(out) if code == 0 else []
    if not nodes:
        nodes = _probe_local()
        print("[!] 未探测到 Slurm 节点（离线环境？），退化为本机资源表", file=sys.stderr)
    return nodes


def get_cluster_hardware_summary(nodes=None):
    """打印节点表并返回它。"""
    nodes = probe_cluster() if nodes is None else nodes
    if not nodes:
        print("[-] 集群资源表为空")
        return nodes
    print("【集群资源表】")
    print(f"  {'节点':<20}{'分区':<16}{'状态':<12}{'核数':>6}{'空闲':>6}{'内存MB':>9}{'GPU':>5}  来源")
    for n in nodes:
        free = max(0, n["cpus"] - n.get("cpus_alloc", 0))
        print(
            f"  {n['name']:<20}{','.join(n['partitions']):<16}{n['state']:<12}"
            f"{n['cpus']:>6}{free:>6}{n['mem_mb']:>9}{n['gpus']:>5}  {n['source']}"
        )
    return nodes


# ---------------------------------------------------------------------------
# 渲染层（统一签名；只渲染字符串，不落盘）
# ---------------------------------------------------------------------------


def _common_header(partition, account, node_name, cpus, mem, walltime, job_name, omp_threads, gpus=None,
                   cpus_per_gpu=None):
    lines = [
        "#!/bin/bash",
        "# =======================================================================",
        "# 由 cp2kflow / slurm_gen_cp2k 生成 —— 可读、可手改。",
        "# 二进制路径与分区名来自 cp2kflow.conf.json（本文件不含硬编码路径）。",
        "# =======================================================================",
        f"#SBATCH --job-name={job_name}",
        f"#SBATCH --partition={partition}",
    ]
    if account:
        lines.append(f"#SBATCH --account={account}")
    if node_name:
        lines.append(f"#SBATCH --nodelist={node_name}")
    lines.append("#SBATCH --nodes=1")
    if gpus:
        lines.append(f"#SBATCH --gres=gpu:{gpus}")
        lines.append(f"#SBATCH --ntasks={cpus}")
        if cpus_per_gpu:
            lines.append(f"#SBATCH --cpus-per-gpu={cpus_per_gpu}")
    else:
        lines.append(f"#SBATCH --ntasks={cpus}")
        lines.append(f"#SBATCH --cpus-per-task={omp_threads}")
    lines += [
        f"#SBATCH --mem={mem}",
        f"#SBATCH --time={walltime}",
        "#SBATCH --output=slurm-%j.out",
        "#SBATCH --error=slurm-%j.err",
        "",
        "set -u",
        "ulimit -s unlimited 2>/dev/null || true",
    ]
    return lines


def _body(script_type, cl, job_name, omp_threads, inp, out, modules, launcher, extra_exports=None):
    root_env = cl.get("root_env", "CP2K_ROOT")
    root = cl.get("root", "")
    exe = _executable_expr(script_type, cl)
    lines = [
        "",
        f': "${{{root_env}:={root}}}"',
        f'CP2K_EXE="{exe}"',
        f'INP="${{CP2K_INP:-{inp}}}"',
        f'OUT="${{CP2K_OUT:-{out}}}"',
        f"export OMP_NUM_THREADS={omp_threads}",
    ]
    data_dir = cl.get("data_dir")
    if data_dir:
        lines.append(f'export CP2K_DATA_DIR="${{CP2K_DATA_DIR:-{data_dir}}}"')
    for key, value in (extra_exports or {}).items():
        lines.append(f'export {key}="{value}"')
    lines.append("")
    if modules:
        lines.append("# --- 环境模块（来自配置） ---")
        lines += list(modules)
        lines.append("")
    lines += [
        "# --- 必需输入存在性检查：缺文件直接失败，不要空跑到超时 ---",
        'for f in "$INP"; do',
        '  if [ ! -s "$f" ]; then echo "[cp2kflow] 缺少必需输入 $f" >&2; exit 1; fi',
        "done",
        '[ -x "$CP2K_EXE" ] || echo "[cp2kflow] [!] 找不到可执行文件 $CP2K_EXE（离线演练可忽略）" >&2',
        "",
        "# --- 清理子进程，避免孤儿占核 ---",
        "trap 'kill 0' EXIT INT TERM",
        "echo \"[cp2kflow] START $(date '+%F %T') on $(hostname) job=" + job_name + "\"",
    ]
    run_parts = []
    if launcher:
        run_parts.append(launcher.replace("{cpus}", str(omp_threads)))
    run_parts.append('"$CP2K_EXE" -i "$INP" -o "$OUT"')
    lines += [
        "set -o pipefail",
        " ".join(run_parts) + " 2>&1 | tee cp2k_run.log",
        "rc=${PIPESTATUS[0]}",
        "echo \"[cp2kflow] END $(date '+%F %T') rc=$rc\"",
        "exit $rc",
        "",
    ]
    return lines


def _render_ssmp_template(partition, account, node_name, cpus, mem, walltime, job_name, **kw):
    """单节点 OpenMP 串行版（``cp2k.ssmp``）。"""
    cl = kw.get("cluster") or cluster_config()
    lines = _common_header(partition, account, node_name, cpus, mem, walltime, job_name,
                           kw.get("omp_threads", 1), kw.get("gpus"), kw.get("cpus_per_gpu"))
    lines += _body("ssmp", cl, job_name, kw.get("omp_threads", 1), kw.get("inp", "cp2k.inp"),
                   kw.get("out", "cp2k.out"), kw.get("modules") or cl.get("modules", []),
                   kw.get("launcher", ""), kw.get("extra_exports"))
    return "\n".join(lines)


def _render_psmp_template(partition, account, node_name, cpus, mem, walltime, job_name, **kw):
    """MPI+OpenMP 版（``cp2k.psmp``），默认经 ``srun`` 起。"""
    cl = kw.get("cluster") or cluster_config()
    launcher = kw.get("launcher")
    if launcher is None:
        launcher = cl.get("launchers", {}).get("psmp", "")
    lines = _common_header(partition, account, node_name, cpus, mem, walltime, job_name,
                           kw.get("omp_threads", 1), kw.get("gpus"), kw.get("cpus_per_gpu"))
    lines += _body("psmp", cl, job_name, kw.get("omp_threads", 1), kw.get("inp", "cp2k.inp"),
                   kw.get("out", "cp2k.out"), kw.get("modules") or cl.get("modules", []),
                   launcher, kw.get("extra_exports"))
    return "\n".join(lines)


def _render_popt_template(partition, account, node_name, cpus, mem, walltime, job_name, **kw):
    """纯 MPI 版（``cp2k.popt``）。"""
    cl = kw.get("cluster") or cluster_config()
    launcher = kw.get("launcher")
    if launcher is None:
        launcher = cl.get("launchers", {}).get("popt", "")
    lines = _common_header(partition, account, node_name, cpus, mem, walltime, job_name,
                           kw.get("omp_threads", 1), kw.get("gpus"), kw.get("cpus_per_gpu"))
    lines += _body("popt", cl, job_name, kw.get("omp_threads", 1), kw.get("inp", "cp2k.inp"),
                   kw.get("out", "cp2k.out"), kw.get("modules") or cl.get("modules", []),
                   launcher, kw.get("extra_exports"))
    return "\n".join(lines)


def _render_gpu_template(partition, account, node_name, cpus, mem, walltime, job_name, **kw):
    """GPU 版：``--gres=gpu:N`` + ``--cpus-per-gpu``。"""
    cl = kw.get("cluster") or cluster_config()
    gpus = kw.get("gpus", 1)
    launcher = kw.get("launcher")
    if launcher is None:
        launcher = cl.get("launchers", {}).get("gpu", "")
    lines = _common_header(partition, account, node_name, cpus, mem, walltime, job_name,
                           kw.get("omp_threads", 1), gpus, kw.get("cpus_per_gpu"))
    lines += _body("gpu", cl, job_name, kw.get("omp_threads", 1), kw.get("inp", "cp2k.inp"),
                   kw.get("out", "cp2k.out"), kw.get("modules") or cl.get("modules", []),
                   launcher, kw.get("extra_exports"))
    return "\n".join(lines)


_RENDERERS = {
    "ssmp": _render_ssmp_template,
    "psmp": _render_psmp_template,
    "popt": _render_popt_template,
    "gpu": _render_gpu_template,
}


def render_slurm_script(script_type="ssmp", **kwargs):
    """按 script_type 选渲染器；未知类型抛 KeyError（不要静默退回默认模板）。"""
    key = str(script_type).lower()
    if key not in _RENDERERS:
        raise KeyError(f"未知 script_type '{script_type}'，可选: {sorted(_RENDERERS)}")
    return _RENDERERS[key](**kwargs)


# ---------------------------------------------------------------------------
# 入口：写文件 / CLI
# ---------------------------------------------------------------------------


def write_job_script(work_dir, script_name=DEFAULT_SCRIPT_NAME, script_type=None, job_name=None,
                     profile_name=None, partition=None, account=None, node_name=None, cpus=None,
                     mem=None, walltime=None, omp_threads=None, gpus=None, cpus_per_gpu=None,
                     modules=None, launcher=None, inp="cp2k.inp", out="cp2k.out",
                     extra_exports=None, verbose=True):
    """**唯一写作业脚本的入口。** 未给的字段从配置档案补齐。

    返回写好的 ``Path``。领域层拿到的只是这个路径，脚本内容对它是黑盒。
    """
    cfg = load_config()
    cl = cluster_config(cfg)
    prof = profile(profile_name, cfg)
    script_type = (script_type or prof.get("script_type") or "ssmp").lower()
    job_name = job_name or Path(work_dir).resolve().name
    partition = partition or prof.get("partition") or "cpu"
    account = prof.get("account", "") if account is None else account
    cpus = int(cpus or prof.get("cpus") or 32)
    mem = mem or prof.get("mem") or "64G"
    walltime = walltime or prof.get("walltime") or "24:00:00"
    if omp_threads is None:
        omp_threads = int(cl.get("omp_threads", {}).get(script_type, 1))
    if gpus is None:
        gpus = prof.get("gpus")
    if cpus_per_gpu is None:
        cpus_per_gpu = prof.get("cpus_per_gpu")

    text = render_slurm_script(
        script_type,
        partition=partition,
        account=account,
        node_name=node_name,
        cpus=cpus,
        mem=mem,
        walltime=walltime,
        job_name=job_name,
        omp_threads=omp_threads,
        gpus=gpus,
        cpus_per_gpu=cpus_per_gpu,
        modules=modules,
        launcher=launcher,
        inp=inp,
        out=out,
        extra_exports=extra_exports,
        cluster=cl,
    )
    target = Path(work_dir) / script_name
    target.parent.mkdir(parents=True, exist_ok=True)
    with open(target, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    if verbose:
        print(f"[+] 作业脚本已生成: {target} (type={script_type}, partition={partition}, ntasks={cpus})")
    return target


def _flag(args, *names, default=None):
    for name in names:
        if name in args:
            idx = args.index(name)
            if idx + 1 < len(args):
                return args[idx + 1]
    return default


def _has(args, *names):
    return any(n in args for n in names)


def generate_slurm_script(args=None):
    """CLI ``script`` 入口：探测 → 打印节点表 → 选资源 → 写出 ``cp2k.slurm``。

    非交互环境（无 tty 或给了 ``--yes``）自动采用配置默认值，绝不阻塞。
    """
    args = list(args or [])
    want = _flag(args, "--type", "-t", default=None)
    prof_name = _flag(args, "--profile", "-p", default=None)
    cfg = load_config()
    cl = cluster_config(cfg)
    profiles = cl.get("profiles", {})
    # --profile 给档案名；--type 给 cp2k 可执行变体（同名档案优先）
    chosen = prof_name if prof_name in profiles else (want if want in profiles else None)
    prof = profile(chosen, cfg)
    script_type = (want or prof.get("script_type") or "ssmp").lower()
    work_dir = Path(_flag(args, "--dir", "-d", default="."))
    job_name = _flag(args, "--name", "--jobname", "-n", default=work_dir.resolve().name)
    cpus = _flag(args, "--cpus", "-c", default=None)
    mem = _flag(args, "--mem", default=None)
    walltime = _flag(args, "--time", "--walltime", default=None)
    node_name = _flag(args, "--node", default=None)

    nodes = get_cluster_hardware_summary()
    interactive = sys.stdin.isatty() and not _has(args, "--yes", "-y")
    if interactive:
        print("[?] 直接回车采用配置默认值；可输入节点名/核数/时长覆盖")
        node_name = input(f"    节点 [{node_name or '自动'}]: ").strip() or node_name
        cpus = input(f"    核数 [{prof.get('cpus')}]: ").strip() or cpus
        walltime = input(f"    时长 [{prof.get('walltime')}]: ").strip() or walltime
    else:
        print("[~] 非交互环境：采用配置默认值（等价 --yes）")
    if node_name is None and nodes:
        node_name = nodes[0]["name"] if nodes[0]["source"] != "local" else None

    target = write_job_script(
        work_dir,
        script_type=script_type,
        job_name=job_name,
        partition=prof.get("partition"),
        cpus=cpus,
        mem=mem,
        walltime=walltime,
        node_name=node_name,
    )
    print(f"[√] 生成完毕: {target}")
    return target


def config_summary():
    """给 help / 自检用：列出配置里定义的可执行文件与档案。"""
    cfg = load_config()
    cl = cluster_config(cfg)
    lines = [f"配置: {config_path()}"]
    lines.append(f"  CP2K_ROOT 默认: {cl.get('root')}")
    for k, v in cl.get("executables", {}).items():
        lines.append(f"  executable[{k}] = {v}")
    for k, v in cl.get("profiles", {}).items():
        lines.append(f"  profile[{k}] = {v.get('script_type')} @ {v.get('partition')} × {v.get('cpus')} 核")
    return lines
