# VASP 6.6.0 GPU 编译与 VASPFLOW 自动化框架工程架构文档

本指南记录了在 Linux 超算集群（测试环境：Rocky Linux 9.7 + NVIDIA HPC SDK 26.1）上，使用 **NVIDIA nvfortran 编译器** 与 **Intel MKL 2025.3 高性能数学库** 混合编译 VASP 6.6.0 GPU 加速版本的标准完整流程，以及上层高通量自动化模拟中枢 **VASPFLOW** 的工程架构规范与数学物理描述符体系。

> ⚠️ **核心前置警告：**
> 编译和安装 VASP 时，**绝对不要在 conda 虚拟环境下进行**。Conda 环境自带的动态链接库容易引发符号劫持与编译中断。在开始前，请务必执行 `conda deactivate` 退出所有虚拟环境。

```

---

## 一、 编译环境检查

在正式编译前，依次核对系统底层的硬件驱动、编译器版本以及数学库路径：

```bash
# 1. 检查显卡硬件及驱动版本
nvidia-smi

# 2. 检查 CUDA 编译器版本
nvcc --version

# 3. 检查系统 GNU 编译器版本
gfortran --version

# 4. 检查 Intel OneAPI 编译器套件
ifx --version
mpiifx -v

# 5. 检查 NVIDIA HPC SDK 核心编译器
nvfortran --version

# 6. 检查 Intel MKL 环境变量
echo $MKLROOT

```

---

## 二、 配置文件 `makefile.include` 配置

本方案以官方 `arch/makefile.include.nvhpc_omp_acc` 为蓝本，针对硬件平台进行定制化配置：

### 1. 锁定架构算力与 CUDA 版本

```makefile
GPU = -gpu=cc100,cuda13.1

```

### 2. 接入 Intel MKL 2025.3 高性能数学库与 FFTW

```makefile
MKLROOT     = /opt/intel/oneapi/mkl/2025.3
BLAS        =
LAPACK      =
SCALAPACK   = -Mscalapack

LLIBS      += \((SCALAPACK) -L\)(MKLROOT)/lib/intel64 -lmkl_intel_lp64 -lmkl_sequential -lmkl_core
FFTW_ROOT   = $(MKLROOT)
INCS       += -I$(MKLROOT)/include/fftw

```

---

## 三、 自动化编译流水线

```bash
# 1. 退出环境并清理目录
conda deactivate
rm -rf build/ bin/
mkdir bin

# 2. 统一依赖版本
sed -i 's/cuda12.8/cuda13.1/g' makefile.include

# 3. 配置 OpenMPI 运行时变量
export NV_MPI_OMPI=/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/ompi
export PATH=\(NV_MPI_OMPI/bin:\)PATH
export LD_LIBRARY_PATH=\(NV_MPI_OMPI/lib:\)LD_LIBRARY_PATH
export OPAL_PREFIX=$NV_MPI_OMPI

# 4. 多线程并行编译
make DEPS=1 std gam ncl -j16

```

---

## 四、 编译验收与动态链接检查

检查生成的二进制文件及库依赖链接状态：

```bash
ls -lh bin/
ldd bin/vasp_std | grep -E "libcuda|cublas|cusolver|cufft|mkl"

```

---

## 五、 环境变量持久化配置

将运行环境参数添加至 `~/.bashrc`：

```bash
export NV_MPI_OMPI=/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/comm_libs/13.1/hpcx/hpcx-2.25.1/ompi
export PATH=\(NV_MPI_OMPI/bin:/home/user/conda3/vasp6.6.0/vasp.6.6.0/bin:\)PATH
export LD_LIBRARY_PATH=\(NV_MPI_OMPI/lib:/opt/nvidia/hpc_sdk/Linux_x86_64/26.1/compilers/extras/qd/lib:/opt/intel/oneapi/mkl/2025.3/lib/intel64:\)LD_LIBRARY_PATH
export OPAL_PREFIX=$NV_MPI_OMPI

```

---

## 六、 VASPFLOW 自动化工作流架构规范

```text
vaspflow/
│
├── [Level 0: 基础设施层]
│   └── core.py                 # POSCAR解析、初态磁矩配置、DFT+U数组注入、INCAR非破坏性覆写
│
├── [Level 1: CLI 入口层]
│   ├── vaspflow.py             # 统一命令行调度中枢与子系统路由
│   └── help.py                 # 命令字典与动态帮助系统
│
└── [Level 2: 领域计算与高阶分析层]
    ├── opt/                    # 结构优化 (ISIF=3 完全变胞 / ISIF=2 固胞优化 / 缺陷阵列生成)
    ├── aimd/                   # 动力学采样 (NVT 熔融退火守护 / 梯度脱出 / DP-GEN 力场构造)
    ├── neb/                    # 过渡态寻径 (MIC 差分插值 / 链式续算 / 多阶段连续早停)
    ├── conv/                   # 收敛性监测 (能量大表 / 梯度受力解析 / 无跳跃轨迹熔炼)
    ├── esc/                    # 电子结构分析引擎
    │   ├── cfs.py              # LOBSTER 在位哈密顿对角化消倾角晶体场 (10Dq/CFSE)
    │   ├── dbc.py              # 过渡金属 d-带中心与物理平谷动态子带划分
    │   ├── pbc.py              # 配体/聚阴离子 p-带中心与动态平谷自适应分析
    │   ├── bca.py              # 过渡金属 d - 配体 p 动态耦合与多能区电荷转移分析
    │   ├── rsh.py              # 实空间哈密顿跃迁积分提取与开放系统两能级量子耗散动力学
    │   ├── bader.py            # Bader 电荷提取与重构分析
    │   └── cohp.py             # 定向化学键分析与 LOBSTER 输入自动化配置
    ├── cont.py                 # 无损接续计算
    ├── sym.py                  # 空间群与晶体对称性解析
    └── voltage.py              # 电池多相脱嵌自由能与理论开路电压计算

---
```

## 七、 电子结构前沿描述符数学物理体系 (CFS, PBC, DBC, BCA & RSH)

针对过渡金属配合物（如普鲁士蓝类似物 PBA）、聚阴离子嵌钠材料及强关联氧化物体系，`esc` 模块构建了**消除几何倾角伪影的内秉晶体场解析（`cfs.py`）**、**自适应平谷子带提取的金属 \(d\) 与配体 \(p\) 能带分析（`dbc.py`、`pbc.py`）**、**前线共价与电荷转移耦合度量（`bca.py`）** 以及 **实空间量子跃迁动力学（`rsh.py`）** 的物理表征体系[cite: 8, 9, 10, 11]：


```

```
                         [RealSpaceHamiltonians.lobster]
                                       │
                ┌──────────────────────┴──────────────────────┐
                ▼                                             ▼
      【cfs.py 在位哈密顿对角化】                    【rsh.py 实空间跃迁动力学】
       - 局域 5×5 d 子块本征值化                      - 轨道对称性分类 (t_σ / t_π)
       - 彻底消除八面体几何倾斜伪影                   - 杂化混合系数 α 与相干周期 τ_coh
       - Intrinsic 10Dq & CFSE                       - Lindblad 主方程模拟超快耗散
                │
                └──────────────────────┬──────────────────────┘
                                       │
                   [自洽 DOSCAR / 投影态密度 PDOS]
                                       │
                ┌──────────────────────┴──────────────────────┐
                ▼                                             ▼
      【dbc.py / pbc.py 专项分析】                   【bca.py 多能区联合分析】
       - 双参数控制自适应平谷探测器                  - 金属 d - 配体 p 跨流形耦合
       - 连续极小区间中点提取能带边界                 - 价带前线共价能级差 Δ(d-p)_occ
       - 分立物理流形：完整带 / 前线带 / 深成键带     - 导带第一未占反键带电荷转移能 Δ_CT


---

### 1. 局域八面体晶体场理论：实空间在位哈密顿对角化 (`cfs.py`)

#### (1) 传统投影 DOS 晶体场分析的几何缺陷

在存在局部八面体倾角（Octahedral Tilting）、旋转或剪切畸变的低对称性晶系中，配位多面体局域主轴与全局晶胞笛卡尔轴产生夹角。若直接在全空间基组下对投影态密度积分计算 $e_g$ 与 $t_{2g}$ 轨道能量，会因几何投影混叠产生严重的虚假分裂伪影。

#### (2) LOBSTER 实空间哈密顿矩阵在位本征值化

`cfs.py` 直接解析 `RealSpaceHamiltonians.lobster` 中的实空间局域原子轨道哈密顿量 $\hat{H}_{\text{site}}$。对于每个过渡金属位点，提取对应 5 个局域 $d$ 轨道构成的 $5 \times 5$ 对称子块矩阵 $H_{5\times 5}^{\sigma}$：

$$H_{5\times 5}^{\sigma} = \begin{pmatrix} 
H_{z^2, z^2} & H_{z^2, x^2-y^2} & \cdots & H_{z^2, yz} \\
H_{x^2-y^2, z^2} & H_{x^2-y^2, x^2-y^2} & \cdots & H_{x^2-y^2, yz} \\
\vdots & \vdots & \ddots & \vdots \\
H_{yz, z^2} & H_{yz, x^2-y^2} & \cdots & H_{yz, yz}
\end{pmatrix}$$

对其执行酉变换对角化求解局域本征能级，彻底消除空间取向混叠：

$$U^{\dagger} H_{5\times 5}^{\sigma} U = \text{diag}\left( \varepsilon_1^{\sigma}, \varepsilon_2^{\sigma}, \varepsilon_3^{\sigma}, \varepsilon_4^{\sigma}, \varepsilon_5^{\sigma} \right) \quad \left( \varepsilon_1^{\sigma} \le \varepsilon_2^{\sigma} \le \varepsilon_3^{\sigma} \le \varepsilon_4^{\sigma} \le \varepsilon_5^{\sigma} \right)$$

* **内秉八面体轨道重心与分裂能（Intrinsic $10Dq$）**：
八面体晶体场在严格本征分解下，前 3 个能量较低的本征态对应局域 $t_{2g}$ 流形，后 2 个能量较高的态对应局域 $e_g$ 流形：



$$\bar{\varepsilon}_{t2g}^{\sigma} = \frac{1}{3} \sum_{i=1}^{3} \varepsilon_i^{\sigma}, \quad \bar{\varepsilon}_{eg}^{\sigma} = \frac{1}{2} \sum_{i=4}^{5} \varepsilon_i^{\sigma}$$

$$10Dq^{\sigma}(O_h) = \bar{\varepsilon}_{eg}^{\sigma} - \bar{\varepsilon}_{t2g}^{\sigma}$$

若体系具备自旋极化（$\text{Spin } 1 = \text{UP}, \text{Spin } 2 = \text{DW}$），系统的晶体场分裂能取双通道平均：

$$10Dq(O_h) = \frac{10Dq^{\text{UP}} + 10Dq^{\text{DW}}}{2}$$

* **内秉配位多面体畸变极差（Intrinsic Polyhedral Distortion）**：
本征态内部能量展宽直接量化局域八面体偏离理想对称性的程度：



$$\Delta_{t2g}^{\sigma} = \varepsilon_3^{\sigma} - \varepsilon_1^{\sigma}, \quad \Delta_{eg}^{\sigma} = \varepsilon_5^{\sigma} - \varepsilon_4^{\sigma}$$

* **自旋交换成对能（Average Spin-Pairing Energy, $\bar{P}$）**：
由多数自旋（UP）与少数自旋（DW）在位特征态的交换能级位移进行加权求解：



$$P(t_{2g}) = \bar{\varepsilon}_{t2g}^{\text{DW}} - \bar{\varepsilon}_{t2g}^{\text{UP}}, \quad P(e_g) = \bar{\varepsilon}_{eg}^{\text{DW}} - \bar{\varepsilon}_{eg}^{\text{UP}}$$

$$\bar{P} = \frac{3 \cdot P(t_{2g}) + 2 \cdot P(e_g)}{5}$$

* **晶体场稳定化能（CFSE）**：
依据体系的真实局域磁矩与自旋态（高自旋 HS / 低自旋 LS），结合自由离子参考态自旋成对数差值 $\Delta n_{\text{pair}}$ 进行严格评估：



$$\text{CFSE}(O_h) = \left( -0.4 \, n_{t2g} + 0.6 \, n_{eg} \right) \cdot 10Dq(O_h) + \Delta n_{\text{pair}} \cdot \bar{P}$$

$$\text{CFSE}/d = \frac{\text{CFSE}(O_h)}{n_d} \quad (n_d = n_{t2g} + n_{eg})$$

---

### 2. 双参数平谷判定标准与动态子带中点划分模型 (`dbc.py`, `pbc.py`, `bca.py`)

在第一性原理自洽态密度谱中，由于高斯展宽（Smearing）及微弱杂化拖尾效应，不同物理子带之间的态密度往往并不严格为零，而是降至一个极小的数值平底。

#### (1) 平谷判定双参数控制数学准则

程序引入**动态相对阈值控制**与**连续能宽截断控制**：

$$\rho_{\text{cutoff}} = \max\left( \text{tol}_{\text{abs}}, \; \text{tol}_{\text{rel}} \times \max_{E}\{\rho(E)\} \right)$$

* 默认推荐参数：$\text{tol}_{\text{abs}} = 0.05\ \text{states/eV}$，$\text{tol}_{\text{rel}} = 0.8\%$，平谷最小连续能量跨度 $\Delta E_{\min} = 0.15\ \text{eV}$。


* 判定条件：当谱线满足 $\rho(E) \le \rho_{\text{cutoff}}$ 且持续宽度满足 $E_{\text{end}} - E_{\text{start}} \ge \Delta E_{\min}$ 时，该区间正式确立为一个有效物理平谷。



#### (2) 零态密度平谷几何中点（Zero-DOS Midpoints）提取

每个物理平谷的分割坐标严格取其对称中心，以消除积分边界的人为截断偏置：

$$E_{\text{midpoint}} = \frac{E_{\text{start}} + E_{\text{end}}}{2}$$

#### (3) 物理子带的自适应构建矩阵

通过全局平谷识别，算法在全能量轴上解耦并构建出分立的物理流形：

| 子带流形分类 | 能量积分边界 $[E_{\min}, E_{\max}]$ | 核心物理功能 |
| --- | --- | --- |
| **Full Occupied Band (完整价带)** | $[E_{\text{val\_bottom}}, 0.00\text{ eV}]$<br> | 覆盖体系全体价电子骨架，评估基态总共价特性

 |
| **Frontier Valence Band (前线活性带)** | $[E_{\text{split\_valley}}, 0.00\text{ eV}]$<br> | 隔离深能级，聚焦费米面下方浅层轨道，量化氧化活性

 |
| **Deep Bonding Band (深层成键带)** | $[E_{\text{val\_bottom}}, E_{\text{split\_valley}}]$<br> | 纯化配合物核心 $\sigma$ 配构成键流形，评估晶格刚性

 |
| **Frontier Conduction Band (前线导带)** | $[0.00\text{ eV}, E_{\text{cond\_valley}}]$<br> | 截断到导带第一反键峰谷底，获取真实未占受体态能级

 |

---

### 3. 金属 $d$ - 配体 $p$ 跨能区能带耦合与共价/氧化机理 (`bca.py`)

#### (1) 多子带一阶矩重心计算

在每一个通过平谷判据确立的独立子带能区 $[E_{\min}, E_{\max}]$ 内，计算轨道的加权重心：

$$\varepsilon_d = \frac{\int_{E_{\min}}^{E_{\max}} E \cdot \sum_m |D_{d,m}(E)| \, dE}{\int_{E_{\min}}^{E_{\max}} \sum_m |D_{d,m}(E)| \, dE}, \quad \varepsilon_p = \frac{\int_{E_{\min}}^{E_{\max}} E \cdot \sum_k |D_{p,k}(E)| \, dE}{\int_{E_{\min}}^{E_{\max}} \sum_k |D_{p,k}(E)| \, dE}$$

#### (2) 前线共价能级差与电荷转移势垒

* **价带前线共价能级差（Frontier Covalent Offset）**：
在前线价带区间内计算：



$$\Delta(d-p)_{\text{occ}} = \varepsilon_d^{\text{front}}(\text{occ}) - \varepsilon_p^{\text{front}}(\text{occ})$$

$\Delta(d-p)_{\text{occ}}$ 越小（趋近于 0），说明配体 $p$ 带顶与金属 $d$ 态发生高重叠杂化，共价性强。

* **配体阴离子氧化活性倾向定量分类（Ligand Redox Susceptibility）**：
依据前线价带能级差，定性判别脱嵌离子深充过程中的阴离子失稳倾向：



---

$\Delta(d-p)_{\text{occ}} \le 0.85\text{ eV}$：`Strong Covalent / Redox Active`，强共价配位网络，氧化空穴优先定域在配体端。

---

$0.85\text{ eV} < \Delta(d-p)_{\text{occ}} \le 1.50\text{ eV}$：`Moderate Covalency`，金属与配体协同杂化耦合。

* **$\Delta(d-p)_{\text{occ}} > 1.50\text{ eV}$**：`Deep / Weak Coupling`，过渡金属阳离子与配体弱耦合。


---

### 第三部分：量子动力学描述符体系与核心参考文献 (RSH & References)

### 4. 实空间跃迁积分与两能级开放系统量子动力学 (`rsh.py`)

#### (1) 实空间跃迁矩阵元提取与轨道对称性解耦
`rsh.py` 在配位截断半径 \(R_{\text{cut}}\) 内，遍历局域哈密顿非对角元提取电子跃迁强度 \(t_{dp}\)[cite: 8]：


$$\hat{H}_{ij} = \langle \phi_i^{\text{TM}} | \hat{H} | \phi_j^{\text{Lig}} \rangle \implies t_{dp} = |\hat{H}_{ij}|$$

依据轨道波函数的空间角向对称性进行正交分解：

---

$\sigma$ 对称成键跃迁强度：$t_{\sigma} = \max\{t(e_g \leftrightarrow p_{\sigma})\}$，由 $d_{z^2}, d_{x^2-y^2}$ 贡献；

---

$\pi$ 对称成键跃迁强度：$t_{\pi} = \max\{t(t_{2g} \leftrightarrow p_{\pi})\}$，由 $d_{xy}, d_{yz}, d_{xz}$ 贡献。

#### (2) 归一化杂化混合系数与有效共价度

构建局域双能级有效哈密顿模型，结合在位能差 $\Delta = |\varepsilon_{\text{TM}} - \varepsilon_{\text{Lig}}|$，定义无量纲归一化共价混合系数 $\alpha$：

$$\alpha = \frac{t}{\sqrt{t^2 + (\Delta / 2)^2}} \quad (0 \le \alpha \le 1)$$

$$\alpha^2 = \frac{t^2}{\Delta^2} \quad (\text{微扰近似共价混合权重})$$

#### (3) 开放量子系统两能级 Lindblad 耗散主方程演化

评估电子在配体与金属局域中心间跃迁的时间尺度时，纯薛定谔方程会高估相干振荡。`rsh.py` 引入外场声子浴耗散项，在密度矩阵框架下求解 Lindblad 主方程：

$$\frac{d\hat{\rho}}{dt} = -\frac{i}{\hbar} [\hat{H}_{\text{eff}}, \hat{\rho}] + \mathcal{L}_{\text{deph}}(\hat{\rho}) + \mathcal{L}_{\text{relax}}(\hat{\rho})$$

* **有效哈密顿量**：

$$\hat{H}_{\text{eff}} = \begin{pmatrix} \varepsilon_{\text{Lig}} & t_{dp} \\ t_{dp} & \varepsilon_{\text{TM}} \end{pmatrix}$$

* **纯退相干超算符（Pure Dephasing）**：表征晶格热涨落破坏量子相干性，特征时间为 $\tau_{\text{deph}}$（默认 $15.0\text{ fs}$）：



$$\hat{L}_{\text{deph}} = \sqrt{\frac{\gamma_{\text{deph}}}{2}} \begin{pmatrix} 1 & 0 \\ 0 & -1 \end{pmatrix}, \quad \gamma_{\text{deph}} = \frac{1}{\tau_{\text{deph}}}$$

* **能量弛豫超算符（Energy Relaxation）**：表征非绝热跃迁与能级衰减，特征时间为 $\tau_{\text{relax}}$（默认 $50.0\text{ fs}$）：



$$\hat{L}_{\text{relax}} = \sqrt{\gamma_{\text{relax}}} | \text{GS} \rangle \langle \text{ES} |, \quad \gamma_{\text{relax}} = \frac{1}{\tau_{\text{relax}}}$$

通过对 $4 \times 4$ 刘维尔超算符生成元 $\mathcal{M}$ 进行矩阵指数展开 $\hat{\rho}(t) = \exp(\mathcal{M}t) \hat{\rho}(0)$，提取两项关键动力学参量：

* **相干振荡周期（Coherence Period）**：$\tau_{\text{coh}} = \frac{\pi \hbar}{\sqrt{\Delta^2 + 4t_{dp}^2}}$；


* **有效弛豫寿命（Relaxation Lifetime, $\tau_{\text{rel}}$）**：跃迁初态布居数衰减至 $1/e$ 所需的特征时间。
依据 $\tau_{\text{rel}}$ 将电荷转移划分为 `Ultrafast (< 5 fs)`、`Intermediate (5~25 fs)` 与 `Bottleneck (> 25 fs)`。



---

### 5. 核心参考文献与理论依据 (Key References)

1. **J. Zaanen, G. A. Sawatzky, J. W. Allen.**
*Band gaps and electronic structure of transition-metal compounds.*
**Physical Review Letters**, 1985, 55(4), 418–421.
**DOI:** `10.1103/PhysRevLett.55.418`
*阐述了强关联体系中的能级偏置与电荷转移机理。*
2. **Mouna Ben Yahia, Jean Vergnet, Matthieu Saubanère, Marie-Liesse Doublet.**
*Unified picture of anionic redox in Li/Na-ion batteries.*
**Nature Materials**, 2019, 18(5), 496–502.
**DOI:** `10.1038/s41563-019-0318-3`
*确立了前线配体能带中心与共价杂化程度作为预测二次电池固态材料阴离子氧化活性的微观物理描述符。*
3. **R. Dronskowski, P. E. Bloechl.**
*Crystal orbital Hamilton populations (COHP): energy-resolved visualization of chemical bonding in solids based on first-principles calculations.*
**The Journal of Physical Chemistry**, 1993, 97(33), 8617–8624.
**DOI:** `10.1021/j100135a014`
*阐明了基于局域原子轨道投影反演成键/反键特征能级谱的晶体轨道哈密顿布居理论。*
4. **H. P. Breuer, F. Petruccione.**
*The Theory of Open Quantum Systems.*
**Oxford University Press**, 2002.
**ISBN:** `9780198520634`
*提供了固态局域态与连续外场环境相互作用的 Lindblad 主方程及量子退相干演化理论。*
