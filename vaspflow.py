# -*- coding: utf-8 -*-
import sys

# 🎬 导入流式控制核心子业务模块
try:
    import opt
    import neb
    import conv
    import esc
    import help_mod
except ImportError as e:
    print(f"[-] VASPFLOW 核心初始化失败: 缺失必要的子模块变体 ({e})")
    print("    👉 请检查 ~/vasp/vaspflow/ 路径下的脚本是否完整。")
    sys.exit(1)

def main():
    # 🛡️ 缺省防线：如果未键入任何有效动作，直接拉起全景帮助菜单
    if len(sys.argv) < 2: 
        help_mod.show_help()
        sys.exit(0)
        
    # 🛰️ 解耦中央指令与外挂流式参数
    cmd = sys.argv[1].lower()
    args = sys.argv[2:]
    
    # =====================================================================
    # 🎛️ 中央动态多路调度总线
    # =====================================================================
    if cmd in ['help', '-h', '--help']:
        help_mod.show_help()
        
    elif cmd in ['cell', 'i']:
        opt.run_cell_workflow()
        
    elif cmd == 'geo':
        opt.run_geo_workflow()
        
    elif cmd == 'sym':
        # 🏛️ 空间群占位与多元素智能化缺陷/掺杂造样流
        import sym
        sym.run_sym_workflow(args)
        
    elif cmd == 'neb1':
        neb.run_neb1_workflow(args)
        
    elif cmd == 'neb2':
        neb.run_neb2_workflow(args)
        
    elif cmd in ['conv', 'conv_neb']:    
        # 👑 核心修复锁死点：强制携带外部 args 参数下发！
        # 完美支持 "conv neb_energy" 与 "conv neb_traj" 穿透式状态机辨识
        conv.run_conv_neb_workflow(args)
        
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
        
    elif cmd == 'parchg':
        if len(args) < 2:
            print("[-] VASPFLOW 错误: PARCHG 局部波函数分量提取参数不完整！")
            sys.exit(1)
        esc.run_post_workflow(cmd, args)
        
    else: 
        print(f"[-] VASPFLOW 路由错误: 未能识别的计算行为指令 '{cmd}'！")
        help_mod.show_help()
        sys.exit(1)

if __name__ == "__main__":
    main()