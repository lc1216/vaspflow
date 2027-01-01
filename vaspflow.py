# -*- coding: utf-8 -*-
__version__ = "0.1.0"

import sys
import importlib

try:
    import core
    import help
    import slurm_gen
    import ui as ui_module
    from ui import TaskSubmitter   # 引入统一调度器
except ImportError as e:
    print(f"[-] VASPFLOW 核心初始化失败: {e}")
    print("    请确认已安装 requirements.txt 中的依赖，且脚本目录完整。")
    sys.exit(1)


# 让"复制母版得到的作业脚本"在提交前也按当前机器配置自动修正：
# 所有走 TaskSubmitter.submit_job / submit_dependent_job 的流程都会经过这个钩子。
# 未配置机器时不动任何字节。
ui_module.set_script_postprocessor(slurm_gen.patch_job_script)


def _configure_console():
    """Windows GBK 管道/终端下 emoji 等字符会导致 UnicodeEncodeError；统一放宽编码。"""
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass


def _mod(name):
    """惰性导入领域包：只有真正用到该命令时才加载其依赖。"""
    return importlib.import_module(name)


def _finish(result):
    """把工作流返回的整数退出码传播给进程；None 视为成功。"""
    if isinstance(result, int) and not isinstance(result, bool):
        raise SystemExit(result)
    return result


def main():
    _configure_console()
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
    # 中央动态多路调度总线：只做分派；子模块返回 int 时作为退出码
    # =====================================================================
    if cmd in ['help', '-h', '--help']:
        help.show_help()

    elif cmd in ['version', '-v', '--version']:
        print(f"vaspflow {__version__}")

    elif cmd in ['cpu', 'sol', 'gpu', 'vtst', 'w90', 'script']:
        target_type = args[0].lower() if cmd == 'script' and len(args) > 0 else cmd
        _finish(slurm_gen.generate_slurm_script(target_type))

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
        _finish(_mod('opt').run_cell_workflow(args))

    elif cmd == 'geo':
        _finish(_mod('opt').run_geo_workflow(args))

    elif cmd in ['surf', 'surf_opt']:
        _finish(_mod('opt').run_surf_opt_workflow(args))

    elif cmd in ['adsorb', 'ads']:
        _finish(_mod('opt').run_adsorb_workflow(args))

    elif cmd in ['cont', 'restart']:
        _finish(_mod('cont').run_cont_workflow(args))

    elif cmd == 'defect':
        _finish(_mod('opt').run_defect_workflow(args))

    elif cmd == 'sym':
        _finish(_mod('opt').run_sym_workflow(args))

    elif cmd in ['freq', 'frequency']:
        _finish(_mod('freq').run_freq_workflow(args))

    # --- AIMD 分子动力学与阿伦尼乌斯扩散 ---
    elif cmd in ['arrhenius', 'arr']:
        _finish(_mod('aimd').run_arrhenius_workflow(args))

    elif cmd == 'aimd':
        aimd = _mod('aimd')
        if len(args) > 0 and args[0].lower() in ['dp', 'nn', 'dp_gen']:
            _finish(aimd.run_dp_gen_workflow(args[1:]))
        elif len(args) > 0 and args[0].lower() in ['grad', 'gradient']:
            _finish(aimd.run_aimd_gradient_workflow(args[1:]))
        elif len(args) > 0 and args[0].lower() in ['arrhenius', 'arr']:
            _finish(aimd.run_arrhenius_workflow(args[1:]))
        else:
            _finish(aimd.run_aimd_workflow(args))

    elif cmd == 'anneal':
        _finish(_mod('aimd').run_anneal_workflow(args))

    elif cmd in ['voltage', 'volt', 'voltage_calc']:
        calc_args = args[1:] if (len(args) > 0 and args[0].lower() == 'calc') else args
        _finish(_mod('voltage').run_voltage_calc(calc_args))

    elif cmd == 'neb':
        neb = _mod('neb')
        if len(args) > 0 and args[0].lower() in ['multi', 'chain']:
            _finish(neb.run_multi_neb_workflow(args[1:]))
        else:
            _finish(neb.run_auto_neb_workflow(args))

    elif cmd == 'neb1':
        _finish(_mod('neb').run_neb1_workflow(args))

    elif cmd == 'neb2':
        _finish(_mod('neb').run_neb2_workflow(args))

    elif cmd == 'neb3':
        _finish(_mod('neb').run_neb3_workflow(args))

    elif cmd in ['neb_energy', 'energy']:
        _finish(_mod('neb').run_neb_energy_workflow(args))

    elif cmd in ['neb_traj', 'traj']:
        _finish(_mod('neb').run_neb_traj_workflow(args))

    elif cmd in ['neb_force', 'force']:
        _finish(_mod('neb').run_neb_force_workflow(args))

    elif cmd in ['sym_energy', 'symen', 'defect_energy']:
        _finish(_mod('conv').run_sym_energy_workflow(args))

    elif cmd in ['status', 'conv_status', 'done']:
        _finish(_mod('conv').run_conv_status_workflow(args))

    elif cmd == 'bader':
        _finish(_mod('esc').run_bader_workflow(args))

    elif cmd == 'bader_vtst':
        _finish(_mod('esc').run_bader_vtst_workflow(args))

    elif cmd in ['chg', 'chgprof', 'chg_plot']:
        _finish(_mod('esc').run_chg_plot_workflow(args))

    elif cmd == 'chgspin':
        _finish(_mod('esc').run_chgspin(args))

    elif cmd == 'mag':
        _finish(_mod('esc').run_mag_workflow(args))

    elif cmd in ['cdd3', 'cdd_delta', 'cdd_sub']:
        _finish(_mod('esc').run_cdd3_workflow(args))

    elif cmd == 'cdd':
        # 默认走三分量差分（会先问任务类型：表面模型 / 掺杂模型）。
        # cdd total / cdd legacy 保留原来的"只建静态计算环境"的单目录行为。
        esc = _mod('esc')
        if args and args[0] in ('opt', 'total', 'legacy', 'env'):
            _finish(esc.run_cdd_workflow(args[1:]))
        elif args and args[0] in ('batch', 'all'):
            _finish(esc.run_cdd3_workflow(args[1:]))
        else:
            _finish(esc.run_cdd3_workflow(args))

    elif cmd == 'elf':
        _finish(_mod('esc').run_post_workflow(cmd, args))

    elif cmd == 'dos':
        _finish(_mod('esc').run_dos_workflow(args))

    elif cmd in ['dos_90', 'dos90', 'wannier_dos']:
        _finish(_mod('esc').run_dos_90_workflow(args))

    elif cmd == 'cohp' and args and args[0] in ('compare', 'cmp', 'diff'):
        _finish(_mod('esc').run_cohp_compare_workflow(args[1:]))

    elif cmd == 'cohp' and args and args[0] in ('report', 'csv', 'post'):
        _finish(_mod('esc').run_cohp_report_workflow(args[1:]))

    elif cmd == 'cohp':
        _finish(_mod('esc').run_cohp_workflow(args))

    elif cmd in ['bca', 'band_coupling', 'coupling']:
        _finish(_mod('esc').run_bca_workflow(args))

    elif cmd in ['cfs', '10dq']:
        _finish(_mod('esc').run_cfs_workflow(args))

    elif cmd in ['pbc', 'pband', 'p_band']:
        _finish(_mod('esc').run_pbc_workflow(args))

    elif cmd in ['dbc', 'dband', 'd_band']:
        _finish(_mod('esc').run_dbc_workflow(args))

    elif cmd in ['rsh', 'hamiltonian', 'hopping']:
        _finish(_mod('esc').run_rsh_workflow(args))

    elif cmd in ['model', 'mk']:
        model = _mod('model')
        if args and args[0] in ('surf', 'surface', 'slab'):
            _finish(model.run_model_surf_workflow(args[1:]))
        else:
            _finish(model.run_model_workflow(args))

    elif cmd in ['pack', 'tool', 'tools', 'util']:
        sub = args[1:] if (cmd != 'pack' and args and args[0] in ('pack', 'tar')) else args
        _finish(_mod('tools').run_pack_workflow(sub))

    elif cmd in ['wf', 'workfunction']:
        esc = _mod('esc')
        if args and args[0] == 'batch':
            _finish(esc.run_wf_batch_workflow(args[1:]))
        elif args and args[0] == 'report':
            _finish(esc.run_wf_report_workflow(args[1:]))
        elif args and args[0] == 'pack':
            print("[i] wf pack 已移到辅助工具模块，等价命令：python vaspflow.py pack")
            _finish(_mod('tools').run_pack_workflow(args[1:]))
        elif args and args[0] == 'plot':
            _finish(esc.run_wf_plot_workflow(args[1:]))
        else:
            _finish(esc.run_wf_workflow(args))

    elif cmd == 'parchg':
        _finish(_mod('esc').run_parchg_workflow(args))

    elif cmd in ['f-band', 'fband', 'forbidden_band']:
        _finish(_mod('esc').run_fband_workflow(args))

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
    except EOFError:
        print("\n[!] 非交互环境下输入不足（EOF），已中止。请先准备好输入文件或使用带参数的调用。",
              file=sys.stderr)
        raise SystemExit(1)
    except ImportError as exc:
        print(f"[-] 缺少依赖或模块，当前命令无法执行: {exc}", file=sys.stderr)
        raise SystemExit(1)
    except SystemExit as exc:
        # 库模块抛出的 VaspflowError（SystemExit 子类）携带可读消息，统一打印；
        # 普通 sys.exit(code) 保持原退出码与静默行为。
        msg = getattr(exc, "message", "")
        if msg:
            print(f"[-] {msg}", file=sys.stderr)
        raise
