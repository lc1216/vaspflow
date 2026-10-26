# -*- coding: utf-8 -*-
"""单点能（``RUN_TYPE ENERGY``）—— 双模式入口。

模式判定**只看磁盘状态**：

* 模式 A（当前目录已算完，``core.is_calc_finished`` 为真）→ 在已有结果上做归集报告；
* 模式 B（当前目录是母容器，扫子目录）→ 已算完的子目录归集，
  有 ``cp2k.inp`` 但没算完的子目录建 ``<name>/scf/`` 并批量提交。
"""

from __future__ import annotations

import cli_args
import core_cp2k as core
import workflow_common
from ui import TaskSubmitter

from . import scf_common

TAG = "scf"
SCRIPT_NAME = scf_common.SCRIPT_NAME

_BATCH_WORDS = ("batch", "b", "all")


def is_batch_args(args):
    """显式批量：``scf batch [容器]``。"""
    return bool(args) and str(args[0]).lower() in _BATCH_WORDS


def run_scf_workflow(args):
    """``cp2kflow scf|energy|sp [目录] [--no-submit] [--collect]``。"""
    if is_batch_args(args):
        from .batch import run_scf_batch  # 函数体内惰性 import：打破与 batch 的循环依赖

        return run_scf_batch(args[1:])

    positional, opts = cli_args.parse_args(args)
    base = workflow_common.resolve_base_dir(positional)

    if cli_args.as_bool(opts, "collect") or core.is_calc_finished(base):
        # 模式 A：当前目录就是算完的目录
        print(f"【scf】模式 A（磁盘状态判定：当前目录已算完）→ 归集报告 @ {base}")
        archive = _execute_single(base)
        print(f"[√] 归集产物: {archive}")
        return archive

    # 模式 B：当前目录是母容器，扫子目录
    print(f"【scf】模式 B（磁盘状态判定：当前目录是母容器）→ 扫子目录 @ {base}")
    from .batch import run_scf_batch

    return run_scf_batch([str(base)])


def _execute_single(work_dir):
    """阶段 10–11：单目录完成判定 + 报告 + 归集（可离线单跑，不用守护循环）。"""
    return scf_common.collect_single(work_dir, TAG)
