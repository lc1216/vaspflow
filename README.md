
# VASP 6.6.0 GPU (OpenACC + Intel MKL) 编译与安装指南

本指南记录了在 Linux 超算集群（测试环境：Rocky Linux 9.7 + NVIDIA HPC SDK 26.1）上，使用 **NVIDIA nvfortran 编译器** 与 **Intel MKL 2025.3 高性能数学库** 混合编译 VASP 6.6.0 GPU 加速版本的标准完整流程。

> ⚠️ **核心前置警告：**
> 编译和安装 VASP 时，**绝对不要在 conda 虚拟环境下进行**。Conda 环境内部自带的老旧动态链接库极其容易劫持系统全局的环境变量，从而引发各种诡异的编译和链接大熔断。在开始前，请务必执行 `conda deactivate` 退出所有虚拟环境。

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

**完美的通关指标参照：**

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