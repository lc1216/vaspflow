# -*- coding: utf-8 -*-

def show_help():
    help_text = """
********************************************************************************************************
██╗   ██╗ █████╗ ███████╗██████╗ ███████╗██╗      ██████╗ ██╗    ██╗   v.2026.06.30
██║   ██║██╔══██╗██╔════╝██╔══██╗██╔════╝██║     ██╔═══██╗██║    ██║   Copyright (c) 2026 University of
██║   ██║███████║███████╗██████╔╝█████╗  ██║     ██║   ██║██║ █╗ ██║   VASPFLOW Developer Team
╚██╗ ██╔╝██╔══██║╚════██║██╔═══╝ ██╔══╝  ██║     ██╔═══██║██║███╗██║
 ╚████╔╝ ██║  ██║███████║██║     ██║     ███████╗╚██████╔╝╚███╔███╔╝   
  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝    
********************************************************************************************************
使用主入口命令: python ~/vasp/vaspflow/vaspflow.py <提示词/命令> [可选参数]

【⚙ OPT 模块 - 结构优化与拓扑缺陷工作流】
 - python vaspflow.py cell [文件夹名]          : 全胞变胞晶格优化 (默认不带参数直接在当前 POSCAR 同级目录下原位熔炼生成；若指定文件夹名，则创建该隔离专属区执行。全自动控制 ALGO/NELM/NSW/EDIFF/EDIFFG/ISYM，内置 LREAL=Auto 缺省与 KPOINTS 穿透向导)
 - python vaspflow.py geo                      : 固定单胞几何优化校准 (1对1精准提取 CONTCAR 完美缝合母版高精三维 FFT 空间网格、LREAL与原子弛豫设置)
 - python vaspflow.py defect [文件夹名]        : 空间群引导高通量点缺陷/掺杂矩阵引擎 (支持 Spglib 空间群反演、单/多元素等效点位自动分拆。支持 [1] 极简位点空位(vac)/掺杂矩阵，或 [2] 指定元素链式次序继承性累加删除。默认释放至 defect/ 目录)
 - python vaspflow.py sym [POSCAR名]           : 晶体对称性与 Wyckoff 位点深度解析 (流式加载点阵质心，跨元素群拆解输出高精点群占位对称性大表，内置智能化缺陷/替换测试分发阀门)

【🧭 NEB 模块 - 过渡态橡皮筋能带寻径】
 - python vaspflow.py neb1                     : 智能缺陷初末态切片衍生 (缺陷位点交互式剥离筛选，自动原位流式解析同级母版 INCAR 以绝对继承/剥离自旋与 U 轨道状态)
 - python vaspflow.py neb2 [文件夹名]           : 跨周期智能路径插值与算力对齐 (支持 IDPP/Linear 插值、MIC 跨周期边界纠偏、超算核心数整除平齐对齐)
 - python vaspflow.py neb3                     : 过渡态链式无损续算空间构建 (全量自适应转化 CONTCAR 为新 POSCAR，支持交互式选择重组/剥离自旋、磁矩与 U 参数)

【📊 CONV 模块 - 多维数据矩阵监控中心】
 - python vaspflow.py conv neb_energy [n]      : 势垒收敛大表与滚动统计面板 (流式提取真离子步 TOTEN 能量，高精一阶导数拓扑诊断，可选统计步长 n 默认 15)
 - python vaspflow.py conv neb_traj            : 真实优化路径轨迹无损熔炼 (一键抽取全路径演化资产叠盘，引入 3D 坐标 Unwrapping 机制修复周期性跳转)
 - python vaspflow.py conv_neb                 : 传统能带多维度矩阵数据透视 (阶梯流式扫描各子目录 OSZICAR，横向平齐提取排布 F/E0/dE/mag 特性大表)

【🔬 ESC 模块 - 电子结构特性分析】(全子模块自动原位反演并无损继承母版 INCAR 的 ALGO 设置，彻底封杀电荷震荡与发散风险)
 - python vaspflow.py elf [文件夹名]           : 建立电子定位函数静态分析子目录 (LELF=.TRUE. 静态计算环境一键切换与原始精细网格互锁注入)
 - python vaspflow.py dos [文件夹名]           : 态密度高密网格分析执行环境 (LORBIT=11 高阶投影、NEDOS 采样对齐与 KPATH 自动重构映射)
 - python vaspflow.py cohp [文件夹名]          : 联动 LOBSTER 生成化学键晶体轨道布居分析 (智能化交互式自动构建基础对齐参数与匹配基组的 lobsterin)
 - python vaspflow.py chgspin                 : 流式扫描精细剥离 CHGCAR (无损快速提取三维自旋密度区块并自动导出纯自旋分区 CHGCARspin 文件)
 - python vaspflow.py mag [文件夹名]           : 磁矩三维空间矢量造样与演化追踪 (全量捕获自洽前后磁矩分量，自动封装并重定向至独立输出子目录)
 - python vaspflow.py parchg <t|u|d> <vbm|cbm> : 解析 EIGENVAL 局部波函数精细造样 (智能能级切分，提取 VBM/CBM 轨道并精确生成部分电荷密度)
 - python vaspflow.py cdd [文件夹名]           : 差分电荷密度高精度静态分析区构筑 (VASPKIT 自动重构匹配 POTCAR/KPOINTS，三维 FFT 格点完全锁定防线)

【帮助系统】
 - python vaspflow.py help / -h                : 唤醒此说明菜单
********************************************************************************************************
    """
    print(help_text)