# -*- coding: utf-8 -*-
"""``scf`` 包内共享内核 —— 单点能目录组装、容器扫描、逐目录与容器级归集。

双模式入口的**判定只看磁盘状态**（``core.is_calc_finished``）：必需文件是否齐全且非空，
不看用户口头声明。批量扫描结果直接是 ``submit_batch`` 要的 ``[(name, dir, tag)]``。
"""

from __future__ import annotations

from pathlib import Path

import core_cp2k as core
import workflow_common

SCRIPT_NAME = workflow_common.SCRIPT_NAME
ASSETS = workflow_common.DEFAULT_ASSETS
ARTIFACTS = workflow_common.DEFAULT_ARTIFACTS

#: 单点能不做任何运动：把三个运动段整段剥离，否则 CP2K 会带着上一步的 RUN_TYPE 语义跑。
STRIP_SECTIONS = (("MOTION", "GEO_OPT"), ("MOTION", "CELL_OPT"), ("MOTION", "MD"))


def build_scf_dir(base_dir, target_name="scf", job_name=None, profile_name=None, script_type=None,
                  cpus=None, mem=None, walltime=None, verbose=True):
    """阶段 3–7 的单点能特化：``RUN_TYPE ENERGY`` + 保精度继承（EPS_SCF / CUTOFF 互锁）。

    单点能不引入任何新键：精度参数全部由 ``inherit_numerics`` 从母版带过来，
    这样"母版 → 单点能"的能量才可比（这是 CP2K 侧的 FFT 网格互锁等价物）。
    """
    return workflow_common.build_calc_dir(
        base_dir,
        target_name,
        run_type="ENERGY",
        set_values=None,
        set_flags=None,
        remove_paths=list(STRIP_SECTIONS),
        assets=ASSETS,
        inherit=True,
        job_name=job_name or target_name,
        profile_name=profile_name,
        script_type=script_type,
        cpus=cpus,
        mem=mem,
        walltime=walltime,
        verbose=verbose,
    )


def scf_summary(out_path="cp2k.out"):
    """纯函数：喂一个 ``cp2k.out`` 就能给出单点能摘要。"""
    info = core.read_cp2k_out(out_path)
    return {
        "energy": info["final_energy"],
        "energies": info["energies"],
        "scf_converged": info["scf_converged"],
        "scf_steps": info["scf_steps"],
        "completed": info["completed"],
        "aborted": info["aborted"],
    }


def scan_children(container):
    """扫一层子目录，按磁盘状态分类。

    返回 ``(finished_dirs, pending_dirs)``：
    ``finished`` = 已有非空 cp2k.out 且正常收尾；``pending`` = 有非空 cp2k.inp 但还没算完。
    """
    container = Path(container)
    finished, pending = [], []
    if not container.is_dir():
        return finished, pending
    for child in sorted(container.iterdir()):
        if not child.is_dir() or child.name.endswith("_collected"):
            continue
        if core.is_calc_finished(child):
            finished.append(child)
        elif (child / "cp2k.inp").exists() and (child / "cp2k.inp").stat().st_size > 0:
            pending.append(child)
    return finished, pending


def job_queue_for(pending_dirs, target_name="scf"):
    """把待算子目录变成 ``submit_batch`` 的队列元素 ``(name, c_dir, tag)``。

    这里只**组装目录**，提交动作留给任务模块显式调用（``--no-submit`` 才能贯穿）。
    """
    queue = []
    for child in pending_dirs:
        target = build_scf_dir(child, target_name=target_name, verbose=False)
        queue.append((child.name, target, target_name))
    return queue


def collect_single(work_dir, tag="scf", log_file_path=None):
    """单目录归集（模式 A / 守护后处理）：``converged`` 用 SCF 收敛判定。"""
    out_path = Path(work_dir) / "cp2k.out"
    summary = scf_summary(out_path)
    extra = [
        f"单点能(a.u.)  : {summary['energy']}",
        f"SCF 步数      : {summary['scf_steps']}",
        "SCF 收敛      : " + ("YES" if summary["scf_converged"] else "NO"),
    ]
    return workflow_common.collect_report(
        work_dir, tag, "ENERGY", converged=summary["scf_converged"], extra_lines=extra,
        log_file_path=log_file_path,
    )


def collect_container(container, tag="scf", log_file_path=None):
    """容器级归集：所有已算完的子目录 → 一张 ``SCF_REPORT_TOTAL.txt`` 大表 → 打包。

    归集目录 ``<container>/<tag>_collected`` 与任何作业目录都不同名；
    ``assert_collect_separate`` 会拒绝「归集目录是作业目录祖先」的危险配置。
    """
    container = Path(container)
    finished, _pending = scan_children(container)
    if not finished:
        print(f"[~] {container} 下没有已算完的子目录，跳过容器级归集")
        return None

    collect = core.collect_dir_for(container, tag)
    core.assert_collect_separate(collect, finished)
    collect.mkdir(parents=True, exist_ok=True)

    rows = []
    for child in finished:
        summary = scf_summary(child / "cp2k.out")
        core.stage_assets(child, collect / child.name, ARTIFACTS)
        rows.append((child.name, summary))

    lines = [
        "=" * 88,
        f" SCF_REPORT_TOTAL —— 容器 {container}（{len(rows)} 个子目录）",
        "=" * 88,
        f"{'子目录':<24}{'单点能(a.u.)':>20}{'SCF收敛':>10}{'SCF步数':>9}{'正常收尾':>10}",
        "-" * 88,
    ]
    for name, s in rows:
        energy = f"{s['energy']:.8f}" if s["energy"] is not None else "n/a"
        lines.append(
            f"{name:<24}{energy:>20}{('YES' if s['scf_converged'] else 'NO'):>10}"
            f"{(s['scf_steps'] if s['scf_steps'] is not None else '-'):>9}"
            f"{('YES' if s['completed'] else 'NO'):>10}"
        )
    energies = [s["energy"] for _n, s in rows if s["energy"] is not None]
    lines += ["-" * 88, f"子目录数: {len(rows)}    有能量: {len(energies)}"]
    if energies:
        lines.append(f"最低能量(a.u.): {min(energies):.8f}   最高能量(a.u.): {max(energies):.8f}")
    lines.append("")
    lines.append("> 归集目录与作业目录不同名；打包后仅删除归集目录，原始 cp2k.out 原地保留。")
    core.write_report(collect / "SCF_REPORT_TOTAL.txt", lines)

    if log_file_path:
        import ui

        ui._log(log_file_path, f"[√] 容器归集完成: {container}（{len(rows)} 个子目录）")
    return core.pack_and_clean(collect)
