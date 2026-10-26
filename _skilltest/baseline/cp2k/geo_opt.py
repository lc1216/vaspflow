# -*- coding: utf-8 -*-
"""几何优化工作流（对应 vaspflow-ui 的 opt/geo_opt.py）。

CP2K 侧只需切 RUN_TYPE=GEO_OPT 并给 MAX_ITER；优化器类型与收敛限
（&MOTION/&GEO_OPT 下的 OPTIMIZER / MAX_FORCE 等）沿用母版，不越权改物理参数。
"""

from pathlib import Path

from cp2k.common import build_calc_env, finalize, header, parse_cli_overrides

DEFAULT_DIR = "geo_opt"


def run_geo_workflow(args=None):
    cli_overrides, positional = parse_cli_overrides(args)
    base_dir = Path(".")
    target_dir = Path(positional[0]) if positional else Path(DEFAULT_DIR)

    header("GEO 几何结构弛豫工作流", target_dir.name)

    overrides = {
        "GLOBAL/RUN_TYPE": "GEO_OPT",
        "&MOTION/&GEO_OPT/MAX_ITER": 200,
    }
    overrides.update(cli_overrides)

    ok, _ = build_calc_env(base_dir, target_dir, overrides)
    if not ok:
        return None
    return finalize(target_dir, "GEO 几何优化")
