# -*- coding: utf-8 -*-
"""``md`` 包内共享内核 —— MD 目录组装与轨迹统计。

阶段 3–7 复用平级共享模块 ``workflow_common``；这里只放 MD 专属部分：
``&MOTION &MD`` 的键、要剥离的优化段、以及从 ``MD|`` 行统计温度/能量漂移。
"""

from __future__ import annotations

from pathlib import Path

import core_cp2k as core
import workflow_common

SCRIPT_NAME = workflow_common.SCRIPT_NAME
ASSETS = workflow_common.DEFAULT_ASSETS

#: MD 与优化互斥：起 MD 前必须整段剥离优化段，否则 CP2K 报 section not allowed here。
STRIP_SECTIONS = (("MOTION", "GEO_OPT"), ("MOTION", "CELL_OPT"))

DEFAULT_STEPS = 5000
DEFAULT_TEMPERATURE = 330.0
DEFAULT_TIMESTEP = 0.5
DEFAULT_ENSEMBLE = "NVT"


def build_md_dir(base_dir, target_name="md", steps=None, temperature=None, timestep=None,
                 ensemble=None, job_name=None, profile_name=None, script_type=None,
                 cpus=None, mem=None, walltime=None, verbose=True):
    """阶段 3–7 的 MD 特化。"""
    task_sets = {
        ("MOTION", "MD", "ENSEMBLE"): ensemble or DEFAULT_ENSEMBLE,
        ("MOTION", "MD", "STEPS"): str(steps or DEFAULT_STEPS),
        ("MOTION", "MD", "TEMPERATURE"): f"{float(temperature or DEFAULT_TEMPERATURE):g}",
        ("MOTION", "MD", "TIMESTEP"): f"{float(timestep or DEFAULT_TIMESTEP):g}",
    }
    return workflow_common.build_calc_dir(
        base_dir,
        target_name,
        run_type="MD",
        set_values=task_sets,
        set_flags={("MOTION", "MD"): True},
        remove_paths=list(STRIP_SECTIONS),
        assets=ASSETS,
        inherit=True,
        job_name=job_name or "md",
        profile_name=profile_name,
        script_type=script_type,
        cpus=cpus,
        mem=mem,
        walltime=walltime,
        verbose=verbose,
    )


def md_summary(out_path="cp2k.out"):
    """纯函数：喂一个 ``cp2k.out`` 就能做 MD 后处理（可在守护循环外单测）。"""
    info = core.read_cp2k_out(out_path)
    traj = info["md_trajectory"]
    temps = [row["temperature"] for row in traj if "temperature" in row]
    pots = [row["potential"] for row in traj if "potential" in row]
    summary = {
        "steps": info["md_steps"],
        "temp_mean": sum(temps) / len(temps) if temps else None,
        "temp_min": min(temps) if temps else None,
        "temp_max": max(temps) if temps else None,
        "potential_first": pots[0] if pots else None,
        "potential_last": pots[-1] if pots else None,
        "potential_drift": (pots[-1] - pots[0]) if len(pots) > 1 else None,
        "completed": info["completed"],
    }
    return summary


def collect_md_results(work_dir, tag="md", expect_steps=None, log_file_path=None):
    """阶段 10–11 的 MD 特化：完成判定 = 出队 + 产物非空 + 步数达标。"""
    out_path = Path(work_dir) / "cp2k.out"
    summary = md_summary(out_path)
    done = core.md_completed(out_path, expect_steps)
    extra = [
        f"实测步数      : {summary['steps']}（期望 {expect_steps if expect_steps else '不限'}）",
        f"温度均值(K)   : {_fmt(summary['temp_mean'])}",
        f"温度区间(K)   : {_fmt(summary['temp_min'])} ~ {_fmt(summary['temp_max'])}",
        f"势能首/末(a.u.): {_fmt(summary['potential_first'])}  {_fmt(summary['potential_last'])}",
        f"势能漂移(a.u.) : {_fmt(summary['potential_drift'])}",
        "步数达标      : " + ("YES" if done else "NO"),
    ]
    return workflow_common.collect_report(work_dir, tag, "MD", converged=done, extra_lines=extra,
                                         log_file_path=log_file_path)


def _fmt(value):
    return "n/a" if value is None else f"{value:.6f}"
