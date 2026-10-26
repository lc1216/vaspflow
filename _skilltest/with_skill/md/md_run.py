# -*- coding: utf-8 -*-
"""MD 采样（``RUN_TYPE MD``）—— 六段式流水线。"""

from __future__ import annotations

import cli_args
import ui
import workflow_common
from ui import TaskSubmitter

from . import md_common

TAG = "md"
SCRIPT_NAME = md_common.SCRIPT_NAME


def run_md_workflow(args):
    """``cp2kflow md [母版目录] [--steps N] [--temperature K] [--no-submit] [--collect]``。"""
    positional, opts = cli_args.parse_args(args)
    base = workflow_common.resolve_base_dir(positional)

    steps = cli_args.as_int(opts, "steps")
    if cli_args.as_bool(opts, "collect"):
        archive = md_common.collect_md_results(base, TAG, expect_steps=steps)
        print(f"[√] 归集产物: {archive}")
        return archive

    temperature = opts.get("temperature")
    print(f"【md】分子动力学 母版={base} steps={steps or md_common.DEFAULT_STEPS} "
          f"T={temperature or md_common.DEFAULT_TEMPERATURE}")
    target = md_common.build_md_dir(
        base,
        "md",
        steps=steps,
        temperature=temperature,
        timestep=opts.get("timestep"),
        ensemble=opts.get("ensemble"),
        job_name="md",
        profile_name=opts.get("profile"),
        script_type=opts.get("type"),
        cpus=cli_args.as_int(opts, "cpus"),
        mem=opts.get("mem"),
        walltime=opts.get("time"),
    )

    job_id = TaskSubmitter.submit_job(target, SCRIPT_NAME, desc=f"MD {base.resolve().name}")
    if job_id is None:
        print("[~] 无 Job ID（演练或提交失败）：跳过守护与级联")
        return None

    TaskSubmitter.daemonize(
        _daemon_md_listener, str(target), job_id, steps, log_file=target / "md_daemon.log"
    )
    return job_id


def _daemon_md_listener(work_dir, job_id, expect_steps=None, log_file_path=None, max_rounds=0,
                        query_interval=None):
    ui._log(log_file_path, f"[*] 守护开始: {work_dir} 等待作业 {job_id}")
    ui.wait_for_jobs([job_id], max_rounds=max_rounds, interval=query_interval, log_file_path=log_file_path)
    # 完成判定单独成函数（core.md_completed / md_common.md_summary），守护里只做编排
    archive = md_common.collect_md_results(work_dir, TAG, expect_steps=expect_steps,
                                          log_file_path=log_file_path)
    ui._log(log_file_path, f"[√] md 守护结束: {archive}")
    return archive
