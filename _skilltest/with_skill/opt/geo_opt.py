# -*- coding: utf-8 -*-
"""几何优化（``RUN_TYPE GEO_OPT``）—— 六段式流水线，全部走 core / ui / slurm_gen。"""

from __future__ import annotations

from pathlib import Path

import cli_args
import core_cp2k as core
import ui
from ui import TaskSubmitter

from . import opt_common

TAG = "geo_opt"
SCRIPT_NAME = opt_common.SCRIPT_NAME


def run_geo_workflow(args):
    """``cp2kflow geo [母版目录] [--no-submit] [--collect] [--profile cpu|mpi|gpu]``。

    签名契约：``run_<name>_workflow(args: list[str])``，返回值被忽略，不读 ``sys.argv``。
    """
    positional, opts = cli_args.parse_args(args)
    base = opt_common.resolve_base_dir(positional)

    if cli_args.as_bool(opts, "collect"):
        # 只做阶段 10–11：没有集群也能跑完成判定 + 报告 + 归集
        archive = opt_common.collect_stage_report(base, TAG, "GEO_OPT")
        print(f"[√] 归集产物: {archive}")
        return archive

    print(f"【geo】几何优化 母版={base}")
    target = opt_common.build_opt_dir(
        base,
        TAG,
        run_type="GEO_OPT",
        opt_section="GEO_OPT",
        task_set_values={
            ("MOTION", "GEO_OPT", "MAX_ITER"): "200",
            ("MOTION", "GEO_OPT", "OPTIMIZER"): "BFGS",
        },
        job_name="geo",
        profile_name=opts.get("profile"),
        script_type=opts.get("type"),
        cpus=cli_args.as_int(opts, "cpus"),
        mem=opts.get("mem"),
        walltime=opts.get("time"),
    )

    # 阶段 8：提交（演练返回 None）
    job_id = TaskSubmitter.submit_job(target, SCRIPT_NAME, desc=f"GEO_OPT {base.resolve().name}")
    if job_id is None:
        print("[~] 无 Job ID（演练或提交失败）：跳过守护与级联；目录/输入/脚本已全部就绪")
        return None

    # 阶段 9：注入守护（--no-submit 下 daemonize 直接不注入）
    TaskSubmitter.daemonize(
        _daemon_geo_listener, str(target), job_id, "GEO_OPT", log_file=target / "geo_daemon.log"
    )
    return job_id


def _daemon_geo_listener(work_dir, job_id, run_type="GEO_OPT", log_file_path=None, max_rounds=0,
                         query_interval=None):
    """守护回调：契约要求接受 ``log_file_path`` 关键字参数。"""
    ui._log(log_file_path, f"[*] 守护开始: {work_dir} 等待作业 {job_id}")
    ui.wait_for_jobs([job_id], max_rounds=max_rounds, interval=query_interval, log_file_path=log_file_path)

    # 阶段 10：双条件——出队 **且** 产物非空；收敛串单独判（判定函数可离线单测）
    if not core.has_output(work_dir):
        ui._log(log_file_path, f"[-] {work_dir}/cp2k.out 为空或缺失，放弃后处理")
        return None
    converged = core.geo_opt_converged(Path(work_dir) / "cp2k.out", run_type)
    if not converged:
        ui._log(log_file_path, "[!] 未检出 GEO_OPT 收敛标记，仍归集报告并标记 NO")

    # 阶段 11：归集（目录名与作业目录不同名）
    archive = opt_common.collect_stage_report(work_dir, TAG, run_type, converged=converged,
                                             log_file_path=log_file_path)
    ui._log(log_file_path, f"[√] geo 守护结束: {archive}")
    return archive
