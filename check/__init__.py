# -*- coding: utf-8 -*-
"""`check` 命令集。

  check [目录...]   输入文件自检（POTCAR/POSCAR/INCAR 一致性）
  check gpu         服务器 GPU 使用情况
  check cpu         服务器 CPU 使用情况
  check slurm       当前 Slurm 任务及其执行目录

实现文件：
  checkinp.py   输入自检（原根目录 checks.py）
  check_gpu.py  GPU 报告
  check_cpu.py  CPU 报告
  check_slurm.py Slurm 任务与执行地址
"""

from .checkinp import check_dir, format_issues, run_check_cli
from .check_gpu import run_check_gpu
from .check_cpu import run_check_cpu
from .check_slurm import run_check_slurm

__all__ = [
    "check_dir",
    "format_issues",
    "run_check_cli",
    "run_check_gpu",
    "run_check_cpu",
    "run_check_slurm",
]
