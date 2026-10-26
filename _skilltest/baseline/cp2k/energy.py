# -*- coding: utf-8 -*-
"""单点能工作流（架构位置对应 vaspflow-ui 的 opt/cell_opt.py 的单点变体）。

RUN_TYPE=ENERGY 时 &MOTION 整个段都是多余的，且 CP2K 对 ENERGY 任务带
&MOTION 子段会报警告/报错，因此这里整段剥离 &MOTION —— 这是 CP2K 相对 VASP
（单点只需 IBRION=-1 与 NSW=0）在"剥离策略"上的必要差异。
"""

from pathlib import Path

from cp2k.common import build_calc_env, finalize, header, parse_cli_overrides

DEFAULT_DIR = "energy"


def run_energy_workflow(args=None):
    cli_overrides, positional = parse_cli_overrides(args)
    base_dir = Path(".")
    target_dir = Path(positional[0]) if positional else Path(DEFAULT_DIR)

    header("ENERGY 单点能工作流", target_dir.name)

    overrides = {"GLOBAL/RUN_TYPE": "ENERGY"}
    overrides.update(cli_overrides)

    ok, _ = build_calc_env(base_dir, target_dir, overrides, to_disable=["&MOTION"])
    if not ok:
        return None
    return finalize(target_dir, "ENERGY 单点能")


# 便于 CLI 用 `scf` / `sp` 作为别名
run_single_point_workflow = run_energy_workflow
