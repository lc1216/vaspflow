# -*- coding: utf-8 -*-
"""分子动力学工作流（架构位置对应 vaspflow-ui 的 aimd/aimd_core.py）。

CP2K 的 MD 参数都在 &MOTION/&MD 下：温度是 TEMPERATURE、步数是 STEPS。
ENSEMBLE 默认沿用母版（通常 NVT）；切到 MD 时必须**整段剥离 &GEO_OPT**，
否则 CP2K 会因 &MOTION 下同时出现 GEO_OPT 与 MD 而报 section not allowed here。
"""

from pathlib import Path

from cp2k.common import build_calc_env, finalize, header, parse_cli_overrides

DEFAULT_DIR = "md"


def run_md_workflow(args=None):
    cli_overrides, positional = parse_cli_overrides(args)
    base_dir = Path(".")
    target_dir = Path(positional[0]) if positional else Path(DEFAULT_DIR)

    header("MD 分子动力学工作流", target_dir.name)

    overrides = {
        "GLOBAL/RUN_TYPE": "MD",
        "&MOTION/&MD/STEPS": 5000,
        "&MOTION/&MD/TEMPERATURE": 330,
    }
    overrides.update(cli_overrides)

    # 母版若原本是 GEO_OPT，&GEO_OPT 段必须整段剥离
    ok, _ = build_calc_env(base_dir, target_dir, overrides, to_disable=["&MOTION/&GEO_OPT"])
    if not ok:
        return None
    return finalize(target_dir, "MD 分子动力学")
