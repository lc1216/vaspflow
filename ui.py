# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import shutil
import subprocess
from pathlib import Path

from check import check_dir, format_issues


# =========================================================================
# 提交前脚本后处理钩子（由入口层注入，保持 ui 与具体领域解耦）
#
# 背景：cell / defect_opt / dos / bader / neb / aimd 等流程是**复制母版的
# vasp_slurm.sh**，母版可能来自另一台机器 —— 直接拷到新机器会指向不存在的
# VASP 二进制、用错 MPI 启动方式（如 Intel MPI 的 srun --mpi=pmi2）。
# 钩子让入口层把「当前机器配置」叠加到脚本上，而 ui.py 本身不认识 VASP。
#
# 未注入钩子时（默认）行为完全不变；钩子抛异常也绝不阻断提交。
# =========================================================================
_script_postprocessor = None


def set_script_postprocessor(fn):
    """注册提交前脚本修正钩子：fn(work_dir: Path, script_name: str) -> Any"""
    global _script_postprocessor
    _script_postprocessor = fn


def _apply_script_postprocessor(work_dir, script_name):
    """调用钩子；未注册或抛异常时静默跳过"""
    if _script_postprocessor is None:
        return
    try:
        _script_postprocessor(Path(work_dir), script_name)
    except Exception:
        pass


# =========================================================================
# 提交前内存护栏
#
# 背景（真实踩坑）：Slurm 的 --mem 按 GiB 解释，而 scontrol 的 RealMemory 以 MB 计。
# 生成脚本时若四舍五入向上取整、或探测失败退回一个写死的大值（如 350G），
# sbatch 就会直接拒绝：
#     sbatch: error: Memory specification can not be satisfied
#     sbatch: error: Batch job submission failed: Requested node configuration is not available
# 这里的护栏对**已经存在的旧脚本**同样生效：
#   1) 预检：脚本里的 --mem 明显超过节点 RealMemory 时，用命令行覆盖成安全值；
#   2) 兜底：真被 Slurm 拒绝时，自动改用 --mem=0（整节点内存）重试一次。
# =========================================================================
_MEM_DIRECTIVE = re.compile(r'^\s*#\s*SBATCH\s+--mem(?:=|\s+)(\d+(?:\.\d+)?)\s*([KMGTP]?)',
                            re.IGNORECASE | re.MULTILINE)
_NODE_DIRECTIVE = re.compile(r'^\s*#\s*SBATCH\s+(?:-w|--nodelist)(?:=|\s+)(\S+)',
                             re.IGNORECASE | re.MULTILINE)
_MEM_ERROR_HINTS = ("memory specification can not be satisfied",
                    "requested node configuration is not available")


def _mem_token_to_gb(value, unit):
    """把 --mem 的「数值 + 单位」换算成 GiB（Slurm 的 --mem 无单位时按 MB 计）"""
    scale = {'K': 1 / 1024 ** 2, 'M': 1 / 1024, 'G': 1.0, 'T': 1024.0, 'P': 1024 ** 2}
    return float(value) * scale.get((unit or '').upper(), 1 / 1024)


def node_real_mem_gb(node_name):
    """查 scontrol 里该节点的 RealMemory（GiB）；查不到返回 None"""
    try:
        res = subprocess.run(["scontrol", "show", "node", node_name],
                             capture_output=True, text=True)
        if res.returncode != 0:
            return None
        m = re.search(r'RealMemory=(\d+)', res.stdout or '')
        return int(m.group(1)) / 1024 if m else None
    except Exception:
        return None


def mem_override_for_script(script_path):
    """脚本里的 --mem 明显超过节点 RealMemory 时，返回 (sbatch 覆盖参数, 说明)。

    留 5% 余量：Slurm 自己也要记账，且节点上可能已有其它作业占着内存。
    无需覆盖时返回 ``([], None)``。
    """
    try:
        text = Path(script_path).read_text(encoding='utf-8', errors='ignore')
    except OSError:
        return [], None
    m_mem = _MEM_DIRECTIVE.search(text)
    m_node = _NODE_DIRECTIVE.search(text)
    if not m_mem or not m_node:
        return [], None

    requested = _mem_token_to_gb(m_mem.group(1), m_mem.group(2))
    node = m_node.group(1).split(',')[0]
    real = node_real_mem_gb(node)
    if real is None or requested <= real * 0.95:
        return [], None

    safe = max(1, int(real * 0.95))
    return ([f"--mem={safe}G"],
            f"--mem={requested:.0f}G 超过节点 {node} 的 RealMemory ({real:.0f}G)，"
            f"已自动改用 --mem={safe}G 提交（只覆盖本次提交，不改你的脚本）")


def _looks_like_mem_error(text):
    low = (text or "").lower()
    return any(h in low for h in _MEM_ERROR_HINTS)


def _run_sbatch(cmd_base, work_dir, script_name, script_path, verbose=True, sbatch_bin="sbatch"):
    """执行 sbatch；命中内存类报错时自动用 --mem=0（整节点）重试一次。

    一律使用 ``sbatch`` 的绝对路径与绝对工作目录：脚本名是相对于 cwd 解析的，
    一旦 cwd 与调用点不一致，就会得到容易被误读的
    ``[Errno 2] No such file or directory: 'vasp_slurm.sh'``。

    返回 ``(returncode, stdout, stderr)``。
    """
    try:
        work_dir = Path(work_dir).resolve()
    except OSError:
        work_dir = Path(work_dir)
    extra, note = mem_override_for_script(work_dir / script_name)
    if extra and verbose:
        print(f"      [!] {note}")

    res = subprocess.run([sbatch_bin] + cmd_base + extra + [script_name], cwd=str(work_dir),
                         capture_output=True, text=True)
    if res.returncode != 0 and _looks_like_mem_error(res.stderr):
        retry = subprocess.run([sbatch_bin] + cmd_base + ["--mem=0", script_name],
                               cwd=str(work_dir), capture_output=True, text=True)
        if retry.returncode == 0:
            if verbose:
                print("      [!] 检测到内存申请被拒，已改用 --mem=0（整节点内存）重试并提交成功。")
                print("          👉 建议把脚本里的 #SBATCH --mem 改成节点 RealMemory 的 ~95%，或直接删掉该行。")
            return retry.returncode, retry.stdout, retry.stderr
        # 重试也失败：把更完整的原因带回去
        return retry.returncode, retry.stdout, (retry.stderr or "") + (res.stderr or "")
    return res.returncode, res.stdout, res.stderr


def _print_submit_context(work_dir, script_name, sbatch_bin):
    """提交异常时打印自诊断信息，避免再出现"文件明明在却报找不到"的困惑"""
    wd = Path(work_dir)
    try:
        resolved = wd.resolve()
    except OSError:
        resolved = wd
    script = resolved / script_name
    print(f"          工作目录: {resolved}")
    print(f"          脚本路径: {script} (存在={script.exists()})")
    print(f"          sbatch  : {sbatch_bin or '未在 PATH 中找到'}")
    try:
        names = sorted(p.name for p in resolved.iterdir())
        print(f"          目录内容: {names[:20]}{' ...' if len(names) > 20 else ''}")
    except OSError as e:
        print(f"          目录内容: 无法列出 ({e})")


def job_is_running(job_id, retries=3, retry_interval=5):
    """精确判断 Slurm 作业是否仍在队列中（全仓统一实现）。

    与旧的子串匹配相比：
      1. 按 JOBID 列做精确比对，避免作业号 120 被 1120 / 1200 误匹配；
      2. 显式区分"作业已消失"与"查询失败"——只有 squeue 明确报告
         Invalid job id、或正常返回但列表里没有该作业，才判定为已结束；
         其它失败（控制节点抖动等）会重试，仍然失败则保守地按"仍在运行"
         处理并打印警告，绝不静默推进流水线。
    """
    if job_id is None or str(job_id).strip().lower() in ("", "none", "?"):
        return False
    attempts = max(1, int(retries))
    for attempt in range(attempts):
        try:
            res = subprocess.run(["squeue", "-j", str(job_id)], capture_output=True, text=True)
        except Exception as e:
            if attempt < attempts - 1:
                time.sleep(retry_interval)
                continue
            print(f"  [!] 警告: 无法调用 squeue 查询作业 {job_id} ({e})，暂按'仍在运行'处理。", file=sys.stderr)
            return True

        combined = (res.stdout or "") + (res.stderr or "")
        if "Invalid job id" in combined:
            return False
        if res.returncode == 0:
            for row in (res.stdout or "").strip().splitlines()[1:]:
                tokens = row.split()
                if tokens and (tokens[0] == str(job_id)
                               or tokens[0].startswith(str(job_id) + "_")):
                    return True
            return False
        if attempt < attempts - 1:
            time.sleep(retry_interval)

    print(f"  [!] 警告: squeue 查询作业 {job_id} 连续 {attempts} 次失败，暂按'仍在运行'处理。", file=sys.stderr)
    return True


def wait_jobs(job_records, log, interval=20, on_done=None):
    """等待一组 Slurm 作业离开队列（统一实现）。

    job_records : [(job_id, folder, name), ...]
    log         : 带 write/flush 的对象（文件或 logger）
    on_done(jid, folder, name, log) : 可选回调；未提供时写默认“已离开队列”日志。
    """
    remaining = list(job_records)
    while remaining:
        time.sleep(interval)
        active = []
        for jid, folder, name in remaining:
            if job_is_running(jid):
                active.append((jid, folder, name))
            else:
                if on_done is not None:
                    on_done(jid, folder, name, log)
                else:
                    log.write(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] [√] {name} (Job {jid}) 已离开队列！\n")
                    log.flush()
        remaining = active


class TaskSubmitter:
    """
    VASPFLOW 统一作业提交与守护中心 (UI)
    集中管理 Slurm 作业派发、依赖挂接、批量队列调度以及双重 fork 后台守护监听
    支持全局 --no-submit 免提交演练模式
    """

    # 全局提交开关（默认开启提交；若由命令行传入 --no-submit 则置为 False）
    SUBMIT_ENABLED = True

    @classmethod
    def set_submit_enabled(cls, enabled: bool):
        """设置全局是否允许执行向 Slurm 的 sbatch 提交"""
        cls.SUBMIT_ENABLED = enabled
        if not enabled:
            print("\n" + "=" * 90)
            print(" [!] [DRY-RUN 模式已激活]: 流程将完整生成所有配置与目录，但不会向 Slurm 派发任何作业 (--no-submit)")
            print("=" * 90)

    @classmethod
    def confirm_submit(cls, prompt="[?] 是否立即提交作业？ (y/n, 回车默认 y): ", default="y"):
        """交互确认是否提交；--no-submit 下不再询问，非交互 EOF 安全返回 False。"""
        if not cls.SUBMIT_ENABLED:
            print("  [~] [--no-submit] 跳过提交确认（环境已生成，不向 Slurm 提交）")
            return False
        try:
            raw = input(prompt).strip().lower()
        except (EOFError, KeyboardInterrupt, OSError):
            print("\n  [!] 非交互环境无法确认提交，已取消提交（目录与脚本已生成）。")
            return False
        if not raw:
            return str(default).lower() in ("y", "yes")
        return raw in ("y", "yes")

    @staticmethod
    def extract_job_id(stdout_text: str) -> str:
        """从 sbatch 标准输出中稳健解析作业编号 Job ID"""
        if not stdout_text:
            return None
        m = re.search(r'Submitted\s+batch\s+job\s+(\d+)', stdout_text.strip(), re.IGNORECASE)
        if m:
            return m.group(1)
        m2 = re.search(r'(\d+)', stdout_text.strip())
        return m2.group(1) if m2 else stdout_text.strip()

    # 每个目录只自检一次（批量循环里不重复打扰）；缓存键含关键文件指纹，文件改动后自动重查
    _CHECK_CACHE: dict = {}
    LAST_CHECK_ERROR: str = ""

    @staticmethod
    def _dir_fingerprint(work_dir: Path):
        """关键输入文件的 (名字, mtime_ns, size) 元组，用于让自检缓存随文件变化失效。"""
        parts = []
        for name in ("CONTCAR", "POSCAR", "INCAR", "KPOINTS", "POTCAR"):
            try:
                st = (Path(work_dir) / name).stat()
                parts.append((name, st.st_mtime_ns, st.st_size))
            except OSError:
                parts.append((name, 0, 0))
        return tuple(parts)

    @classmethod
    def _precheck(cls, work_dir: Path, verbose: bool = True, interactive=None) -> bool:
        """提交前核对 POTCAR/POSCAR/INCAR；有致命问题时询问是否仍然提交。

        - 缓存按「目录 + 关键文件指纹」索引，修好文件后会重新检查（不会一直沿用旧结论）；
        - 非交互环境（守护进程 / 管道 / nohup）不调用 input()，直接拒绝并打印原因
          （守护进程的 stdout/stderr 已重定向到 daemon 日志，所以原因可见）。
        """
        work_dir = Path(work_dir)
        key = (str(work_dir.resolve()), cls._dir_fingerprint(work_dir))
        if key in cls._CHECK_CACHE:
            return cls._CHECK_CACHE[key]
        try:
            issues = check_dir(work_dir)
        except Exception as exc:
            cls.LAST_CHECK_ERROR = f"输入自检模块异常，拒绝提交: {exc}"
            print(f"  [-] 输入自检模块异常，已拒绝提交（fail-closed）: {exc}")
            return False
        text = format_issues(issues)
        if text and verbose:
            print(text)
        fatal = [m for lv, m in issues if lv == "fatal"]
        ok = True
        cls.LAST_CHECK_ERROR = ""
        if fatal:
            if os.environ.get("VASPFLOW_IGNORE_CHECK") == "1":
                print("  [!] VASPFLOW_IGNORE_CHECK=1：跳过拦截，强制提交")
            else:
                if interactive is None:
                    try:
                        interactive = bool(sys.stdin.isatty())
                    except Exception:
                        interactive = False
                if interactive:
                    try:
                        ans = input("  [?] 有致命问题，仍要提交吗？(y/N): ").strip().lower()
                    except Exception:
                        ans = ""
                    ok = ans == "y"
                else:
                    ok = False
                    print("  [!] 非交互环境：输入自检发现致命问题，直接拒绝提交（不询问）")
            if not ok:
                cls.LAST_CHECK_ERROR = "输入自检发现致命问题: " + "; ".join(fatal)
                print("  [×] 已取消提交。修好 POTCAR / INCAR 后重跑；"
                      "确实要强制提交可设 VASPFLOW_IGNORE_CHECK=1")
        cls._CHECK_CACHE[key] = ok
        return ok

    @classmethod
    def submit_job(cls, work_dir: Path, script_name: str = "vasp_slurm.sh", desc: str = "", verbose: bool = True) -> str:
        """
        提交单个计算目录作业并返回 Job ID
        若全局开启 --no-submit，则跳过真实执行
        """
        work_dir = Path(work_dir)
        script_path = work_dir / script_name
        if not script_path.exists():
            if verbose:
                print(f"      [-] 调度错误: {work_dir.name}/ 目录下未找到执行脚本 '{script_name}'！")
            return None

        # 演练模式：不改写业务逻辑、不做交互预检，只按当前机器配置修正脚本后返回
        if not cls.SUBMIT_ENABLED:
            _apply_script_postprocessor(work_dir, script_name)
            if verbose:
                desc_tag = f" ({desc})" if desc else ""
                print(f"      [~] [--no-submit] 环境已成功组装就绪，跳过作业提交: {work_dir.name}/{script_name}{desc_tag}")
            return None

        # 提交前自检：POTCAR/POSCAR 顺序、MAGMOM 个数、f 元素 LDAUL 等
        if not cls._precheck(work_dir, verbose=verbose):
            if cls.LAST_CHECK_ERROR and not verbose:
                print(f"      [-] 提交被输入自检拦下: {cls.LAST_CHECK_ERROR}")
            return None

        # 提交前就地修正脚本（钩子由入口层注入；未注入 = 不改动任何东西）
        _apply_script_postprocessor(work_dir, script_name)

        # sbatch 必须在 PATH 里；找不到时给出明确原因，而不是抛一个古怪的 OSError
        sbatch_bin = shutil.which("sbatch")
        if sbatch_bin is None:
            if verbose:
                print("      [-] 调度不可用: PATH 中找不到 sbatch（当前是否在 Slurm 登录节点？）")
                _print_submit_context(work_dir, script_name, None)
            return None

        try:
            rc, stdout, stderr = _run_sbatch([], work_dir, script_name, script_path,
                                             verbose=verbose, sbatch_bin=sbatch_bin)
            if rc == 0:
                jid = cls.extract_job_id(stdout)
                if verbose:
                    desc_tag = f" ({desc})" if desc else ""
                    print(f"      [+] 提交成功 -> {work_dir.name}/ (Job ID: {jid}){desc_tag}")
                return jid
            else:
                if verbose:
                    print(f"      [-] 调度失败 [{work_dir.name}]: {(stderr or '').strip()}")
                return None
        except Exception as e:
            if verbose:
                print(f"      [-] 执行异常: {e!r}")
                _print_submit_context(work_dir, script_name, sbatch_bin)
            return None

    @classmethod
    def submit_dependent_job(cls, work_dir: Path, parent_job_id: str, script_name: str = "lobster_slurm.sh", desc: str = "") -> str:
        """提交带有前置依赖的级联作业 (--dependency=afterok:parent_job_id)"""
        work_dir = Path(work_dir)
        script_path = work_dir / script_name
        if not script_path.exists():
            print(f"      [-] 级联错误: {work_dir.name}/ 目录下缺少脚本 '{script_name}'！")
            return None

        if not cls.SUBMIT_ENABLED:
            # 演练模式也要按当前机器配置修正复制来的脚本
            _apply_script_postprocessor(work_dir, script_name)
            print(f"      [~] [--no-submit] 跳过级联依赖作业提交: {work_dir.name}/{script_name}")
            return None
        if not parent_job_id:
            print(f"      [-] 级联提交缺少父作业 Job ID，跳过: {work_dir.name}/{script_name}")
            return None
        _apply_script_postprocessor(work_dir, script_name)

        sbatch_bin = shutil.which("sbatch")
        if sbatch_bin is None:
            print("      [-] 级联调度不可用: PATH 中找不到 sbatch")
            _print_submit_context(work_dir, script_name, None)
            return None

        try:
            rc, stdout, stderr = _run_sbatch([f"--dependency=afterok:{parent_job_id}"],
                                             work_dir, script_name, script_path,
                                             sbatch_bin=sbatch_bin)
            if rc == 0:
                jid = cls.extract_job_id(stdout)
                return jid
            else:
                print(f"      [-] 级联提交失败 [{work_dir.name}]: {(stderr or '').strip()}")
                return None
        except Exception as e:
            print(f"      [-] 级联执行异常: {e}")
            return None

    @classmethod
    def submit_batch(cls, job_queue: list, script_name: str = "vasp_slurm.sh") -> list:
        """批量提交任务队列"""
        if not cls.SUBMIT_ENABLED:
            print("\n" + "-" * 90)
            print("  [!] [UI 统一调度中心 - DRY RUN]: 已激活 --no-submit，以下生成的子环境均不执行 sbatch:")
            print("-" * 90)
            for name, c_dir, tag in job_queue:
                # 即使不提交，也把脚本按当前机器配置修正好（用户随后手工 sbatch 也正确）
                _apply_script_postprocessor(Path(c_dir), script_name)
                print(f"      [~] 目录装配就绪: 【{name:<22s}】 | 标签: {tag} (未提交)")
            print("-" * 90)
            return []

        print("\n" + "-" * 90)
        print("  🚀 [UI 统一调度中心] 正在流水线派发批量作业队列...")
        print("-" * 90)

        success_records = []
        for name, c_dir, tag in job_queue:
            jid = cls.submit_job(c_dir, script_name, desc=str(tag), verbose=False)
            if jid:
                print(f"      [+] 派发成功 -> 目录: 【{name:<22s}】 | Job ID: {jid:<8s} | 标签: {tag}")
                success_records.append((name, c_dir, jid))
            else:
                print(f"      [-] 派发失败 -> 目录: 【{name:<22s}】")
        return success_records

    @staticmethod
    def daemonize(listener_callback, *args, log_file: Path = Path("vaspflow_daemon.log"),
                  local_only: bool = False, **kwargs):
        """统一后台 Double-fork 守护进程注入器。

        --no-submit 演练模式下：提交型守护（需要 sbatch / 等待 Slurm）直接跳过；
        local_only=True 的纯本地批量任务（bader/chgspin 归集）仍应真实完成，
        此时同步执行监听回调并写入同一日志文件。
        """
        log_file = Path(log_file)
        if not TaskSubmitter.SUBMIT_ENABLED and local_only:
            print(f"  [~] [--no-submit] 纯本地批量任务：在当前进程同步执行（日志: {log_file}）。")
            listener_callback(*args, log_file_path=log_file, **kwargs)
            return
        if not TaskSubmitter.SUBMIT_ENABLED:
            print(f"  [~] [--no-submit] 当前为非提交模式，自动取消注入后台守护监听进程。")
            return
        print(f"\n  🚀 正在将监听进程注入后台守护系统...")
        print(f"  📄 实时守护日志保存在: ./{log_file.name}")

        # Windows 等无 fork 的平台不存在 os.fork 属性，访问时会抛 AttributeError
        # （并非 OSError，无法被下方的 except 捕获），这里显式检测并降级为前台阻塞监听。
        if not hasattr(os, "fork"):
            print(f"  [-] 当前平台不支持 os.fork()，自动降级为前台阻塞监听。")
            listener_callback(*args, log_file_path=log_file, **kwargs)
            return

        try:
            pid = os.fork()
            if pid > 0:
                print(f"  [√] 后台守护进程注入成功 (Daemon PID: {pid})！控制权已安全交还终端。\n")
                return
        except OSError as e:
            print(f"  [-] 注入守护进程失败 ({e})，降级为前台阻塞监听。")
            listener_callback(*args, log_file_path=log_file, **kwargs)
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

        with open(os.devnull, 'r') as devnull_r, open(log_file, 'a', encoding='utf-8') as devnull_w:
            os.dup2(devnull_r.fileno(), sys.stdin.fileno())
            os.dup2(devnull_w.fileno(), sys.stdout.fileno())
            os.dup2(devnull_w.fileno(), sys.stderr.fileno())

        listener_callback(*args, log_file_path=log_file, **kwargs)
        sys.exit(0)
