# -*- coding: utf-8 -*-
__version__ = "0.1.0"

import sys

try:
    import core
    import opt
    import neb
    import conv
    import model
    import esc
    import help
    import cont
    import voltage
    import aimd
    import freq
    import slurm_gen
    from ui import TaskSubmitter   # 引入统一调度器
    import ui as ui_module
except ImportError as e:
    print(f"[-] VASPFLOW 核心初始化失败: 缺失必要的子模块变体 ({e})")
    print("    👉 请检查 ~/vasp/vaspflow/ 路径下的脚本是否完整。")
    sys.exit(1)


# 让"复制母版得到的作业脚本"在提交前也按当前机器配置自动修正：
# cell / defect_opt / dos / bader / neb / aimd 等流程都走 TaskSubmitter.submit_job，
# 所以在这一个收口处接钩子即可，不必逐个改复制点。未配置机器时不动任何字节。
ui_module.set_script_postprocessor(slurm_gen.patch_job_script)


def main():
    # CLI 交互模式下，检测到 f 区元素时可以询问是否将 LREAL 设为 .FALSE.
    core.F_BLOCK_LREAL_PROMPT_ENABLED = True
    raw_args = sys.argv[1:]
    if not raw_args:
        help.show_help()
        sys.exit(0)

    # 1. 扫描并全局剔除 --no-submit / -no-submit 参数
    no_submit_mode = False
    filtered_args = []
    for a in raw_args:
        if a.lower() in ['--no-submit', '-no-submit', '--nosubmit']:
            no_submit_mode = True
        else:
            filtered_args.append(a)

    # 2. 通知 ui.py 全局锁定提交状态
    if no_submit_mode:
        TaskSubmitter.set_submit_enabled(False)

    if not filtered_args:
        help.show_help()
        sys.exit(0)

    cmd = filtered_args[0].lower()
    args = filtered_args[1:]

    # =====================================================================
    # 🎛️ 中央动态多路调度总线 (后续完全保持原状)
    # =====================================================================
    if cmd in ['help', '-h', '--help']:
        help.show_help()

    elif cmd in ['version', '-v', '--version']:
        print(f"vaspflow {__version__}")

    elif cmd in ['cpu', 'sol', 'gpu', 'vtst', 'w90', 'script']:
        target_type = args[0].lower() if cmd == 'script' and len(args) > 0 else cmd
        slurm_gen.generate_slurm_script(target_type)

    elif cmd in ['setup', 'config']:
        from tools.setup import run_setup_workflow
        raise SystemExit(run_setup_workflow(args))

    elif cmd in ['check', 'chk', 'checkinp']:
        from check import (run_check_cli, run_check_gpu, run_check_cpu,
                           run_check_slurm)
        sub = (args[0].lower() if args else "")
        if sub in ('gpu', 'cuda', 'nvidia'):
            raise SystemExit(run_check_gpu(args[1:]))
        if sub in ('cpu', 'core', 'cores'):
            raise SystemExit(run_check_cpu(args[1:]))
        if sub in ('slurm', 'job', 'jobs', 'queue', 'q'):
            raise SystemExit(run_check_slurm(args[1:]))
        raise SystemExit(run_check_cli(args))
    elif cmd in ['check_gpu', 'gpucheck']:
        from check import run_check_gpu
        raise SystemExit(run_check_gpu(args))
    elif cmd in ['check_cpu', 'cpucheck']:
        from check import run_check_cpu
        raise SystemExit(run_check_cpu(args))
    elif cmd in ['check_slurm', 'slurmcheck']:
        from check import run_check_slurm
        raise SystemExit(run_check_slurm(args))

    elif cmd in ['cell', 'i']:
        opt.run_cell_workflow(args)

    elif cmd == 'geo':
        opt.run_geo_workflow(args)

    elif cmd in ['surf', 'surf_opt']:
        opt.run_surf_opt_workflow(args)

    elif cmd in ['adsorb', 'ads']:
        opt.run_adsorb_workflow(args)

    elif cmd in ['cont', 'restart']:
        cont.run_cont_workflow(args)

    elif cmd == 'defect':
        opt.run_defect_workflow(args)

    elif cmd == 'sym':
        opt.run_sym_workflow(args)

    elif cmd in ['freq', 'frequency']:
        freq.run_freq_workflow(args)

    # --- AIMD 分子动力学与阿伦尼乌斯扩散 ---
    elif cmd in ['arrhenius', 'arr']:
        aimd.run_arrhenius_workflow(args)

    elif cmd == 'aimd':
        if len(args) > 0 and args[0].lower() in ['dp', 'nn', 'dp_gen']:
            aimd.run_dp_gen_workflow(args[1:])
        elif len(args) > 0 and args[0].lower() in ['grad', 'gradient']:
            aimd.run_aimd_gradient_workflow(args[1:])
        elif len(args) > 0 and args[0].lower() in ['arrhenius', 'arr']:
            aimd.run_arrhenius_workflow(args[1:])
        else:
            aimd.run_aimd_workflow(args)

    elif cmd == 'anneal':
        aimd.run_anneal_workflow(args)

    elif cmd in ['voltage', 'volt', 'voltage_calc']:
        calc_args = args[1:] if (len(args) > 0 and args[0].lower() == 'calc') else args
        voltage.run_voltage_calc(calc_args)

    elif cmd == 'neb':
        if len(args) > 0 and args[0].lower() in ['multi', 'chain']:
            neb.run_multi_neb_workflow(args[1:])
        else:
            neb.run_auto_neb_workflow(args)

    elif cmd == 'neb1':
        neb.run_neb1_workflow(args)

    elif cmd == 'neb2':
        neb.run_neb2_workflow(args)

    elif cmd == 'neb3':
        neb.run_neb3_workflow(args)

    elif cmd in ['neb_energy', 'energy']:
        neb.run_neb_energy_workflow(args)

    elif cmd in ['neb_traj', 'traj']:
        neb.run_neb_traj_workflow(args)

    elif cmd in ['neb_force', 'force']:
        neb.run_neb_force_workflow(args)

    elif cmd in ['sym_energy', 'symen', 'defect_energy']:
        conv.run_sym_energy_workflow(args)

    elif cmd in ['status', 'conv_status', 'done']:
        conv.run_conv_status_workflow(args)

    elif cmd == 'bader':
        esc.run_bader_workflow(args)

    elif cmd == 'bader_vtst':
        esc.run_bader_vtst_workflow(args)

    elif cmd in ['chg', 'chgprof', 'chg_plot']:
        esc.run_chg_plot_workflow(args)

    elif cmd == 'chgspin':
        esc.run_chgspin(args)

    elif cmd == 'mag':
        esc.run_mag_workflow(args)

    elif cmd in ['cdd3', 'cdd_delta', 'cdd_sub']:
        esc.run_cdd3_workflow(args)

    elif cmd == 'cdd':
        # 默认走三分量差分（会先问任务类型：表面模型 / 掺杂模型）。
        # cdd total / cdd legacy 保留原来的"只建静态计算环境"的单目录行为。
        if args and args[0] in ('opt', 'total', 'legacy', 'env'):
            esc.run_cdd_workflow(args[1:])
        elif args and args[0] in ('batch', 'all'):
            esc.run_cdd3_workflow(args[1:])
        else:
            esc.run_cdd3_workflow(args)

    elif cmd == 'elf':
        esc.run_post_workflow(cmd, args)

    elif cmd == 'dos':
        esc.run_dos_workflow(args)

    elif cmd in ['dos_90', 'dos90', 'wannier_dos']:
        esc.run_dos_90_workflow(args)

    elif cmd == 'cohp' and args and args[0] in ('compare', 'cmp', 'diff'):
        esc.run_cohp_compare_workflow(args[1:])

    elif cmd == 'cohp' and args and args[0] in ('report', 'csv', 'post'):
        esc.run_cohp_report_workflow(args[1:])

    elif cmd == 'cohp':
        esc.run_cohp_workflow(args)
        
    elif cmd in ['bca', 'band_coupling', 'coupling']:
        esc.run_bca_workflow(args)

    elif cmd in ['cfs', '10dq']:
        esc.run_cfs_workflow(args)

    elif cmd in ['pbc', 'pband', 'p_band']:
        esc.run_pbc_workflow(args)

    elif cmd in ['dbc', 'dband', 'd_band']:
        esc.run_dbc_workflow(args)

    elif cmd in ['rsh', 'hamiltonian', 'hopping']:
        esc.run_rsh_workflow(args)

    elif cmd in ['model', 'mk']:
        if args and args[0] in ('surf', 'surface', 'slab'):
            model.run_model_surf_workflow(args[1:])
        else:
            model.run_model_workflow(args)

    elif cmd in ['pack', 'tool', 'tools', 'util']:
        from tools import run_pack_workflow
        sub = args[1:] if (cmd != 'pack' and args and args[0] in ('pack', 'tar')) else args
        run_pack_workflow(sub)

    elif cmd in ['wf', 'workfunction']:
        if args and args[0] == 'batch':
            esc.run_wf_batch_workflow(args[1:])
        elif args and args[0] == 'report':
            esc.run_wf_report_workflow(args[1:])
        elif args and args[0] == 'pack':
            from tools import run_pack_workflow
            print("[i] wf pack 已移到辅助工具模块，等价命令：python vaspflow.py pack")
            run_pack_workflow(args[1:])
        elif args and args[0] == 'plot':
            esc.run_wf_plot_workflow(args[1:])
        else:
            esc.run_wf_workflow(args)

    elif cmd == 'parchg':
        esc.run_parchg_workflow(args)

    elif cmd in ['f-band', 'fband', 'forbidden_band']:
        esc.run_fband_workflow(args)

    else:
        print(f"[-] VASPFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
        help.show_help()
        sys.exit(1)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n[!] 已取消（Ctrl-C）")
        raise SystemExit(130)