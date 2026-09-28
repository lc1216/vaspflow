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
    import freq
    import slurm_gen  # 与 vaspflow.py 同级引用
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

    # --- SLURM_GEN 模块 - 集群硬件透视与 Slurm 提交脚本智能生成 ---
    elif cmd in ['cpu', 'sol', 'gpu', 'vtst', 'w90', 'script']:
        target_type = args[0].lower() if cmd == 'script' and len(args) > 0 else cmd
        slurm_gen.generate_slurm_script(target_type)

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
        opt.run_sym_workflow(args)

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

    # --- VOLT 开路电压与晶格演化后处理分析 ---
    elif cmd in ['voltage', 'volt', 'voltage_calc']:
        calc_args = args[1:] if (len(args) > 0 and args[0].lower() == 'calc') else args
        voltage.run_voltage_calc(calc_args)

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

    elif cmd == 'elf':
        esc.run_post_workflow(cmd, args)

    elif cmd == 'dos':
        esc.run_dos_workflow(args)

    elif cmd in ['dos_90', 'dos90', 'wannier_dos']:
        esc.run_dos_90_workflow(args)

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
        esc.run_parchg_workflow(args)

    elif cmd in ['f-band', 'fband', 'forbidden_band']:
        esc.run_fband_workflow(args)

    else:
        print(f"[-] VASPFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
        help.show_help()
        sys.exit(1)


if __name__ == "__main__":
    main()