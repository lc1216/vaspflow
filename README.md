# VASP 6.6.0 GPU 编译与 VASPFLOW 自动化框架工程架构文档



本指南记录了在 Linux 超算集群（测试环境：Rocky Linux 9.7 + NVIDIA HPC SDK 26.1）上，使用 **NVIDIA nvfortran 编译器** 与 **Intel MKL 2025.3 高性能数学库** 混合编译 VASP 6.6.0 GPU 加速版本的标准完整流程，以及上层高通量自动化模拟中枢 **VASPFLOW** 的三层解耦工程架构规范与模块依赖链。

> ⚠️ **核心前置警告：**
> 编译和安装 VASP 时，**绝对不要在 conda 虚拟环境下进行**。Conda 环境内部自带的老旧动态链接库极其容易劫持系统全局的环境变量，从而引发各种诡异的编译和链接大熔断。在开始前，请务必执行 `conda deactivate` 退出所有虚拟环境。
> 
> 

---

## 一、 编译环境检查

在正式编译前，请依次在终端执行以下指令，核对系统底层的硬件驱动、编译器版本以及数学库路径：

```bash
# 1. 检查显卡硬件及驱动版本（确认支持的最高 CUDA 版本）
nvidia-smi

# 2. 检查 CUDA 编译器版本
nvcc --version

# 3. 检查系统自带的 GNU 编译器版本
gfortran --version

# 4. 检查 Intel OneAPI 编译器套件（若有）
ifx --version
mpiifx -v

# 5. 检查 NVIDIA HPC SDK 核心编译器（本次 GPU 编译的主力）
nvfortran --version

# 6. 检查 Intel MKL 环境变量及 FFTW 所在位置
echo $MKLROOT

```

---

## 二、 配置文件 `makefile.include` 魔改方案

本编译方案以官方自带的 **`arch/makefile.include.nvhpc_omp_acc`** 模板为纯正蓝本。为了实现极致性能并完美对齐本地硬件，对该文件进行了以下两个维度的核心修改：

### 1. 锁定 Blackwell 架构与本地 CUDA 版本

将目标显卡算力精准锁定为针对最新的 Blackwell 架构（如 RTX 5090），并对齐本地 SDK 独有的 CUDA 13.1 库：

```makefile
# 精准微调算力行
GPU = -gpu=cc100,cuda13.1

```

### 2. 接入 Intel MKL 2025.3 高性能数学库与 FFTW

剔除原模板中虚无的传统 `BLAS/LAPACK` 和自定义 `FFTW` 路径，强行重定向到本地最顶配的 Intel OneAPI 矩阵内核，以彻底粉碎 CPU 侧的数据搬运瓶颈：

```makefile
# 狸猫换太子：由 MKL 统一闭环接管代数与傅里叶变换
MKLROOT     = /opt/intel/oneapi/mkl/2025.3
BLAS        =
LAPACK      =
SCALAPACK   = -Mscalapack

LLIBS      += $(SCALAPACK) -L$(MKLROOT)/lib/intel64 -lmkl_intel_lp64 -lmkl_sequential -lmkl_core
FFTW_ROOT   = $(MKLROOT)
INCS       += -I$(MKLROOT)/include/fftw

```

---

## 三、 自动化编译与环境劫持流水线

由于 NVIDIA SDK 自带的 HPC-X 并行套件极易在非常规网络环境下引发重定向报错（错误 243），本方案直接**剥离其外壳**，强行绑定并激活其肚子里的**纯净版原生 OpenMPI 核心**。

请在 VASP 源码根目录下，直接依次运行以下组合拳指令：

```bash
# 1. 退出所有 conda 环境，并彻底铲除旧编译残余脏文件夹
conda deactivate
rm -rf build/ bin/
mkdir bin

# 2. 自动化修正配置文件中的 CUDA 依赖版本（确保为唯一的 13.1）
sed -i 's/cuda12.8/cuda13.1/g' makefile.include

# 3. 【核心通关秘籍】一键强行挂载纯净版 OpenMPI 运行时变量，防止编译器身份冒充
export NV_MPI_OMPI=/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/ompi
export PATH=$NV_MPI_OMPI/bin:$PATH
export LD_LIBRARY_PATH=$NV_MPI_OMPI/lib:$LD_LIBRARY_PATH
export OPAL_PREFIX=$NV_MPI_OMPI

# 4. 严格对齐官方最高依赖规范，加入 DEPS=1 防御参数，拉起 16 线程全并发编译
make DEPS=1 std gam ncl -j16

```

---

## 四、 验收与动态链接体检

编译完成后，三大核心 GPU 可执行文件会整整齐齐地分发至 `bin/` 目录下。

### 1. 检查可执行文件成品

```bash
[user@slurm1 vasp.6.6.0]$ ls -lh bin/
总用量 159M
-rwxr-xr-x. 1 user user 53M  7月  8 20:01 vasp_gam
-rwxr-xr-x. 1 user user 54M  7月  8 20:01 vasp_ncl
-rwxr-xr-x. 1 user user 54M  7月  8 20:01 vasp_std

```

### 2. 强迫症级动态链接核对（验证 GPU 与 MKL 是否真正双通）

执行以下 `ldd` 指令，体检报告中只要所有动态库路径清晰完整、未出现 `not found` 即可宣告全线大获全胜：

```bash
ldd bin/vasp_std | grep -E "libcuda|cublas|cusolver|cufft|mkl"

```

完美的通关指标参照：

* 矩阵运算、傅里叶变换路径全线咬合 Intel 旗舰库：`.../mkl/2025.3/lib/...`

* 显卡硬件物理卸载加速路径全线咬合 NVIDIA SDK 13.1 核心：`.../math_libs/13.1/lib64/...`


---

## 五、 永久运行环境配置 (可选)

为了在以后任意终端打开时都能直接盲敲并运行该 VASP 引擎，建议将以下配置追加至您的 `~/.bashrc` 中：

```bash
# VASP 6.6.0 GPU 运行时环境锁定
export NV_MPI_OMPI=/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/ompi
export PATH=$NV_MPI_OMPI/bin:/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin:$PATH
export LD_LIBRARY_PATH=$NV_MPI_OMPI/lib:/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/compilers/extras/qd/lib:/opt/intel/oneapi/mkl/2025.3/lib/intel64:$LD_LIBRARY_PATH
export OPAL_PREFIX=$NV_MPI_OMPI

```

---

## 六、 VASPFLOW 自动化工作流层级架构规范

为了支撑高通量、无人值守的复杂计算任务（包括缺陷筛选、退火动力学、神经网络力场采样、长程链式 NEB 早停以及成键轨道布居），我们在编译好的底层 VASP 引擎之上建立了纯 Python 实现的自动化中枢 **VASPFLOW**。

### 1. 软件工程骨架图

```text
vaspflow/
│
├── [Level 0: 物理基石与基础设施]
│   └── core.py                 # 全局原子物性底层：POSCAR解析、磁矩/+U配平、INCAR覆写引擎
│
├── [Level 1: CLI 入口与用户交互调度]
│   ├── vaspflow.py             # 终端命令行唯一主入口，负责参数解析与子系统调度分流
│   └── help.py                 # 动态格式化帮助字典，展示参数说明与命令清单
│
└── [Level 2: 专业领域业务计算层]
    ├── opt/                    # 静态结构弛豫模块包
    │   ├── __init__.py         # 模块门面导出
    │   ├── common.py           # 单点参数与 K 点生成共用底层
    │   ├── cell_opt.py         # ISIF=3 晶胞与原子全放开完全弛豫
    │   ├── geo_opt.py          # ISIF=2 固定晶胞参数微观结构优化
    │   └── defect_opt.py       # 基于 Spglib 空间群反演的点缺陷/掺杂阵列生成
    │
    ├── aimd/                   # 分子动力学与相空间采样模块包
    │   ├── __init__.py         # 动力学门面导出
    │   ├── aimd_core.py        # 常规 NVT 动力学与交互式原子手术切除
    │   ├── anneal.py           # 升温-熔融-退火双阶段守护流与轨迹无损拼接
    │   ├── gradient.py         # 阶梯式递进随机离子脱出采样
    │   └── dp_gen.py           # 神经网络力场 (NN/DP) 浓度×无序×温度高维采样矩阵
    │
    ├── neb/                    # 过渡态能带寻径与连续势垒模块包
    │   ├── __init__.py         # NEB 接口门面导出
    │   ├── neb1.py             # 初末态缺陷位点衍生与物理环境装配
    │   ├── neb2.py             # 跨周期 MIC 位移诊断 (diff) 与 linear/idpp 插值
    │   ├── neb3.py             # 过渡态链式无损续算镜像生成
    │   ├── auto_neb.py         # 端点优化-自动插值-寻径监听一键后台守护流水线
    │   └── multi_neb.py        # 多阶段 (A->B->C...) 链式跳转与能垒平稳早停守护流
    │
    ├── conv/                   # 收敛性监测与动态轨迹探针模块包
    │   ├── __init__.py         # 探针接口门面导出
    │   ├── energy.py           # 实时流式解析镜像真实离子步能量与收敛大表
    │   ├── force.py            # 原生解析各镜像最大受力与路径梯度下降
    │   └── traj.py             # 消除 3D 跨周期跳跃的真实路径轨迹熔炼
    │
    ├── esc/                    # 电子结构特性分析模块包
    │   ├── __init__.py         # 电子结构分析门面导出
    │   ├── esc_core.py         # DOS / ELF / CDD / PARCHG / 纯自旋密度提取
    │   ├── bader.py            # 常规网格与全电子 VTST-Bader 高精电荷拆解
    │   └── cohp.py             # 定向化学键分析与 LOBSTER 输入全自动配置
    │
    ├── cont.py                 # 独立单体：无损接续计算（提取CONTCAR、波函数与电荷继承、网格锁定）
    ├── sym.py                  # 独立单体：晶体对称性、Wyckoff 占位表征与防 SCF 震荡造样
    └── voltage.py              # 独立单体：电池多相脱嵌相矩阵生成与理论开路电压大表计算

```

---

### 2. 三层架构的关联性与依赖流向

系统严格遵循**单向向下依赖**原则，禁止跨层反向调用与同层循环导入：

```text
┌─────────────────────────────────────────────────────────────┐
│                 Level 1: CLI 入口与交互调度层                │
│                     (vaspflow.py, help.py)                  │
└──────────────────────────────┬──────────────────────────────┘
                               │ 单向向下调度指令与参数
┌──────────────────────────────▼──────────────────────────────┐
│                 Level 2: 领域业务计算与守护层                │
│    (opt/, aimd/, neb/, conv/, esc/, cont.py, sym.py, volt)  │
└──────────────────────────────┬──────────────────────────────┘
                               │ 单向向下调用物理核心与文件操作函数
┌──────────────────────────────▼──────────────────────────────┐
│                 Level 0: 物理基石与基础设施层                │
│                           (core.py)                         │
└─────────────────────────────────────────────────────────────┘

```

#### 关联性详解

1. **调度关联（Level 1 ➡️ Level 2）**：
`vaspflow.py` 作为轻量级调度器，仅负责接收 CLI 命令并路由到对应的 Level 2 子模块接口。它不处理任何具体的物理计算逻辑，确保主程序极其扁平、清晰且易于扩展。
2. **底层支撑关联（Level 2 ➡️ Level 0）**：
所有的 Level 2 业务模块（如 `opt/`、`aimd/`、`neb/` 等）在构建输入文件时，均依赖 `core.py` 提供的物性与文件引擎。

---

### 3. 每个文件置于特定层级的设计原因

#### Level 0: 物理基石层

* **`core.py` 为什么必须置于最底层根目录？**
* **杜绝循环引用（Circular Imports）**：`core.py` 包含了三大全局通用能力：
1. **结构反演**：`parse_poscar` 提取元素与原子数，识别过渡金属与绝缘体/导体属性。
2. **物理赋权**：`setup_magmom_and_u` 与 `TM_DATA` 字典，负责在开启自旋时自动计算每个元素的初态磁矩（`MAGMOM`）并配置对应的 Hubbard $U$ 参数（`LDAU` 数组）。
3. **非破坏性注入引擎**：`smart_modify_incar` 保留母版 `INCAR` 的所有泛函、基组、`ALGO` 与收敛标准，仅修改或注释特定的控制标签。


* **全局横向调用**：`opt/`、`aimd/`、`neb/`、`esc/`、`cont.py`、`sym.py` 和 `voltage.py` 都需要使用这些底层方法。若将 `core.py` 塞入 `opt/` 等某个子业务包中，其他子包就会出现跨包逆向引用（例如 `from opt.core import ...`），彻底破坏软件边界。因此必须驻留在根目录作为公共 Level 0 基础设施。



#### Level 1: 入口与交互层

* **`vaspflow.py` 为什么必须保持纯粹的命令路由？**
* 命令行入口只做参数切分和异常兜底。复杂的具体计算业务（如接续计算 `cont`）全部解耦至独立文件（如 `cont.py`），主脚本只保留干净的分发逻辑，杜绝入口文件代码膨胀。


* **`help.py` 为什么作为独立字典存在？**
* 将长篇帮助文本与参数说明从主入口中剥离，使得核心执行链路不被静态文档干扰，修改使用手册时也不会影响路由逻辑。



#### Level 2: 领域业务计算与守护层

* **`opt/` 目录为什么细分为 `cell_opt.py` 与 `geo_opt.py`？**
* **物理逻辑差异**：全胞变胞完全优化（`ISIF=3`，晶胞尺寸、形状与原子坐标全放开）与固定单胞优化（`ISIF=2`，仅弛豫原子内部位置）在算法收敛倾向、离子步上限（NSW）、应力容忍度上有本质区别。
* **参数继承隔离**：`geo_opt.py` 往往作为静态分析或动力学的前置精细化收敛步，通过拆分为独立文件，避免了在一个臃肿的脚本中使用层层条件分支带来的维护风险。
* **高通量缺陷解耦**：`defect_opt.py` 负责基于空间群等价位点的全自动缺陷/掺杂衍生，三者收敛在 `opt/` 统一入口下，形成结构优化任务的完整闭环。


* **`aimd/` 目录为什么聚拢所有动力学采样功能？**
* 分子动力学任务核心在于 **NVT 系综控制、控温算法矩阵（Andersen / Nosé-Hoover / Langevin）以及时间步长（POTIM）折算**。
* `aimd_core.py`（单点剥离动力学）、`anneal.py`（自动化双阶段退火淬火守护流）、`gradient.py`（递进梯度脱出）以及 `dp_gen.py`（深度学习势函数高维网格采样）共享同一套动力学配置规范。将它们聚拢为包，能够确保所有任务严格继承母版的电子结构标签，而仅对动力学标签实施覆盖。


* **`neb/` 与 `conv/` 为什么拆分为两个平级协作包？**
* **写任务与读状态的分离（Command-Query Separation）**：
* `neb/` 专职负责**任务的构建与派发**（初末态构建 `neb1.py`、跨周期差分插值 `neb2.py`、续算准备 `neb3.py` 以及多阶段连续跳转 `multi_neb.py`）。
* `conv/` 则作为无副作用的**只读监测探针**（流式解析能垒 `energy.py`、受力下降矩阵 `force.py` 以及轨迹熔炼 `traj.py`）。


* **自由组合与早停闭环**：`neb/multi_neb.py` 的后台守护进程可以在轮询中直接调用 `conv` 探针来获取当前能垒极差；当检测到连续 10 步能量极差波动 $< 0.002\text{ eV}$ 时触发自动早停并进入下一段反应。同时，用户在终端也可以随时单独运行 `python vaspflow.py neb_energy` 调出监控大表，互不干扰。


* **`esc/` 目录为什么将 `cohp.py` 独立出来？**
* 常规静态分析（DOS、ELF、差分电荷密度、Bader）仅需 VASP 原生输出；而 COHP 分析深度依赖第三方后处理工具 LOBSTER。
* `cohp.py` 拥有独立的成键几何拓扑搜索逻辑（支持点对点精确指定、单中心配体半径搜索、类中心全配体批量锁定）以及 `lobsterin` 控制文件生成器。将其独立解耦后，修改成键搜索算法不会影响常规的电子态密度与能带计算。


* **`cont.py`、`sym.py`、`voltage.py` 为什么保留在根目录作为单体模块？**
* **功能自洽的专用工具**：
* `cont.py` 专职负责无损接续与网格锁定；
* `sym.py` 专用于晶体对称性、Wyckoff 位点解析与电荷混合抑制（AMIX/BMIX）造样；
* `voltage.py` 专用于电池电化学脱嵌平台与吉布斯自由能（开路电压）大表求解。


* 它们各自构成了单一且完整的高层业务流，逻辑高度闭环，无需进一步拆解为子文件夹，作为根目录模块挂载能够保持扁平的导入结构，便于命令行直接调用。