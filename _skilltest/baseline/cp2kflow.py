# -*- coding: utf-8 -*-
"""CP2KFLOW —— CP2K 计算流水线统一命令行入口（Level 2 入口层）。

架构与 vaspflow-ui 的 vaspflow.py 同构：
    入口层(cp2kflow.py) -> 领域层(cp2k/) -> 基础设施层(core / ui / slurm_gen)

用法:
    python cp2kflow.py help
    python cp2kflow.py geo [目录名] [KEY=VALUE ...] [--no-submit]
    python cp2kflow.py md  work/md_330k
    python cp2kflow.py energy --no-submit
    python cp2kflow.py ssmp|psmp|gpu          # 生成 Slurm 作业脚本
"""

import sys

try:
    import cp2k
    import help
    import slurm_gen
    from ui import TaskSubmitter
except ImportError as e:
    print(f"[-] CP2KFLOW 核心初始化失败: 缺失必要的子模块变体 ({e})")
    print("    👉 请确认 core.py / ui.py / slurm_gen.py / help.py 与 cp2k/ 目录在同一路径下。")
    sys.exit(1)

NO_SUBMIT_FLAGS = ("--no-submit", "-no-submit", "--nosubmit")


def main():
    raw_args = sys.argv[1:]
    if not raw_args:
        help.show_help()
        sys.exit(0)

    # 1. 扫描并全局剔除 --no-submit
    no_submit_mode = False
    filtered_args = []
    for arg in raw_args:
        if arg.lower() in NO_SUBMIT_FLAGS:
            no_submit_mode = True
        else:
            filtered_args.append(arg)

    # 2. 通知 ui 层全局锁定提交状态（同时自动屏蔽后台守护注入）
    if no_submit_mode:
        TaskSubmitter.set_submit_enabled(False)

    if not filtered_args:
        help.show_help()
        sys.exit(0)

    cmd = filtered_args[0].lower()
    args = filtered_args[1:]

    # =====================================================================
    # 🎛️ 中央动态多路调度总线
    # =====================================================================
    if cmd in ["help", "-h", "--help"]:
        help.show_help()

    # --- SCRIPT 模块：生成作业脚本 ---
    elif cmd in ["ssmp", "cpu", "psmp", "mpi", "gpu"]:
        slurm_gen.generate_slurm_script(cmd)
    elif cmd == "script":
        target_type = args[0].lower() if args else "ssmp"
        slurm_gen.generate_slurm_script(target_type)

    # --- OPT 模块：几何优化 ---
    elif cmd in ["geo", "relax", "opt"]:
        cp2k.run_geo_workflow(args)

    # --- MD 模块：分子动力学 ---
    elif cmd in ["md", "aimd", "dynamics"]:
        cp2k.run_md_workflow(args)

    # --- 单点能 ---
    elif cmd in ["energy", "scf", "sp", "single_point"]:
        cp2k.run_energy_workflow(args)

    # --- 接续计算 ---
    elif cmd in ["cont", "restart"]:
        cp2k.run_cont_workflow(args)

    else:
        print(f"[-] CP2KFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
        help.show_help()
        sys.exit(1)


if __name__ == "__main__":
    main()
