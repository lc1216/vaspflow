# -*- coding: utf-8 -*-
"""批量单点能：扫母容器 → 已算完的归集、未算完的建目录并 ``submit_batch`` → 守护。

与 ``single_point`` 互相需要（模式 B ↔ 模式 A），**用函数体内惰性 import 打破循环**
（skill §3.3 的手法），而不是把共享逻辑硬塞进其中一个模块。
"""

from __future__ import annotations

from pathlib import Path

import cli_args
import core_cp2k as core
import ui
import workflow_common
from ui import TaskSubmitter

from . import scf_common

TAG = "scf"
SCRIPT_NAME = scf_common.SCRIPT_NAME


def run_scf_batch(args):
    """``cp2kflow scf batch [容器] [--no-submit] [--collect]``。"""
    positional, opts = cli_args.parse_args(args)
    container = workflow_common.resolve_base_dir(positional)
    print(f"【scf batch】容器={container}")

    finished, pending = scf_common.scan_children(container)
    print(f"[*] 扫描结果：已算完 {len(finished)} 个，待起算 {len(pending)} 个"
          f"（判定只看磁盘状态：cp2k.inp / cp2k.out 是否非空且正常收尾）")

    archive = None
    if finished or cli_args.as_bool(opts, "collect"):
        archive = scf_common.collect_container(container, TAG)
        if archive:
            print(f"[√] 容器级归集产物: {archive}")

    if not pending:
        print("[~] 没有待起算的子目录；批量提交流程结束（不做任何提交）")
        return archive

    queue = scf_common.job_queue_for(pending, target_name=TAG)
    for name, c_dir, tag in queue:
        print(f"    [queue] {name} -> {c_dir.relative_to(container)}  tag={tag}")

    submitted = TaskSubmitter.submit_batch(queue, SCRIPT_NAME, desc="SCF 批量")
    if not submitted:
        # 演练模式（--no-submit）或全部提交失败：目录与脚本已就绪，直接收工
        print("[~] 队列成功项为 0（演练或提交失败）：不注入守护进程")
        return archive

    TaskSubmitter.daemonize(
        _daemon_scf_listener, str(container), submitted, log_file=Path(container) / "scf_daemon.log"
    )
    return [archive] + [jid for _n, _d, jid in submitted]


def _daemon_scf_listener(container, submitted, log_file_path=None, max_rounds=0, query_interval=None):
    """守护回调：契约要求接受 ``log_file_path``；等待全部出队后逐目录归集。"""
    job_ids = [jid for _name, _c_dir, jid in submitted]
    ui._log(log_file_path, f"[*] 批量守护开始: 容器 {container}，作业 {job_ids}")
    ui.wait_for_jobs(job_ids, max_rounds=max_rounds, interval=query_interval, log_file_path=log_file_path)

    collected = []
    for name, c_dir, jid in submitted:
        # 阶段 10：Slurm 出队 **且** 产物非空，双条件
        if not core.has_output(c_dir):
            ui._log(log_file_path, f"[-] {name}: 出队但 cp2k.out 为空/缺失，跳过")
            continue
        archive = scf_common.collect_single(c_dir, TAG, log_file_path=log_file_path)
        collected.append(archive)
        ui._log(log_file_path, f"[√] {name} 归集完成: {archive}")
    ui._log(log_file_path, f"[√] 批量守护结束：成功归集 {len(collected)}/{len(submitted)}")
    return collected
