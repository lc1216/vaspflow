**VASP 6.6.0 + Wannier90 3.1.0 (Intel OneAPI 2025.3) 编译与集成手册（CPU）**

---

### 核心背景与避坑要点

* **为什么不能用 Wannier90 4.x？**
Wannier90 从 4.0 开始重构了整个库架构，将传统供第一性原理调用的外部 Fortran 接口（`wannier_setup` 和 `wannier_run`）彻底废弃，换为了细粒度的 `w90_*` 接口。而 VASP 6.x（包括 6.6.0）的 `mlwf.F` 调用的依然是 Wannier90 3.x 传统接口。直接使用 4.0 会在最终链接期抛出 `undefined reference to wannier_setup_` 错误。
* **Intel OneAPI 2025.x 编译器命令变动：**
Intel 在 2024/2025 版本中正式移除了经典的 `ifort` 和 `icpc`，全面转向 LLVM 后端的 `ifx`、`icx`、`icpx`。配置 VASP 时**严禁**直接复制 `arch/makefile.include.intel`，必须使用官方专为 LLVM 架构设计的 **`arch/makefile.include.oneapi`**。
* **Makefile 变量转义踩坑：**
在 Vim 粘贴或脚本替换预处理器宏时，`$*` 若被错误转义为 `\(*\)`，传递给 Shell 会直接触发语法错误 `/bin/sh: 未预期的符号“(”附近有语法错误`。
* **库名区别：**
Wannier90 3.x 编译出来的静态库名称为 **`libwannier.a`**（链接参数使用 `-lwannier`），不包含 `-lwannier90`。

---

### 第一部分：编译 Wannier90 3.1.0 接口库

在安装目录下执行：

```bash
cd /home/user/conda3

# 1. 解压并进入源码目录
tar -zxvf wannier90-3.1.0.tar.gz
cd wannier90-3.1.0

# 2. 编写针对 OneAPI 2025.3 (mpiifx) 的 make.inc
cat << 'EOF' > make.inc
F90 = mpiifx
FCOPTS = -O3 -fPIC
LDOPTS = -O3
LIBDIR = /opt/intel/oneapi/mkl/2025.3/lib/intel64
LIBS   = -L$(LIBDIR) -lmkl_intel_lp64 -lmkl_sequential -lmkl_core -lpthread -lm -ldl
EOF

# 3. 必须使用 make lib 目标（该目标才会编译带接口的 wannier_lib.o）
make lib -j8

# 4. （可选）编译独立可执行程序 wannier90.x / postw90.x
make default -j8

# 5. 核验静态库中必须包含导出的 T 类接口符号
nm libwannier.a | grep -E "wannier_setup_|wannier_run_"

```

> 输出结果必须出现 `00000000... T wannier_run_` 与 `00000000... T wannier_setup_`。

---

### 第二部分：配置并编译 VASP 6.6.0

```bash
cd /home/user/conda3/vasp6.6.0/vasp.6.6.0

# 1. 采用适配 LLVM (ifx/icpx) 的现代 OneAPI 模板
cp arch/makefile.include.oneapi makefile.include

# 2. 注入 Wannier90 预处理宏
sed -i 's/^CPP_OPTIONS[ ]*=/CPP_OPTIONS = -DVASP2WANNIER90 /' makefile.include

# 3. 指定 MKL 2025.3 路径
sed -i 's|MKLROOT.*?=.*|MKLROOT = /opt/intel/oneapi/mkl/2025.3|' makefile.include

# 4. 追加 Wannier90 3.1.0 静态库链接配置
cat << 'EOF' >> makefile.include

# Wannier90-3.1.0 链接库
WANNIER90_ROOT = /home/user/conda3/wannier90-3.1.0
LLIBS += -Wl,--start-group -L$(WANNIER90_ROOT) -lwannier -Wl,--end-group
EOF

# 5. 清理构建缓存并进行全版本多核编译
make veryclean
make DEPS=1 std gam ncl -j16

```

---

### 第三部分：成果验收与环境验证

编译完成后检查生成状态：

```bash
# 1. 检查 bin 目录下的三个核心可执行文件
ls -lh bin/vasp_*
# 应看到 vasp_std, vasp_gam, vasp_ncl 大小均在 30MB+

# 2. 检查符号表，确认接口已成功嵌入
nm bin/vasp_std | grep -E "wannier_setup_|wannier_run_"

```

只要 `nm` 打印出符号的具体内存地址（标志为 `T`），说明 VASP 6.6.0 已成功内置 Wannier90 支持，后续在 `INCAR` 中直接设置 `LWANNIER90 = .TRUE.` 即可启动紧束缚轨道映射与能带插值计算。



**VASP 6.4.3 + vtst 6.4.3 (Intel OneAPI 2025.3) 编译与集成手册（CPU）**


基于在 Intel OneAPI（`ifx` + `mpiifort` + MKL）环境下实操解决 `vtstcode6.4.3` 官方源码与 VASP 6.4.3 接口冲突及实验性模块（`ml_pyamff` / `dynamic`）报错的完整排坑记录，整理出以下可复现的完整编译安装流程。

---

**一、准备工作与环境确认**

确保 OneAPI 环境变量已激活，并进入 VASP 源码根目录：

```bash
# 激活编译环境（根据集群实际安装路径）
source /opt/intel/oneapi/setvars.sh

# 检查编译器
mpiifort -v
ifx -v

```

---

**二、配置 makefile.include**

以官方模板为基础建立编译配置文件：

```bash
cd /home/user/conda3/vasp.6.4.3
cp arch/makefile.include.intel makefile.include

```

使用 `ifx` 搭配 MKL 时，需确保包含 ScaLAPACK 与 C++ 支持库（`makefile.include` 关键配置项）：

```makefile
FC          = mpiifort -fc=ifx
FCL         = mpiifort -fc=ifx -qmkl=sequential
CC          = icx
CXX         = icpx
CFLAGS      = -fPIC -D_GNU_SOURCE -O2
FFLAGS      = -assume byterecl -w -xHOST
OFLAG       = -O2

# 动态链接 MKL ScaLAPACK / BLACS
LLIBS       = -lstdc++ \
              -L$(MKLROOT)/lib/intel64 \
              -lmkl_scalapack_lp64 \
              -lmkl_blacs_intelmpi_lp64

INCS        = -I$(MKLROOT)/include/fftw

```

---

**三、植入 VTST 源码与适配修复**

**1. 拷贝 VTST 核心代码到 `src/**`

```bash
cp /home/user/conda3/vtstcode-214/vtstcode6.4.3/*.F src/

```

**2. 移除带未完工语法/外部依赖的实验性模块**
`vtstcode6.4.3` 中附带的 `dynamic.F`（语法错误多）与 `ml_pyamff.F`（强依赖未随包附带的 Python 库）并非核心过渡态功能，直接移除：

```bash
rm -f src/dynamic.F src/ml_pyamff.F

```

**3. 修复 `src/main.F` 接口调用**
VASP 6.4.x 的 `CHAIN_FORCE` 新增了应力计算控制参数 `TSIF`，VTST 默认补丁未适配该形参，需手动补齐：

```bash
# 查找 CALL CHAIN_FORCE 位置并确保传入 TSIF
sed -i 's/CALL CHAIN_FORCE(T_INFO%NIONS,DYN%POSION,TOTEN,TIFOR, &$/CALL CHAIN_FORCE(T_INFO%NIONS,DYN%POSION,TOTEN,TIFOR,TSIF, &/g' src/main.F

```

**4. 剥离 `src/opt.F` 中的 `ML_PyAMFF` 引用**

```bash
# 注释模块引用
sed -i 's/^[ \t]*USE[ \t]\+ML_PyAMFF/!      USE ML_PyAMFF/gI' src/opt.F

# 注释 opt_step 与 opt_init 内的 iopt==8 分支内容（保留外层 ENDIF）
sed -i '69,80s/^/!/' src/opt.F
sed -i '195,200s/^/!/' src/opt.F

```

**5. 剥离 `src/chain.F` 中的 `ML_PyAMFF` 与 `ml_pes` 引用**

```bash
# 注释模块引用
sed -i 's/^[ \t]*USE[ \t]\+ML_PyAMFF/! &/' src/chain.F
sed -i 's/^[ \t]*USE[ \t]\+PyAMFF/! &/' src/chain.F

# 注释调用
sed -i '298,309s/^/!/' src/chain.F
sed -i '420,423s/^/!/' src/chain.F
sed -i 's/.*CALL ML_PyAMFF_cleanup/! &/' src/chain.F
sed -i '1215,1259s/^/!/' src/chain.F

```

---

**四、配置编译依赖顺序 (`src/.objects`)**

编辑 `src/.objects`，将 VTST 模块放置在 `hamil_rot.o` 之后、`chain.o` 之前：

```make
	hamil_rot.o \
	bfgs.o \
	dynmat.o \
	instanton.o \
	lbfgs.o \
	sd.o \
	cg.o \
	dimer.o \
	bbm.o \
	fire.o \
	lanczos.o \
	neb.o \
	qm.o \
	opt.o \
	chain.o \
	dyna.o \

```

> **注意：** 列表中切勿加入 `ml_pyamff.o` 和 `dynamic.o`。

---

**五、清理与并行编译**

在顶层目录执行全量清理并构建（以 `std` 和 `gam` 为例）：

```bash
cd /home/user/conda3/vasp.6.4.3

# 清理各版本目录中的历史中间件和依赖关系
rm -rf build/std build/gam

# 启动自动依赖分析与多核编译
make DEPS=1 std gam -j16

```

*(若后续需要包含自旋轨道耦合的版本，只需追加目标 `ncl`)*

---

**六、编译产物验收**

**1. 检查二进制生成情况**

```bash
ls -lh bin/vasp_*

```

正常应生成大小在 60~90 MB 左右的 `vasp_std` 与 `vasp_gam`。

**2. 验证 VTST 代码段符号**

```bash
nm bin/vasp_std | grep -iE "chain_force|neb_force"

```

终端输出包含代码段标记 `T` 即证明 VTST 核心算法已正确链接进二进制文件：

```text
0000000000b41e90 T chain_mp_chain_force_

```

**3. 运行基础自检**

```bash
./bin/vasp_std

```

屏幕正常输出 VASP 版本与 POSCAR 读取状态、无动态库未定义符号报错即代表安装完成。


# VASP 6.3.2 + VASPsol 完整编译与配置指南 (AMD CPU + Intel OneAPI)

本文档记录在 **AMD CPU 架构** 下，使用 **Intel OneAPI (ifx / icx / MKL)** 编译器编译 **VASP 6.3.2** 并集成 **VASPsol 隐式溶剂化模型补丁** 的完整流程。

---

## 1. 源码与补丁文件准备

确认工作目录（如 `/home/user/conda3`）下包含以下核心资产：

* `vasp.6.3.2.tgz`（VASP 官方源码包）
* `VASPsol-patch/`（包含针对 6.3.2 的补丁及编译器适配源码）
* `vaspsol++-vasp_6.3.2.patch`
* `solvation_intel.F`



---

## 2. 源码解压与打入补丁

```bash
cd /home/user/conda3

# 1. 解压源码包
tar -zxvf vasp.6.3.2.tgz
cd /home/user/conda3/vasp.6.3.2

# 2. 应用 VASPsol 针对 6.3.2 的功能补丁
patch -p1 < /home/user/conda3/VASPsol-patch/vaspsol++-vasp_6.3.2.patch

# 3. 覆盖 Intel 专用 solvation 源文件
# 注：虽然 CPU 是 AMD，但编译器使用 Intel OneAPI (ifx)，必须使用该文件以修复 ifx 语法检查
cp /home/user/conda3/VASPsol-patch/solvation_intel.F src/solvation.F

```

---

## 3. 配置 makefile.include

复制官方 Intel 模板，并针对 **AMD 指令集**、**OneAPI 新编译器** 以及 **VASPsol 宏定义** 进行适配：

```bash
cd /home/user/conda3/vasp.6.3.2
cp arch/makefile.include.intel makefile.include

# 1. 替换 -xHOST 为通用的架构原生指令集优化（避免 AMD 架构触发非法指令）
sed -i 's/-xHOST/-march=native/g' makefile.include

# 2. 追加 VASPsol 核心宏定义 -Dsol_compat（注意保留续行符语法规范）
sed -i 's/CPP_OPTIONS = -DHOST=\\"LinuxIFC\\".*/CPP_OPTIONS = -DHOST=\\"LinuxIFC\\" -Dsol_compat \\/g' makefile.include

# 3. 将废弃的旧编译器 (ifort, icc, icpc) 全面升级为 OneAPI 现行编译器 (ifx, icx, icpx)
sed -i 's/^FC[ \t]*= mpiifort/FC          = mpiifort -fc=ifx/g' makefile.include
sed -i 's/^FCL[ \t]*= mpiifort/FCL         = mpiifort -fc=ifx/g' makefile.include
sed -i 's/^CC_LIB[ \t]*= icc/CC_LIB      = icx/g' makefile.include
sed -i 's/^CXX_PARS[ \t]*= icpc/CXX_PARS    = icpx/g' makefile.include

```

### 关键配置核验 (`head -n 30 makefile.include`)

确保前 30 行呈现如下结构：

```makefile
# Default precompiler options
CPP_OPTIONS = -DHOST=\"LinuxIFC\" -Dsol_compat \
              -DMPI -DMPI_BLOCK=8000 -Duse_collective \
              -DscaLAPACK \
              -DCACHE_SIZE=4000 \
              -Davoidalloc \
              -Dvasp6 \
              -Duse_bse_te \
              -Dtbdyn \
              -Dfock_dblbuf

CPP         = fpp -f_com=no -free -w0  $*$(FUFFIX) $*$(SUFFIX) $(CPP_OPTIONS)

FC          = mpiifort -fc=ifx
FCL         = mpiifort -fc=ifx

FREE        = -free -names lowercase

FFLAGS      = -assume byterecl -w

OFLAG       = -O2
OFLAG_IN    = $(OFLAG)
DEBUG       = -O0

OBJECTS     = fftmpiw.o fftmpi_map.o fftw3d.o fft3dlib.o
OBJECTS_O1 += fftw3d.o fftmpi.o fftmpiw.o
OBJECTS_O2 += fft3dlib.o

# For what used to be vasp.5.lib
CPP_LIB     = $(CPP)
FC_LIB      = $(FC)
CC_LIB      = icx
CFLAGS_LIB  = -O
FFLAGS_LIB  = -O1
FREE_LIB    = $(FREE)

OBJECTS_LIB = linpack_double.o

# For the parser library
CXX_PARS    = icpx
LLIBS       = -lstdc++

```

---

## 4. 并行编译

```bash
# 1. 激活 Intel OneAPI 环境变量
source /opt/intel/oneapi/setvars.sh > /dev/null 2>&1

# 2. 清理旧构建缓存
make veryclean

# 3. 启动多核编译（std 标准版与 gam 单点版）
make DEPS=1 std gam -j16

```

---

## 5. 二进制自检与符号验证

编译完成后，执行以下命令验收产物：

```bash
# 1. 检查二进制产物文件
ls -lh bin/vasp_*
# 应看到约 24MB 的 bin/vasp_std 和 bin/vasp_gam

# 2. 检查 VASPsol 符号表是否已成功编入
nm bin/vasp_std | grep -i "solvation"
# 正常应输出大量 solvation_、solvation_lpcm_、solvation_nlpcm_ 相关符号

# 3. AMD 运行兼容性测试（直接无参数运行，验证是否报非法指令）
export MKL_DEBUG_CPU_TYPE=5
./bin/vasp_std
# 出现“No INCAR found, STOPPING”的 VASP 字符框且未报 Illegal instruction 即代表构建成功

```
