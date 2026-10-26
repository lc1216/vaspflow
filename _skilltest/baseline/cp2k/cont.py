# -*- coding: utf-8 -*-
"""无损接续计算工作流（对应 vaspflow-ui 的顶层 cont.py）。

VASP 侧 CONTCAR/WAVECAR/CHGCAR 就是"上一轮的最终结构 + 波函数 + 电荷"；
CP2K 侧对应物是：

    *-pos-1.xyz          -> 多帧轨迹，需要切末帧（core.write_last_frame_snapshot）
    cp2k-RESTART.wfn     -> 波函数，用 &DFT/&SCF/WFN_RESTART_FILE_NAME 复用
    &EXT_RESTART 段      -> RESTART_FILE_NAME / RESTART_DEFAULT，真正的"热启动"开关

被剥离的东西与 VASP 版一致：把任务专属段整段删掉，只保留一次干净的重启计算。
"""

from pathlib import Path

from core import detect_restart_assets, write_last_frame_snapshot
from cp2k.common import build_calc_env, finalize, header, parse_cli_overrides

DEFAULT_DIR = "cont"
CLEAN_PATHS = ["&MOTION", "&FORCE_EVAL/&DFT/&SCF/&OT"]


def run_cont_workflow(args=None):
    cli_overrides, positional = parse_cli_overrides(args)
    base_dir = Path(".")
    target_dir = Path(positional[0]) if positional else Path(DEFAULT_DIR)

    header("CONT 接续计算工作流", target_dir.name)

    assets = detect_restart_assets(base_dir)
    if not any([assets["coords"], assets["wfn"]]):
        print("[-] CP2KFLOW 错误: 当前目录下未找到任何续算资产 "
              "(需要 *-pos-1.xyz 轨迹，或 cp2k-RESTART.wfn 波函数)！")
        print("    👉 请在上一轮算完的计算目录内执行本指令。")
        return None

    # 轨迹末帧 -> 单帧 XYZ（CP2K 的"CONTCAR"），必须在资产交割之前落到母版目录
    if assets["coords"]:
        snapshot = write_last_frame_snapshot(assets["coords"], base_dir / "cp2k.xyz")
        print(f"  [√] 已从轨迹末帧切出单帧结构资产: {assets['coords'].name} ➡️ {snapshot.name}")
    if assets["wfn"]:
        print(f"  [√] 检测到波函数资产: {assets['wfn'].name} (将用 WFN_RESTART_FILE_NAME 复用)")

    # 母版输入里若原本是 GEO_OPT/MD，这里保留其 &FORCE_EVAL 设置，只换 RUN_TYPE
    overrides = {"GLOBAL/RUN_TYPE": "ENERGY"}
    if assets["wfn"]:
        overrides["&FORCE_EVAL/&DFT/&SCF/WFN_RESTART_FILE_NAME"] = assets["wfn"].name
    overrides.update(cli_overrides)

    ok, _ = build_calc_env(base_dir, target_dir, overrides, to_disable=CLEAN_PATHS)
    if not ok:
        return None
    return finalize(target_dir, "CONT 接续计算")
