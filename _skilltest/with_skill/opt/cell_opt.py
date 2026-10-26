# -*- coding: utf-8 -*-
"""变胞优化（``RUN_TYPE CELL_OPT``）。

与 ``geo_opt`` 的差别只有两处：改 ``&MOTION &CELL_OPT``、剥离 ``&GEO_OPT``。
这正是架构的判据——**新增一种计算类型 = 路由表一行 + 一个新模块**，
``core`` / ``ui`` / ``slurm_gen`` 一行都不动。
"""

from __future__ import annotations

from pathlib import Path

import cli_args
import core_cp2k as core
import ui
from ui import TaskSubmitter

from . import opt_common

TAG = "cell_opt"
SCRIPT_NAME = opt_common.SCRIPT_NAME


def run_cell_workflow(args):
    """``cp2kflow cell|i [母版目录] [--no-submit] [--collect]``。"""
    positional, opts = cli_args.parse_args(args)
    base = opt_common.resolve_base_dir(positional)

    if cli_args.as_bool(opts, "collect"):
        archive = opt_common.collect_stage_report(base, TAG, "CELL_OPT")
        print(f"[√] 归集产物: {archive}")
        return archive

    print(f"【cell】变胞优化 母版={base}")
    target = opt_common.build_opt_dir(
        base,
        TAG,
        run_type="CELL_OPT",
        opt_section="CELL_OPT",
        task_set_values={
            ("MOTION", "CELL_OPT", "MAX_ITER"): "200",
            ("MOTION", "CELL_OPT", "OPTIMIZER"): "BFGS",
        },
        # 变胞优化必须剥离几何优化段与实际 MD 段
        strip=(("MOTION", "MD"), ("MOTION", "GEO_OPT")),
        job_name="cell",
        profile_name=opts.get("profile"),
        script_type=opts.get("type"),
        cpus=cli_args.as_int(opts, "cpus"),
        mem=opts.get("mem"),
        walltime=opts.get("time"),
    )

    job_id = TaskSubmitter.submit_job(target, SCRIPT_NAME, desc=f"CELL_OPT {base.resolve().name}")
    if job_id is None:
        print("[~] 无 Job ID（演练或提交失败）：跳过守护与级联")
        return None

    TaskSubmitter.daemonize(
        _daemon_cell_listener, str(target), job_id, log_file=target / "cell_daemon.log"
    )
    return job_id


def _daemon_cell_listener(work_dir, job_id, log_file_path=None, max_rounds=0, query_interval=None):
    ui._log(log_file_path, f"[*] 守护开始: {work_dir} 等待作业 {job_id}")
    ui.wait_for_jobs([job_id], max_rounds=max_rounds, interval=query_interval, log_file_path=log_file_path)
    if not core.has_output(work_dir):
        ui._log(log_file_path, f"[-] {work_dir}/cp2k.out 为空或缺失，放弃后处理")
        return None
    converged = core.cell_opt_converged(Path(work_dir) / "cp2k.out")
    archive = opt_common.collect_stage_report(work_dir, TAG, "CELL_OPT", converged=converged,
                                             log_file_path=log_file_path)
    ui._log(log_file_path, f"[√] cell 守护结束: {archive}")
    return archive
