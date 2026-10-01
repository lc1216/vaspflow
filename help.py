# -*- coding: utf-8 -*-

def show_help():
    help_text = """
********************************************************************************************************
██╗   ██╗ █████╗ ███████╗██████╗ ███████╗██╗      ██████╗ ██╗    ██╗   v.2026.09.09
██║   ██║██╔══██╗██╔════╝██╔══██╗██╔════╝██║     ██╔═══██╗██║    ██║   Copyright (c) 2026 University of
██║   ██║███████║███████╗██████╔╝█████╗  ██║     ██║   ██║██║ █╗ ██║   VASPFLOW Developer Team
╚██╗ ██╔╝██╔══██║╚════██║██╔═══╝ ██╔══╝  ██║     ██╔═══██║██║███╗██║
 ╚████╔╝ ██║  ██║███████║██║     ██║     ███████╗╚██████╔╝╚███╔███╔╝   
  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚═╝     ╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝    
********************************************************************************************************
使用主入口命令: python ~/vasp/vaspflow/vaspflow.py  [可选参数] [--no-submit]

【💡 全局调度开关 - DRY-RUN 演练模式】
 - 任意命令后添加 --no-submit: 全流程 100% 完整生成输入文件、POSCAR造样、继承参数与配置环境，但拦截向 Slurm 派发 sbatch，方便快速检查与调试

【🖥️ SCRIPT 模块 - 集群硬件透视与 Slurm 提交脚本智能生成】
 - python vaspflow.py cpu                      : 🚀 生成 CPU 版 VASP 计算脚本 (自动扫描节点 CPU/GPU 配置与负载，默认调用一半物理核心发挥超线程最佳性能)
 - python vaspflow.py sol                      : 🚀 生成 VASPsol 溶剂化计算脚本 (AMD AVX2/512 内核优化，MPIRUN 并行启动)
 - python vaspflow.py gpu                      : 🚀 生成 GPU 版 VASP 计算脚本 (自动匹配显卡拓扑，支持交互选择 GPU 卡数与 OpenMP CPU 核心配比)
 - python vaspflow.py vtst                     : 🚀 生成 VTST NEB 过渡态计算脚本 (自动对齐 IMAGES 整除检查与 OneAPI 栈空间优化)
 - python vaspflow.py w90                      : 🚀 生成 Wannier90 辅助计算脚本 (自动配置动态链接库与 .win 文件检测)

【⚙ OPT 模块 - 结构优化与拓扑缺陷工作流】(模块化解耦架构: cell_opt / geo_opt / defect_opt / surf_opt)
 - python vaspflow.py cell [文件夹名]          : 全胞变胞完全优化 (ISIF=3，晶胞与原子全放开弛豫；支持原位或独立专属区)
 - python vaspflow.py geo [文件夹名]           : 固定单胞几何优化 (ISIF=2，固定晶格参数与体积，仅优化原子内部坐标)
 - python vaspflow.py surf [文件夹名]          : 🚀 表面平板模型定向固定与弛豫 (自动检测真空层指向轴，支持厚度区间选择性固定，自适应对齐自旋与 Hubbard U，默认目录 surf)
 - python vaspflow.py cont [文件夹名]          : 无损接续计算 (提取 CONTCAR 转化为 POSCAR，继承 WAVECAR/CHGCAR 并配置 ISTART/ICHARG)
 - python vaspflow.py defect [文件夹名]        : 🚀 缺陷/掺杂与梯度剥离高通量引擎 (支持 Spglib 空间群位点反演、链式梯度与可复现随机 Seed 剥离，全量深度继承母版 INCAR/U/混合参数并按 del 升序自动提交)
 - python vaspflow.py sym [文件夹名]           : 🚀 晶体对称性与 Wyckoff 位点深度解析 (读取 POSCAR 流式反演点阵空间群及原子点群；支持防 SCF 震荡的不等价点位定向造样，子目录默认收纳至 ./sym/ 或指定文件夹名)

【🔥 MD 模块 - 分子动力学与热力学退火】(母版 INCAR 泛函/自洽参数无损继承，严格控制 NVT 动力学参数)
 - python vaspflow.py aimd [文件夹名]          : 常规定温动力学控制台 (支持交互式精准切除原子，自动重置对齐自旋 MAGMOM，配置 NVT 系综与时间步长)
 - python vaspflow.py arrhenius [文件夹名]     : 🚀 阿伦尼乌斯公式 (Arrhenius) 离子扩散激活能流水线 (第一阶段自动随机造样并弛豫 opt/，后台守护监听收敛后，全自动生成多温区工作区并批量下发 AIMD)
 - python vaspflow.py aimd gradient [目录名]   : 可复现随机接续梯度脱出高通量中心 (指定元素、步长与 Seed 严格递进缺损，继承母版 INCAR，统一下发动力学参数)
 - python vaspflow.py aimd dp [目录名]         : 🚀 神经网络力场 (NN/DP) 高通量造样矩阵 (多浓度 × 各浓度多组独立无序 × 多温区笛卡尔积采样，目录格式为 浓度_无序_温度)
 - python vaspflow.py anneal [文件夹名]        : 升温熔融-降温退火全自动控温流水线 (后台静默双阶段自动衔接，生成连续 XDATCAR_anneal 与 AIMD_THERMO.dat)
 
【🔋 VOLT 模块 - 开路电压与晶格形变后处理分析】(深度联动 defect 梯度优化结果)
 - python vaspflow.py volt [目录名, 默认defect]: 🚀 脱嵌理论电压台阶与晶格演化求解 (自动比对母相与子相 CONTCAR/OUTCAR，自适应跳过未收敛子目录，输出晶格形变大表 LATTICE_PARAMETERS.dat 与理论开路电压曲线 VOLTAGE_PROFILE.dat)

【🧭 NEB 模块 - 过渡态橡皮筋能带寻径】
 - python vaspflow.py neb                      : NEB 全自动流水线 (串联 neb1 与 neb2，支持 linear/idpp 插值自选，后台静默守护，收敛后导出报告及轨迹)
 - python vaspflow.py neb multi                : 🚀 多段连续跃迁 NEB 流水线 (A->B->C... 多位点解耦，链式串联多段计算，连续 10 步能垒波动 < 0.002 eV 自动早停，合成全景轨迹 POSCAR_traj_all 与 MULTI_NEB_REPORT.txt)
 - python vaspflow.py neb1                     : 智能缺陷初末态切片衍生 (单步交互缺陷位点剥离)
 - python vaspflow.py neb2 [文件夹名]           : 跨周期智能路径插值与算力对齐 (支持 diff 位点拓扑诊断，自由选择 Linear 或 IDPP 插值方案)
 - python vaspflow.py neb3                     : 过渡态链式无损续算空间构建

【📊 CONV 模块 - 多维数据矩阵监控中心】
 - python vaspflow.py neb_energy [n]           : 势垒收敛大表与滚动统计面板 (自适应扫描输出日志，流式提取离子步能量，可选滑动步长 n，默认 15)
 - python vaspflow.py neb_force [f_tol]        : 原生解析各镜像 OUTCAR 受力收敛 (提取每个 image 最大残余力及全路径梯度下降大表)
 - python vaspflow.py neb_traj                 : 真实优化路径轨迹无损熔炼 (消除 3D 周期性跳转，生成连续动画结构 POSCAR_traj)

【🔬 ESC 模块 - 电子结构特性分析】(原位反演继承母版 INCAR 的 ALGO 设置，彻底封杀电荷震荡与发散风险)
 - python vaspflow.py bader [文件夹名]         : 自动化网格常规 Bader 电荷布居拓扑空间拆解
 - python vaspflow.py bader_vtst [文件夹名]    : 全电子 VTST-Bader 高精电荷拆解 (自动识别/部署/提交 LAECHG 静态作业，实时监听并联动 chgsum.pl 求解)
 - python vaspflow.py elf [文件夹名]           : 建立电子定位函数静态分析子目录 (LELF=.TRUE. 静态计算环境一键切换并自动提交 sbatch)
 - python vaspflow.py dos [文件夹名]           : 态密度高密网格分析执行环境 (LORBIT=11 高阶投影、NEDOS 采样对齐、KPATH 自动重构并自动提交 sbatch)
 - python vaspflow.py dos_90 [文件夹名]        : 🚀 Wannier90 辅助态密度前处理 (LWANNIER90=.TRUE. 接口激活)
 - python vaspflow.py cohp [文件夹名]          : 🚀 晶体轨道哈密顿布居分析 (支持单一参数代码控制 COHP/COOP/COBI 曲线开关，自动生成 Origin 绘图大表 COHP_PLOT_DATA.dat，VASP 算完后自动级联拉起 LOBSTER)
 - python vaspflow.py wf [文件夹名]            : 🚀 表面静电势与功函数计算 (自动锁定真空层轴并开启 LVHAR/LVTOT 与 IDIPOL 偶极修正，默认目录 wf)
 - python vaspflow.py chgspin                 : 流式扫描精细剥离 CHGCAR (无损快速提取三维自旋密度区块并自动导出纯自旋分区 CHGCARspin 文件)
 - python vaspflow.py mag [文件夹名]           : 磁矩三维空间矢量造样与演化追踪 (全量捕获自洽前后磁矩分量，自动导出 VESTA/MCIF 矢量图件)
 - python vaspflow.py parchg <t|u|d> <vbm|cbm> : 解析 EIGENVAL 局部波函数精细造样 (智能能级切分，提取 VBM/CBM 轨道并自动提交 sbatch)
 - python vaspflow.py parchg batch             : 全自动批量并发计算 6 个轨道 (t/u/d x vbm/cbm)，后台独立静默守护，极速归档 PARCHG_all_orbitals.tar.gz
 - python vaspflow.py f-band [文件夹名]        : 🚀 全自旋真禁带边缘电子态并发流水线 (引入 SIGMA 展宽判定双自旋共同禁带，提取各禁带左右边缘 4 通道电子密度，自动提交并守护打包)
 - python vaspflow.py cdd [文件夹名]           : 差分电荷密度高精度静态分析区构筑 (VASPKIT 自动重构匹配 POTCAR/KPOINTS，锁定格点并自动提交 sbatch)
 - python vaspflow.py cfs                      : 🚀 晶体场分裂能定量计算 (按元素建立独立归档仓库，批量提取 5 个 d 轨道并导出 TOTAL 与 SPIN 两份报告)
 - python vaspflow.py pbc                      : 🚀 配体 p-带中心与阴离子活性分析 (交互自选配体元素与近费米面前线窗口 ΔE，导出 TOTAL 与 ORBITAL 报告)
 - python vaspflow.py dbc                      : 🚀 金属 d-带中心与前线活性分析 (自动提取 5 个 d 轨道，计算总 d、eg、t2g 中心及费米面近邻占据量)
 - python vaspflow.py rsh                      : 🚀 LOBSTER 实空间哈密顿矩阵解析 (提取 t_dp/t_dd 轨间跳跃积分，解耦 sigma/pi 成键并模拟电子转移特征时间 tau)
 - python vaspflow.py bca                      : 🚀 能带中心耦合分析 (Band Coupling Analysis)
 
 【🎵 FREQ 模块 - 振动频率与吉布斯自由能分析】
 - python vaspflow.py freq [文件夹名]          : 🚀 振动频率计算自动化环境组装 (自适应识别孤立分子 vs 表面吸附；表面模型自动定位吸附质，支持完全固定基底或放开表层成键原子)

【帮助系统】
 - python vaspflow.py help / -h                : 唤醒此说明菜单
********************************************************************************************************
    """
    print(help_text)