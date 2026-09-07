# -*- coding: utf-8 -*-
import sys

try:
    import opt
    import neb
    import conv
    import esc
    import help_mod
    import cont
    import voltage
except ImportError as e:
    print(f"[-] VASPFLOW 核心初始化失败: 缺失必要的子模块变体 ({e})")
    sys.exit(1)

def main():
    if len(sys.argv) < 2: 
        help_mod.show_help()
        sys.exit(0)
        
    cmd = sys.argv[1].lower()
    args = sys.argv[2:]
    
    if cmd in ['help', '-h', '--help']:
        help_mod.show_help()
    elif cmd in ['cell', 'i']:
        opt.run_cell_workflow(args)
    elif cmd == 'geo':
        opt.run_geo_workflow()
    elif cmd in ['cont', 'restart']:
        cont.run_cont_workflow(args)
    elif cmd == 'defect':
        opt.run_defect_workflow(args)
    elif cmd == 'sym':
        import sym
        sym.run_sym_workflow(args)

    elif cmd in ['voltage', 'volt']:
        if len(args) > 0 and args[0].lower() == 'calc':
            voltage.run_voltage_calc(args[1:])
        else:
            prep_args = args[1:] if (len(args) > 0 and args[0].lower() == 'prep') else args
            voltage.run_voltage_prep(prep_args)

    elif cmd == 'neb1':
        neb.run_neb1_workflow(args)
    elif cmd == 'neb2':
        neb.run_neb2_workflow(args)
    elif cmd == 'neb3':
        neb.run_neb3_workflow(args)
    elif cmd == 'aimd':
        import aimd
        aimd.run_aimd_workflow(args)
    elif cmd in ['conv', 'conv_neb']:
        conv.run_conv_neb_workflow(args)
    elif cmd == 'chgspin':
        esc.run_chgspin()
    elif cmd == 'mag':
        esc.run_mag_workflow(args)
    elif cmd == 'bader':
        esc.run_bader_workflow(args)
    elif cmd == 'bader_vtst':
        esc.run_bader_vtst_workflow(args)
    elif cmd == 'cdd':
        esc.run_cdd_workflow(args)
    elif cmd in ['elf', 'dos']:
        esc.run_post_workflow(cmd, args)
    elif cmd == 'cohp':
        esc.run_cohp_workflow(args)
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
        help_mod.show_help()
        sys.exit(1)

if __name__ == "__main__":
    main()