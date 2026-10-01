# -*- coding: utf-8 -*-
import os
import sys
import re
import time
import subprocess
from pathlib import Path


def job_is_running(job_id, retries=3, retry_interval=5):
    """精确判断 Slurm 作业是否仍在队列中（全仓统一实现）。

    与旧的子串匹配相比：
      1. 按 JOBID 列做精确比对，避免作业号 120 被 1120 / 1200 误匹配；
      2. 显式区分"作业已消失"与"查询失败"——只有 squeue 明确报告
         Invalid job id、或正常返回但列表里没有该作业，才判定为已结束；
         其它失败（控制节点抖动等）会重试，仍然失败则保守地按"仍在运行"
         处理并打印警告，绝不静默推进流水线。
    """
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
                if tokens and tokens[0] == str(job_id):
                    return True
            return False
        if attempt < attempts - 1:
            time.sleep(retry_interval)

    print(f"  [!] 警告: squeue 查询作业 {job_id} 连续 {attempts} 次失败，暂按'仍在运行'处理。", file=sys.stderr)
    return True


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
            print(" ⚠️  [DRY-RUN 模式已激活]: 流程将完整生成所有配置与目录，但不会向 Slurm 派发任何作业 (--no-submit)")
            print("=" * 90)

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

    @staticmethod
    def _log_submission(job_id: str, work_dir: Path, script_name: str, desc: str = ""):
        """向主目录持久化写入任务提交审计流水 SUBMISSION_LOG.txt"""
        try:
            log_file = Path("SUBMISSION_LOG.txt")
            timestamp = time.strftime('%Y-%m-%d %H:%M:%S')
            with open(log_file, "a", encoding="utf-8") as f:
                f.write(f"[{timestamp}] Job_ID: {job_id:<10s} | Dir: {str(work_dir):<32s} | Script: {script_name:<16s} | Desc: {desc}\n")
        except Exception:
            pass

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

        # 核心拦截：检测是否为 --no-submit 模式
        if not cls.SUBMIT_ENABLED:
            if verbose:
                desc_tag = f" ({desc})" if desc else ""
                print(f"      [~] [--no-submit] 环境已成功组装就绪，跳过作业提交: {work_dir.name}/{script_name}{desc_tag}")
            return None

        try:
            res = subprocess.run(["sbatch", script_name], cwd=work_dir, capture_output=True, text=True)
            if res.returncode == 0:
                jid = cls.extract_job_id(res.stdout)
                cls._log_submission(jid, work_dir, script_name, desc)
                if verbose:
                    desc_tag = f" ({desc})" if desc else ""
                    print(f"      [+] 提交成功 -> {work_dir.name}/ (Job ID: {jid}){desc_tag}")
                return jid
            else:
                if verbose:
                    print(f"      [-] 调度失败 [{work_dir.name}]: {res.stderr.strip()}")
                return None
        except Exception as e:
            if verbose:
                print(f"      [-] 执行异常: {e}")
            return None

    @classmethod
    def submit_dependent_job(cls, work_dir: Path, parent_job_id: str, script_name: str = "lobster_slurm.sh", desc: str = "") -> str:
        """提交带有前置依赖的级联作业 (--dependency=afterok:parent_job_id)"""
        work_dir = Path(work_dir)
        script_path = work_dir / script_name
        if not script_path.exists():
            print(f"      [-] 级联错误: {work_dir.name}/ 目录下缺少脚本 '{script_name}'！")
            return None

        if not cls.SUBMIT_ENABLED or not parent_job_id:
            print(f"      [~] [--no-submit] 跳过级联依赖作业提交: {work_dir.name}/{script_name}")
            return None

        try:
            cmd = ["sbatch", f"--dependency=afterok:{parent_job_id}", script_name]
            res = subprocess.run(cmd, cwd=work_dir, capture_output=True, text=True)
            if res.returncode == 0:
                jid = cls.extract_job_id(res.stdout)
                cls._log_submission(jid, work_dir, script_name, f"Depends on Job {parent_job_id} | {desc}")
                return jid
            else:
                print(f"      [-] 级联提交失败 [{work_dir.name}]: {res.stderr.strip()}")
                return None
        except Exception as e:
            print(f"      [-] 级联执行异常: {e}")
            return None

    @classmethod
    def submit_batch(cls, job_queue: list, script_name: str = "vasp_slurm.sh") -> list:
        """批量提交任务队列"""
        if not cls.SUBMIT_ENABLED:
            print("\n" + "-" * 90)
            print("  ⚠️  [UI 统一调度中心 - DRY RUN]: 已激活 --no-submit，以下生成的子环境均不执行 sbatch:")
            print("-" * 90)
            for name, c_dir, tag in job_queue:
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
    def daemonize(listener_callback, *args, log_file: Path = Path("vaspflow_daemon.log"), **kwargs):
        """统一后台 Double-fork 守护进程注入器 (若处于 --no-submit 模式则直接安全跳过守护)"""
        if not TaskSubmitter.SUBMIT_ENABLED:
            print(f"  [~] [--no-submit] 当前为非提交模式，自动取消注入后台守护监听进程。")
            return

        log_file = Path(log_file)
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