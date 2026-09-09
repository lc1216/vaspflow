# -*- coding: utf-8 -*-

def show_help():
    help_text = """
********************************************************************************************************
██╗   ██╗ █████╗ ███████╗██████╗ ███████╗██╗      ██████╗ ██╗    ██╗   v.2026.09.08
██║   ██║██╔══██╗██╔════╝██╔══██╗██╔════╝██║     ██╔═══██╗██║    ██║   Copyright (c) 2026 University of
██║   ██║███████║███████╗██████╔╝█████╗  ██║     ██║   ██║██║ █╗ ██║   VASPFLOW Developer Team
╚██╗ ██╔╝██╔══██║╚════██║██╔═══╝ ██╔══╝  ██║     ██╔═══██║██║███╗██║
 ╚████╔╝ ██║  ██║███████║██║     ██║     ███████╗╚██████╔╝╚███╔███╔╝   
  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝    
********************************************************************************************************
使用主入口命令: python ~/vasp/vaspflow/vaspflow.py <提示词/命令> [可选参数]

【⚙ OPT 模块 - 结构优化与拓扑缺陷工作流】
 - python vaspflow.py cell [文件夹名]          : 全胞变胞晶格优化 (在当前 POSCAR 同级目录下生成；若指定文件夹名，则创建该隔离专属区执行。)
 - python vaspflow.py geo                      : 固定单胞几何优化校准 (ISIF=2)
 - python vaspflow.py cont [文件夹名]          : 无损接续计算 (提取 CONTCAR 转化为 POSCAR，继承 WAVECAR/CHGCAR 并配置 ISTART/ICHARG)
 - python vaspflow.py defect [文件夹名]        : 空间群引导高通量点缺陷/掺杂矩阵引擎 (支持 Spglib 空间群反演、单/多元素等效点位自动分拆。)
 - python vaspflow.py sym [POSCAR名]           : 晶体对称性与 Wyckoff 位点深度解析 (流式加载点阵质心，跨元素群拆解输出高精点群占位对称性大表。)

【🔥 MD 模块 - 分子动力学与热力学退火】
 - python vaspflow.py aimd [文件夹名]          : 常规动力学运行控制台 (支持特定原子交互式剥离，严格继承母版电子结构，仅配置 NVT 控温与时间步长)
 - python vaspflow.py aimd gradient [目录名]   : 可复现随机接续梯度脱出高通量构建中心 (指定元素、步长与 Seed 严格递进缺损，继承母版 INCAR，统一下发动力学参数)
 - python vaspflow.py aimd dp [目录名]         : 🚀 神经网络力场专用 NVT 高通量多维造样矩阵 (支持多浓度比例 × 各浓度多组独立无序 × 多温区笛卡尔积采样，目录排布为 浓度_无序_温度)
 - python vaspflow.py anneal [文件夹名]        : 升温熔融-降温退火全自动控温流水线 (后台静默双阶段自动衔接，生成连续 XDATCAR_anneal 与 AIMD_THERMO.dat)
 
【🔋 VOLT 模块 - 开路电压与脱嵌平台分析】
 - python vaspflow.py voltage [文件夹名]       : 自动化生成脱嵌中间相矩阵 (支持 ISIF=2 固定单胞内部弛豫与 ISIF=3 变胞优化)
 - python vaspflow.py voltage calc [文件夹名]  : 自动流式提取各中间态 TOTEN 能量，求解相邻台阶与全脱嵌理论开路电压大表

【🧭 NEB 模块 - 过渡态橡皮筋能带寻径】
 - python vaspflow.py neb                      : NEB 全自动一键流水线 (串联 neb1 与 neb2，后台静默守护，收敛后自动在同级生成 NEB_REPORT.txt 及 POSCAR_traj)
 - python vaspflow.py neb multi                : 🚀 多段长程连续跃迁 NEB 流水线 (输入 A B C... 位点，自动解耦优化各端点，链式串联多段计算，支持连续 10 步能垒 < 0.002 eV 自动早停，合成全景轨迹 POSCAR_traj_all 与 MULTI_NEB_REPORT.txt)
 - python vaspflow.py neb1                     : 智能缺陷初末态切片衍生 (单步交互缺陷位点剥离)
 - python vaspflow.py neb2 [文件夹名]           : 跨周期智能路径插值与算力对齐 (单步路径生成，支持 diff 位点诊断与 linear/idpp 方案自选)
 - python vaspflow.py neb3                     : 过渡态链式无损续算空间构建

【📊 CONV 模块 - 多维数据矩阵监控中心】
 - python vaspflow.py neb_energy [n]           : 势垒收敛大表与滚动统计面板 (自适应扫描子节点 stdout/vasp.log，流式提取真离子步能量，可选滑动步长 n，默认 15)
 - python vaspflow.py neb_force [f_tol]        : 原生解析各镜像 OUTCAR 受力收敛 (提取每个 image 最大残余力及全路径梯度下降大表)
 - python vaspflow.py neb_traj                 : 真实优化路径轨迹无损熔炼 (首尾读取 POSCAR，中间镜像读取 CONTCAR，消除 3D 周期性跳转并生成 POSCAR_traj)

【🔬 ESC 模块 - 电子结构特性分析】(全子模块自动原位反演并无损继承母版 INCAR 的 ALGO 设置，彻底封杀电荷震荡与发散风险)
 - python vaspflow.py bader [文件夹名]         : 自动化网格常规 Bader 电荷布居拓扑空间拆解
 - python vaspflow.py bader_vtst [文件夹名]    : 全电子 VTST-Bader 高精电荷拆解 (自动识别/部署/提交 LAECHG 静态作业，实时监听并联动 chgsum.pl 与 -ref 求解)
 - python vaspflow.py elf [文件夹名]           : 建立电子定位函数静态分析子目录 (LELF=.TRUE. 静态计算环境一键切换并自动提交 sbatch)
 - python vaspflow.py dos [文件夹名]           : 态密度高密网格分析执行环境 (LORBIT=11 高阶投影、NEDOS 采样对齐、KPATH 自动重构并自动提交 sbatch)
 - python vaspflow.py cohp [文件夹名]          : 联动 LOBSTER 生成化学键晶体轨道布居分析 (智能化交互式自动构建基础对齐参数与匹配基组的 lobsterin)
 - python vaspflow.py chgspin                 : 流式扫描精细剥离 CHGCAR (无损快速提取三维自旋密度区块并自动导出纯自旋分区 CHGCARspin 文件)
 - python vaspflow.py mag [文件夹名]           : 磁矩三维空间矢量造样与演化追踪 (全量捕获自洽前后磁矩分量，自动封装并重定向至独立输出子目录)
 - python vaspflow.py parchg <t|u|d> <vbm|cbm> : 解析 EIGENVAL 局部波函数精细造样 (智能能级切分，提取 VBM/CBM 轨道并自动提交 sbatch)
 - python vaspflow.py parchg batch             : 全自动批量并发计算 6 个轨道 (t/u/d x vbm/cbm)，后台独立静默守护，完结后调用系统原生管道极速归档 PARCHG_all_orbitals.tar.gz
 - python vaspflow.py cdd [文件夹名]           : 差分电荷密度高精度静态分析区构筑 (VASPKIT 自动重构匹配 POTCAR/KPOINTS，锁定格点并自动提交 sbatch)

【帮助系统】
 - python vaspflow.py help / -h                : 唤醒此说明菜单
********************************************************************************************************
    """
    print(help_text)