# -*- coding: utf-8 -*-
import sys

try:
    import opt
    import neb
    import conv
    import esc
    import help
    import cont
    import voltage
    import aimd
    import sym
    import freq
except ImportError as e:
    print(f"[-] VASPFLOW 核心初始化失败: 缺失必要的子模块变体 ({e})")
    print("    👉 请检查 ~/vasp/vaspflow/ 路径下的脚本是否完整。")
    sys.exit(1)


def main():
    if len(sys.argv) < 2:
        help.show_help()
        sys.exit(0)

    cmd = sys.argv[1].lower()
    args = sys.argv[2:]

    # =====================================================================
    # 🎛️ 中央动态多路调度总线
    # =====================================================================
    if cmd in ['help', '-h', '--help']:
        help.show_help()

    # --- OPT 结构优化与表面弛豫 ---
    elif cmd in ['cell', 'i']:
        opt.run_cell_workflow(args)

    elif cmd == 'geo':
        opt.run_geo_workflow(args)

    elif cmd in ['surf', 'surf_opt']:
        opt.run_surf_opt_workflow(args)

    elif cmd in ['cont', 'restart']:
        cont.run_cont_workflow(args)

    elif cmd == 'defect':
        opt.run_defect_workflow(args)

    elif cmd == 'sym':
        sym.run_sym_workflow(args)

    # --- FREQ 振动频率与吉布斯自由能分析 ---
    elif cmd in ['freq', 'frequency']:
        freq.run_freq_workflow(args)

    # --- AIMD 分子动力学 ---
    elif cmd == 'aimd':
        if len(args) > 0 and args[0].lower() in ['dp', 'nn', 'dp_gen']:
            aimd.run_dp_gen_workflow(args[1:])
        elif len(args) > 0 and args[0].lower() in ['grad', 'gradient']:
            aimd.run_aimd_gradient_workflow(args[1:])
        else:
            aimd.run_aimd_workflow(args)

    elif cmd == 'anneal':
        aimd.run_anneal_workflow(args)

    # --- VOLT 开路电压 ---
    elif cmd in ['voltage', 'volt']:
        if len(args) > 0 and args[0].lower() == 'calc':
            voltage.run_voltage_calc(args[1:])
        else:
            prep_args = args[1:] if (len(args) > 0 and args[0].lower() == 'prep') else args
            voltage.run_voltage_prep(prep_args)

    # --- NEB 过渡态 ---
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

    # --- CONV 监控 ---
    elif cmd in ['neb_energy', 'energy']:
        conv.run_neb_energy_workflow(args)

    elif cmd in ['neb_traj', 'traj']:
        conv.run_neb_traj_workflow(args)

    elif cmd in ['neb_force', 'force']:
        conv.run_neb_force_workflow(args)

    # --- ESC 电子结构分析 ---
    elif cmd == 'bader':
        esc.run_bader_workflow(args)

    elif cmd == 'bader_vtst':
        esc.run_bader_vtst_workflow(args)

    elif cmd == 'chgspin':
        esc.run_chgspin()

    elif cmd == 'mag':
        esc.run_mag_workflow(args)

    elif cmd == 'cdd':
        esc.run_cdd_workflow(args)

    elif cmd in ['elf', 'dos']:
        esc.run_post_workflow(cmd, args)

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

    elif cmd in ['wf', 'workfunction']:
        esc.run_wf_workflow(args)

    elif cmd == 'parchg':
        if len(args) > 0 and args[0].lower() == 'batch':
            esc.run_batch_parchg_workflow()
        elif len(args) < 2:
            print("[-] VASPFLOW 错误: PARCHG 参数不完整！\n    单轨示例: python vaspflow.py parchg t vbm\n    批量示例: python vaspflow.py parchg batch")
            sys.exit(1)
        else:
            esc.run_post_workflow(cmd, args)

    else:
        print(f"[-] VASPFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
        help.show_help()
        sys.exit(1)


if __name__ == "__main__":
    main()