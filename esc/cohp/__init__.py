# -*- coding: utf-8 -*-
"""COHP 子模块（LOBSTER 相关）。

模块划分：
    workflow.py   COHP 计算环境构建（lobsterin 生成、VASP + LOBSTER 级联提交）
    report.py     LOBSTER 输出 -> CSV / 报表 / 图片总入口
    plot.py       曲线、分面图、积分点线图的绘制
    lobster_io.py *CAR.lobster / ICOHPLIST.lobster 的稳健读取

对外常用入口：
    run_cohp_workflow          构建并提交 COHP 计算
    run_cohp_report_workflow   把已有结果整理成 CSV + 图片 + 报表
"""

from .compare import run_cohp_compare_workflow
from .lobster_io import read_car, read_icohplist
from .plot import (ensure_curve_plots, plot_curve, plot_integrals, plot_panels)
from .report import build_plot_dat, run_cohp_report_workflow
from .workflow import (LobsterinGenerator, ensure_lobster_available,
                       required_bands, run_cohp_workflow)

__all__ = [
    # workflow
    "run_cohp_workflow",
    "LobsterinGenerator",
    "ensure_lobster_available",
    "required_bands",
    # report
    "run_cohp_report_workflow",
    "run_cohp_compare_workflow",
    "build_plot_dat",
    # plot
    "ensure_curve_plots",
    "plot_curve",
    "plot_panels",
    "plot_integrals",
    # io
    "read_car",
    "read_icohplist",
]
