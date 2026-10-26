# -*- coding: utf-8 -*-
"""``opt`` 包内共享内核 —— 几何优化 / 变胞优化共用的前置与归集。

真正的通用组装在平级共享模块 ``workflow_common``；这里只放 **opt 专属**语义：
改哪个 ``&MOTION`` 子节、剥离哪些别的任务段、报告里补哪些弛豫字段。
"""

from __future__ import annotations

from pathlib import Path

import core_cp2k as core
import workflow_common

SCRIPT_NAME = workflow_common.SCRIPT_NAME
ASSETS = workflow_common.DEFAULT_ASSETS

#: 弛豫任务必须剥离的上一阶段专属段（属于别的任务类型）。
STRIP_SECTIONS = (("MOTION", "MD"),)


def resolve_base_dir(positional, default="."):
    """第一个位置参数当母版目录；没有就用当前目录（判定只看磁盘，不看口头声明）。"""
    return workflow_common.resolve_base_dir(positional, default)


def build_opt_dir(base_dir, target_name, run_type, opt_section, task_set_values=None,
                  job_name=None, profile_name=None, script_type=None, strip=None,
                  cpus=None, mem=None, walltime=None, verbose=True):
    """阶段 3–7 的 opt 特化：确保 ``&MOTION <opt_section>`` 存在并写任务键，剥离其它段。"""
    set_flags = {("MOTION", opt_section): True}
    remove_paths = list(STRIP_SECTIONS if strip is None else strip)
    return workflow_common.build_calc_dir(
        base_dir,
        target_name,
        run_type=run_type,
        set_values=task_set_values,
        set_flags=set_flags,
        remove_paths=remove_paths,
        assets=ASSETS,
        inherit=True,
        job_name=job_name,
        profile_name=profile_name,
        script_type=script_type,
        cpus=cpus,
        mem=mem,
        walltime=walltime,
        verbose=verbose,
    )


def collect_stage_report(work_dir, tag, run_type, converged=None, log_file_path=None):
    """阶段 10–11 的 opt 特化：补一行「几何/变胞步数」。"""
    info = core.read_cp2k_out(Path(work_dir) / "cp2k.out")
    extra = [f"优化步数      : {info['geo_opt_steps']}",
             f"末帧能量(a.u.) : {info['final_energy']}"]
    if not converged:
        extra.append("提示          : 未检出收敛标记，请检查 MAX_ITER / 结构是否崩坏")
    return workflow_common.collect_report(work_dir, tag, run_type, converged=converged, extra_lines=extra,
                                         log_file_path=log_file_path)
