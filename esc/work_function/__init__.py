# -*- coding: utf-8 -*-
"""功函数（work function）相关命令集合。

- wf         : 单个目录装配功函数静态计算（局部静电势 LOCPOT）
- wf batch   : 一系列目录批量装配并提交
- wf report  : 扫描结果，算功函数并出 CSV/Markdown 报表，顺带打包 LOCPOT
- wf pack    : 在体系根目录按层级扫描共同文件并打包
"""
from .wf import run_wf_workflow
from .wf_batch import run_wf_batch_workflow
from .wf_report import run_wf_report_workflow
from .wf_pack import run_wf_pack_workflow

__all__ = [
    "run_wf_workflow",
    "run_wf_batch_workflow",
    "run_wf_report_workflow",
    "run_wf_pack_workflow",
]
