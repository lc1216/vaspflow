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