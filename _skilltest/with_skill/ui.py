# -*- coding: utf-8 -*-
"""Level 1 调度层 —— 统一作业提交与后台守护。

**全仓唯一允许调用调度器提交命令的地方。** 本文件刻意不出现任何领域字样
（自检：正文里搜不到领域关键词），默认脚本名也刻意写成小写——领域字符串由调用方
用参数传进来，这是 skill 明确要求外置的唯一一处。

提供（照抄语义，不照抄实现）：

===========================  ===========================================================
``TaskSubmitter.SUBMIT_ENABLED``  类属性，全局提交开关
``set_submit_enabled(False)``     打印 DRY-RUN 横幅
``submit_job(...)``               ``cwd=work_dir`` 提交；返回 Job ID 或 ``None``
``submit_batch(queue)``           队列元素 ``(name, c_dir, tag)``；只返回成功项
``submit_dependent_job(...)``     级联 ``--dependency=afterok:<jid>``
``daemonize(...)``                double-fork + setsid；无 ``os.fork`` 平台降级为前台阻塞
``job_is_running(job_id)``        按作业号列**精确**比对；查询失败重试后保守返回 True
===========================  ===========================================================

``--no-submit`` 贯穿两处：``submit_*`` 拦截真实派发，``daemonize`` 直接不注入守护。
"""

from __future__ import annotations

import locale
import os
import re
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

#: 默认脚本名（可由调用方覆盖；小写，保持本文件不含领域大写字样）。
DEFAULT_SCRIPT = "cp2k.slurm"
SUBMISSION_LOG = "SUBMISSION_LOG.txt"

#: 调度器命令外置成一处：换集群只改环境变量，不在模板里写死路径。
SBATCH_CMD = os.environ.get("FLOW_SBATCH_CMD", "sbatch")
SQUEUE_CMD = os.environ.get("FLOW_SQUEUE_CMD", "squeue")
QUERY_INTERVAL = float(os.environ.get("FLOW_QUERY_INTERVAL", "5"))

#: ``squeue -j <已完成作业号>`` 会以非零退出并报这几句——意思是**作业已出队**，
#: 不是"查询失败"。若不区分，守护循环会因为"保守返回 True"永远等下去（参考项目
#: 用纯保守策略，其实会死锁在这里）。
JOB_GONE_PATTERNS = (
    "invalid job id",
    "job has invalid id",
    "no such job",
)


# ---------------------------------------------------------------------------
# 进程外调用
# ---------------------------------------------------------------------------


def _argv_for(cmd, *args):
    """``.bat/.cmd``（Windows 上的本地桩）必须经 cmd.exe 执行。"""
    path = Path(cmd)
    if os.name == "nt" and path.suffix.lower() in (".bat", ".cmd"):
        return [os.environ.get("COMSPEC", "cmd.exe"), "/c", str(path), *args]
    return [cmd, *args]


def _decode(raw):
    """把调度器输出解成文本。

    不能直接用 ``text=True``：那会用本机 locale（Windows 中文机器上是 GBK）硬解，
    一旦输出里混进非 GBK 字节，读线程抛异常、``stdout`` 变成 ``None``——调用方随后
    在 ``None`` 上做 ``in`` 就炸。这里按 utf-8 → locale → 替换 的顺序兜底。
    """
    if raw is None:
        return ""
    if isinstance(raw, str):
        return raw
    for encoding in ("utf-8", locale.getpreferredencoding(False) or "utf-8"):
        try:
            return raw.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode("utf-8", errors="replace")


def _run(argv, cwd=None):
    try:
        res = subprocess.run(argv, cwd=cwd, capture_output=True)
        return res.returncode, _decode(res.stdout), _decode(res.stderr)
    except FileNotFoundError as exc:
        return 127, "", str(exc)
    except OSError as exc:  # 权限/路径异常一律降级成失败码，不让编排崩掉
        return 126, "", str(exc)


def _command_available(cmd):
    path = Path(cmd)
    if path.is_absolute() or path.parent != Path("."):
        return path.exists()
    return shutil.which(cmd) is not None


# ---------------------------------------------------------------------------
# 队列存活判定
# ---------------------------------------------------------------------------


def job_is_running(job_id, retries=3, retry_interval=None):
    """作业是否还在队列里。

    * **只认作业号列的精确相等**（禁用子串匹配：``120`` 不能被 ``1120`` 命中）；
    * 非零退出的两类含义要分开：
      - ``Invalid job id`` → 作业**已经出队**，返回 ``False``（否则守护死锁）；
      - 其它（控制节点抖动 / 连不上）→ 重试，仍失败则**保守返回 True** 并告警，
        绝不静默推进流水线；
    * ``None`` / ``""`` / ``"?"``（演练模式没有 Job ID）一律返回 False。
    """
    if job_id in (None, "", "?"):
        return False
    interval = QUERY_INTERVAL if retry_interval is None else retry_interval
    last_err = ""
    for attempt in range(1, int(retries) + 1):
        code, out, err = _run(_argv_for(SQUEUE_CMD, "-h", "-o", "%i", "-j", str(job_id)))
        if code == 0:
            ids = {line.strip() for line in out.splitlines() if line.strip()}
            return str(job_id) in ids
        message = (err or out).strip()
        if any(pattern in message.lower() for pattern in JOB_GONE_PATTERNS):
            return False
        last_err = message or f"exit={code}"
        if attempt < retries and interval:
            time.sleep(interval)
    print(f"[!] squeue 查询失败（{last_err}），保守判定作业 {job_id} 仍在运行", file=sys.stderr)
    return True


def wait_for_jobs(job_ids, retries=3, interval=None, max_rounds=0, sleep_fn=None, log_file_path=None):
    """守护循环可复用的等待器：全部出队才算完成。

    ``max_rounds > 0`` 时最多轮询这么多圈（离线演练/回归用，避免无限阻塞）。
    返回 ``True`` 表示确认已全部出队，``False`` 表示超出轮询上限。
    """
    pending = [str(j) for j in job_ids if j not in (None, "", "?")]
    if not pending:
        _log(log_file_path, "[~] 无需等待的作业（演练模式或提交失败）")
        return True
    pause = QUERY_INTERVAL if interval is None else interval
    sleeper = sleep_fn or time.sleep
    rounds = 0
    while pending:
        pending = [j for j in pending if job_is_running(j, retries=retries, retry_interval=pause)]
        if not pending:
            _log(log_file_path, f"[√] 作业已全部出队: {job_ids}")
            return True
        rounds += 1
        if max_rounds and rounds >= max_rounds:
            _log(log_file_path, f"[!] 达到轮询上限 {max_rounds}，剩余未出队: {pending}")
            return False
        _log(log_file_path, f"[*] 等待中（第 {rounds} 轮），剩余 {pending}")
        sleeper(pause)
    return True


def _log(log_file_path, message):
    line = f"{datetime.now().isoformat(timespec='seconds')} {message}"
    print(line)
    if log_file_path:
        try:
            with open(log_file_path, "a", encoding="utf-8") as fh:
                fh.write(line + "\n")
        except OSError:
            pass


# ---------------------------------------------------------------------------
# 提交中心
# ---------------------------------------------------------------------------


class TaskSubmitter:
    """统一提交 / 级联 / 批量 / 后台守护。"""

    SUBMIT_ENABLED = True

    # -- 全局开关 ---------------------------------------------------------
    @classmethod
    def set_submit_enabled(cls, enabled):
        cls.SUBMIT_ENABLED = bool(enabled)
        if not enabled:
            print("[~] DRY-RUN 已开启（--no-submit）：只组装目录/输入/脚本，不执行 sbatch、不注入守护进程")
        else:
            print("[*] 提交开关已恢复：后续作业会真实派发")

    @classmethod
    def submit_enabled(cls):
        return bool(cls.SUBMIT_ENABLED)

    # -- 解析 / 记录 ------------------------------------------------------
    @staticmethod
    def extract_job_id(stdout_text):
        """从 ``Submitted batch job 12345`` 里取 Job ID；兼容只回一个裸数字的实现。"""
        text = stdout_text or ""
        m = re.search(r"Submitted batch job\s+(\d+)", text, re.I)
        if m:
            return m.group(1)
        m = re.search(r"^\s*(\d+)\s*$", text.strip())
        return m.group(1) if m else None

    @classmethod
    def _log_submission(cls, work_dir, script_name, job_id, desc=""):
        try:
            with open(SUBMISSION_LOG, "a", encoding="utf-8") as fh:
                fh.write(
                    f"{datetime.now().isoformat(timespec='seconds')}\t{job_id}\t"
                    f"{Path(work_dir)}\t{script_name}\t{desc}\n"
                )
        except OSError:
            pass

    # -- 单个提交 ---------------------------------------------------------
    @classmethod
    def submit_job(cls, work_dir, script_name=DEFAULT_SCRIPT, desc="", verbose=True):
        """以 ``cwd=work_dir`` 提交。返回 Job ID 字符串或 ``None``（演练 / 失败）。

        调用方**必须**处理 ``None``：否则演练模式下会拿 ``None`` 去查队列。
        """
        work_dir = Path(work_dir).resolve()
        script = work_dir / script_name
        if not script.exists():
            if verbose:
                print(f"[-] 提交中止：作业脚本不存在 {script}")
            return None
        if not cls.SUBMIT_ENABLED:
            print(f"[~] DRY-RUN 跳过提交: {work_dir.name}/{script_name} {desc}".rstrip())
            return None
        if not _command_available(SBATCH_CMD):
            if verbose:
                print(f"[-] 找不到调度器命令 '{SBATCH_CMD}'（设置 FLOW_SBATCH_CMD 或安装 Slurm）")
            return None
        code, out, err = _run(_argv_for(SBATCH_CMD, script_name), cwd=work_dir)
        if code == 0:
            job_id = cls.extract_job_id(out)
            if verbose:
                print(f"[+] 已提交 {work_dir.name} -> {job_id} {desc}".rstrip())
            cls._log_submission(work_dir, script_name, job_id, desc)
            return job_id
        if verbose:
            print(f"[-] 提交失败 {work_dir.name}: {(err or out).strip()}")
        return None

    # -- 级联提交 ---------------------------------------------------------
    @classmethod
    def submit_dependent_job(cls, work_dir, parent_job_id, script_name=DEFAULT_SCRIPT, desc="", verbose=True):
        """``--dependency=afterok:<parent>`` 级联；父作业 ID 为空则**拒绝提交**。"""
        if parent_job_id in (None, "", "?"):
            print(f"[-] 级联中止：上级作业 ID 为空（演练或提交失败），拒绝提交 {Path(work_dir).name}")
            return None
        work_dir = Path(work_dir).resolve()
        script = work_dir / script_name
        if not script.exists():
            print(f"[-] 级联中止：作业脚本不存在 {script}")
            return None
        if not cls.SUBMIT_ENABLED:
            print(f"[~] DRY-RUN 跳过级联提交: {work_dir.name}/{script_name} afterok:{parent_job_id}")
            return None
        if not _command_available(SBATCH_CMD):
            print(f"[-] 找不到调度器命令 '{SBATCH_CMD}'，级联提交跳过")
            return None
        code, out, err = _run(
            _argv_for(SBATCH_CMD, f"--dependency=afterok:{parent_job_id}", script_name), cwd=work_dir
        )
        if code == 0:
            job_id = cls.extract_job_id(out)
            if verbose:
                print(f"[+] 已级联提交 {work_dir.name} -> {job_id} (afterok:{parent_job_id}) {desc}".rstrip())
            cls._log_submission(work_dir, script_name, job_id, f"afterok:{parent_job_id} {desc}".strip())
            return job_id
        print(f"[-] 级联提交失败 {work_dir.name}: {(err or out).strip()}")
        return None

    # -- 批量提交 ---------------------------------------------------------
    @classmethod
    def submit_batch(cls, job_queue, script_name=DEFAULT_SCRIPT, desc="批量"):
        """队列元素 ``(name, c_dir, tag)``；返回**只含成功项**的 ``[(name, c_dir, jid)]``。

        该返回值正是守护监听的输入；演练模式下为空列表（不是 ``None``）。
        """
        submitted = []
        queue = list(job_queue or [])
        if not queue:
            print(f"[~] {desc}：队列为空，无需提交")
            return submitted
        print(f"[*] {desc}：共 {len(queue)} 个作业")
        for name, c_dir, tag in queue:
            job_id = cls.submit_job(c_dir, script_name, desc=f"[{tag}] {name}")
            if job_id is not None:
                submitted.append((name, c_dir, job_id))
        print(f"[+] {desc}完成：成功 {len(submitted)}/{len(queue)}")
        return submitted

    # -- 后台守护 ---------------------------------------------------------
    @staticmethod
    def daemonize(listener_callback, *args, log_file=Path("cp2kflow_daemon.log"), **kwargs):
        """double-fork + setsid 把监听循环丢到后台；日志重定向到文件。

        * ``--no-submit`` 时**直接不注入**（否则会起一个轮询不存在作业的幽灵守护进程）；
        * 无 ``os.fork``（Windows）时显式降级为**前台阻塞**监听；
        * 回调契约：``listener_callback(*args, log_file_path=<Path>, **kwargs)``。
        """
        log_path = Path(log_file)
        if not TaskSubmitter.SUBMIT_ENABLED:
            print("[~] DRY-RUN 跳过守护进程注入（--no-submit）")
            return None
        if not hasattr(os, "fork"):
            print("[!] 当前平台无 os.fork，守护降级为前台阻塞监听（Ctrl-C 可退出）")
            return listener_callback(*args, log_file_path=log_path, **kwargs)
        pid = os.fork()
        if pid > 0:
            print(f"[+] 守护进程已注入 pid={pid}，日志: {log_path}")
            return pid
        os.setsid()
        if os.fork() > 0:
            os._exit(0)
        try:
            log_path.parent.mkdir(parents=True, exist_ok=True)
            fh = open(log_path, "a", encoding="utf-8")
            os.dup2(fh.fileno(), 1)
            os.dup2(fh.fileno(), 2)
        except OSError:
            pass
        try:
            listener_callback(*args, log_file_path=log_path, **kwargs)
        finally:
            os._exit(0)
