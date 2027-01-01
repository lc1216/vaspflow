# VASPFLOW 指令详解手册 (v.2026.10)

> 配套文件：[`help.md`](help.md) 是**速查版**（每条指令只写"怎么执行"）；本文件写每条指令**做什么、怎么交互、产出什么**。
> 本手册由原 `help.md` 的详细描述拆分而来，并补充了执行方式、产出文件、指令别名。

---

### `check slurm` —— 任务与执行地址

```bash
python vaspflow.py check slurm         # 本用户作业
python vaspflow.py check slurm --all   # 全部用户
```

输出每个作业的 JOBID、状态、已运行时间、分区、节点、作业名，
以及 **执行地址（WorkDir）**、提交脚本、资源（节点/任务/CPU/GRES）与标准输出路径：

```
 · 作业 202  [R] vasp_gpu_calc
     地址   : /path/to/calc/nfpp/neb/path
     类型   : NEB 路径段
     脚本   : /path/to/calc/nfpp/neb/path/vasp_slurm.sh
     资源   : 节点 1，任务 5，CPU 25，GRES gpu:2
```

### `check gpu` / `check cpu` —— 服务器资源使用情况

```bash
python vaspflow.py check gpu    # GPU 总量、哪些卡在忙、被谁占用
python vaspflow.py check cpu    # 物理核心/逻辑线程、已用/空闲核数、各作业占核
```

输出示例（GPU）：

```
 总 GPU 数     : 8 × NVIDIA A10
 Slurm 分配    : 2 / 8 张（本节点 AllocTRES gres/gpu）
 正在使用      : 2 张（GPU0、GPU1），共 5 个进程

 GPU  显存(已用/总量)      利用率  进程
   0   18193 / 23028 MiB    100%    vasp_std×5（user:5）
   1   0 / 23028 MiB        0%      —
```

输出示例（CPU）：

```
 物理核心      : 64 个
 逻辑线程      : 128 个（超线程 2 线程/核）
 Slurm 分配    : 25 / 128 核
 实时占用      : 26.3 核（20.5%），空闲 101.7 核
```

## 通用约定

**主入口**

```bash
python ~/vasp/vaspflow/vaspflow.py <cmd> [args] [--no-submit]
```

不带任何参数（或 `help` / `-h` / `--help`）会打印 [`help.md`](help.md) 渲染出的彩色速查手册；内容超过一屏时自动调用 `less`（按 `q` 退出）。

**`--no-submit`（Dry-Run 演练模式）**

追加在任意指令之后（`--no-submit` / `-no-submit` / `--nosubmit` 均可）。全流程 100% 完整生成输入结构、缺陷造样、INCAR 参数继承与覆写、KPOINTS 与 POTCAR 配平，但**拦截向 Slurm 派发作业与需要等待作业的后台守护**，便于快速做前置结构校验与目录检查。纯本地的后处理批处理（如 `bader` 批量归集）在演练模式下会同步执行，不会提交任何作业。

**参数位置**

统一为 `<cmd> [dir]`。目录名省略时使用各模块的默认目录（见各条目"默认目录"）。

**指令别名**

路由层接受一批等价写法，详见各条目。例如 `cell`↔`i`、`surf`↔`surf_opt`、`cont`↔`restart`、`volt`↔`voltage`↔`voltage_calc`、`rsh`↔`hamiltonian`↔`hopping`。

**PDOS 分析共用内核**

`pbc` / `dbc` / `bca` 三个命令共用 `esc/pdos_common.py` 里的同一份 PDOS 解析、零态密度平谷探测、能带窗口构造与一阶矩积分实现（此前是三份互相复制的代码，同一处修正要改三遍）。三个命令只在"取哪些轨道、是否做元素级分组、报告怎么排版"上不同。

**PDOS 列名格式**

`find_orbital_cols` 同时支持三种真实存在的表头：
1. `up(Na_1_px)` / `dw(Na_1_px)` —— 带原子序号 + 自旋前缀
2. `Na_1_px_up` / `Na_1_px_dw` —— 带原子序号 + 自旋后缀（本仓库 `pbc` 合并文件用的就是这种）
3. **`px` / `dxy` / `dz2` —— 无原子序号、纯轨道名**，即 vaspkit 115 导出的 `PDOS_USER.dat` 真实形态（`#Energy s py pz px dxy dyz dz2 dxz dx2-y2 tot`）

第 3 类只在表头里**完全找不到** `_<原子序号>_` 时才启用：那说明这个文件本身就是为当前请求原子单独导出的（vaspkit 每次覆盖同名 `PDOS_USER.dat`，调用方是"调用一次就按原子拷走一次"），因此直接按轨道名取列、并把唯一通道当作 up 通道。若表头出现了序号，则**必须**序号匹配，避免在多原子文件里取错原子的列。

**能量轴参考系**

`pbc` / `dbc` / `bca` 的积分窗口上界硬编码为 `0.00 eV`，即隐含"能量轴已减费米能"。程序不再默默假设，两条判定路线按顺序尝试：
1. **内部带隙**（半导体 / 绝缘体）：`E_F` 必落在某个内部带隙里，于是拿 `0 eV` 与 `E-fermi` 两个候选去比对，谁落在带隙里就是谁；
2. **`DOSCAR` 总量块 + `NELECT`**（**金属**，或路线 1 判不出时）：把 `DOSCAR` 的总态密度积分到 `NELECT`，得到 `DOSCAR` 框架下的费米边，据此定出 `DOSCAR` 的框架；再比较两个能量网格的端点，把结论搬到逐原子 PDOS 上。

判定结果：落在带隙里的候选是 `0 eV` → 已是 E − E_F，**不平移**；是 `E-fermi` → 能量轴为**绝对能量**，自动整体平移 `−E_fermi` 归到 E − E_F = 0。两条路线都没结论 → **不平移**并明确告警（不猜）。

判定结论、`E_fermi`、内部带隙清单、`DOSCAR` 路线证据（积分费米边 / `NELECT` / 网格位移）与**所用路线**，都会打印到控制台，并写进报告表头的「能量轴参考系」段。

**窗口参数**

以前散落在代码里的四个魔数现已集中为 `pdos_common.DEFAULT_WINDOW_PARAMS`，交互流程里可直接用 `k=v,k=v` 覆盖：

| 参数 | 默认 | 含义 |
|---|---|---|
| `deep_zero_top` | `-5.0` | 零区终点低于此值才算"深零区"（用于定价带底） |
| `val_bottom_floor` | `-10.0` | 一个深零区都没有时，价带底的回退下限 |
| `conduction_start` | `0.0` | 导带窗起点那个零区的**终点**不低于此值。用终点判定与能量轴参考系无关（带隙一旦扣过费米能就会跨在 0 两侧，起点会落在 −0.5…−1.5 eV） |
| `edge_tol_ratio` | `0.005` | "有态"判定阈值 = 该谱峰高 × 此比例 |

生效值会打印到控制台，并写进报告表头，便于判断结论的适用边界。默认值等价于此前的硬编码行为。

**积分窗口的定义**：价带窗取 `[价带底, 0 eV]`，价带底来自最下面那个"深零区"的中点（一个深零区都没有时回退到 `val_bottom_floor`）；导带窗取**第一个导带本身** = `[带隙终点, 下一个零区起点]`（没有下一个零区就取网格上界）。窗口边界只来自零态密度平谷，不存在按化学环境硬编码的子带切分点。

---

## 🧩 MODEL 模块 — 模型构建

### `model <mol.mol2> <structure>` · 单个构建
**执行**：在**准备放模型的那个目录**执行。第一个参数是分子文件（`.mol2`，相对当前目录或绝对路径），第二个是基底结构（`POSCAR`/`CONTCAR`，支持 `../CONTCAR` 这样的相对路径）。
**作用**：把该分子按与批量模式**完全相同**的几何规则吸附到该基底上：
- 贴面原子旋到分子最底部（质心朝上），因此它一定是分子里离基底最近的原子
- 正对基底顶层最靠近晶胞横向中心的原子
- 沿真空轴的距离 = 你给的（默认 2.0 Å）
**产出**：**当前目录**下的 `POSCAR` + `MODEL_INFO.txt`。若目录里已有 `POSCAR`，会先备份为 `POSCAR.before_model`。
```bash
cd ~/vasp/wf/CIF/H2O_model
python vaspflow.py model H2O.mol2 ../CONTCAR
# 交互：选贴面原子(默认最重元素) -> 距离(默认 2.0)
ls          # POSCAR  MODEL_INFO.txt
```
**参数**：`--ref=N` 直接指定贴面原子序号；`--dist=2.0` 直接给距离；`--no-write` 只预览。
**与批量模式的区别**：批量是 `model [dir]`，扫 `<system>/001/CONTCAR` 并输出到 `<system>/001/<molecule>/`；单个模式只处理这一对文件，输出到当前目录。

### `model [root]` · 别名 `mk`
**执行**：在**系列目录的上一级**执行（该级下每个子目录都应有一个 `001/`，其中 `CONTCAR` 是已优化的干净基底）。**交互式**。
**作用**：构建**表面吸附模型**。对每个 `<system>/001/CONTCAR`：
1. 读入 `.mol2` 分子（自动取根目录下的 `*.mol2`，多个时让你选）；
2. 选**贴面原子**（默认最重的元素，H2O 即 O），把它**旋转到分子的最底部** —— 分子质心朝上，因此该原子一定是分子里离基底最近的那个，其余原子尽量远离基底；
3. 找基底**顶层里最靠近晶胞横向中心**的原子作为**中心原子**；
4. 把贴面原子放到中心原子正上方，沿真空轴的距离 = 你给的值；
5. 落到 `<system>/001/<molecule>/`。

**产出**（每个体系一个目录，**只出结构**）：
- `POSCAR` —— 基底 + 分子的合并结构（分数坐标，元素按基底在前、分子在后排列）
- `MODEL_INFO.txt` —— 参数与校验记录（分子文件、贴面原子、设定/实际距离、中心原子、真空轴、组分、基准原子是否最低）

**不生成** `INCAR` / `KPOINTS` / `POTCAR` / `vasp_slurm.sh` —— 这些属于计算环节，等人要算的时候由 `surf` / `adsorb` / `cell` 等命令按需生成。`model` 只负责造结构。

**参数**：`--mol=H2O.mol2`、`--ref=1`（第 1 个原子）、`--dist=2.0`、`--no-write`（只预览不落盘）。
**校验**：构建后会核对"贴面原子是否为分子中沿真空轴最低的那个"，并在 `MODEL_INFO.txt` 里记录 `基准原子最低: 是/否`。
```bash
cd ~/vasp/wf/CIF
python vaspflow.py model --mol=H2O.mol2 --ref=1 --dist=2.0 --no-write   # 先预览
python vaspflow.py model --mol=H2O.mol2 --ref=1 --dist=2.0              # 落盘
# 产出: Al/001/H2O/  Mo/001/H2O/  Nb/001/H2O/ ...
```
## 🖥️ SCRIPT 模块 — 集群硬件透视与 Slurm 提交脚本智能生成

### `cpu`
**执行**：在原位执行，无参数、无交互。
**作用**：生成 CPU 版 VASP 计算脚本。自动扫描节点 CPU/GPU 负载，默认调用**物理核心数**，发挥超线程最佳通信性能。
**产出**：当前目录下的提交脚本（`vasp_slurm.sh`）。

### `sol`
**执行**：原位执行，无参数。
**作用**：生成 VASPsol 隐式溶剂化计算脚本。针对 AMD 芯片注入 AVX2/512 内核优化，采用 `MPIRUN` 启动。

### `gpu`
**执行**：原位执行，**交互式**（需配置 GPU 卡数与 OpenMP 核心配比）。
**作用**：生成 GPU 版 VASP 计算脚本，自动匹配显卡拓扑架构。

### `vtst`
**执行**：原位执行，无参数（若涉及 NEB 会校验核心数）。
**作用**：生成 VTST NEB 过渡态计算脚本。自动校验核心数能否被 `IMAGES` 整除，并优化 OneAPI 栈空间。

### `w90`
**执行**：原位执行，无参数。
**作用**：生成 Wannier90 辅助计算脚本。自动配置动态链接库环境变量与 `.win` 文件语法检测。

### `model surf` · 别名 `model surface` / `model slab` —— 切表面模型

**执行**：在放有体相 `CONTCAR` 的目录执行（没有 CONTCAR 就用 POSCAR）。

**流程**（每一步都会打印中间结果，方便核对）：

1. **切面**：输入 Miller 指数（`100` / `110` / `111`，也可写 `1 1 0`）。脚本会给出倒空间面间距 d、实测层间距、面内晶格 |a'| |b'| 与夹角。
2. **看周期**：沿法向分层后，按"面内分数坐标（不中心化）+ 元素"匹配相邻层，求出最小重复周期 P，并打印 **一个周期内每层的相对高度、原子数、元素组成**：
   ```
   [+] 一个周期（2 层）内的原子层，从下往上：
         第 1 层  相对高度  0.000 Å (0.00 d)   原子  1 个   V1
         第 2 层  相对高度  1.515 Å (1.00 d)   原子  1 个   V1
   ```
3. **厚度**：按**周期**给，可写小数 —— `1` = 一个周期，`1.5` = 1.5 个周期，`1.2` = 1.2 个周期。层数 = round(P × 周期数)。
4. **面内扩胞**：`a` 方向 × `b` 方向，例如 `2` `2` → 2×2。
5. **暴露层**：选周期内第几层当最上层（默认最后一层）。比如默认顶层是 8 个原子，可以选下一层 6 个原子的面作为暴露面。
6. **真空层厚度**：直接给真空厚度（Å）；**总厚度 c = 切面厚度 + 真空**，不单独问。
7. **整体平移**：可选把全部原子沿 z 平移若干 Å（如 `0.1`），回车 0 表示不动。

**每一步都可以输入 `q` 回到上一步**重新调整（答案全部保留，只重问那一步）；最后的汇总表里按 `q` 也能退回去改。

**最后的汇总表**（总厚度在这里给出）：

```
📋 模型参数汇总（总厚度 c 由切面厚度 + 真空层厚度得到）
  切面 (hkl)      : (110)
  面间距/层间距   : 4.8919 Å / 0.9172 Å
  堆垛周期        : 9 层 = 8.2549 Å
  切面厚度        : 4 个周期 = 36 层 = 33.0197 Å
  暴露面          : 周期内第 1/9 层（V3）
  面内扩胞        : 2x2   |a'| = 20.754 Å   |b'| = 56.946 Å   夹角 90.0°
  真空层厚度      : 15.0000 Å
  ------------------ 总厚度 c = 33.0197 + 15.0000 = 48.0197 Å
  整体 z 平移     : +0.1000 Å
  原子数 / 成分   : 688 个  V640 H32 O16
```

**产出**（**全部写进一个子目录，当前目录不会被动**）：

子目录名 = `切面_层数L`，扩胞时再加 `_<na>x<nb>`：

```
110_6L/            ← (110) 面，6 层
111_2L_2x2/        ← (111) 面，2 层，2×2 扩胞
```

里面：

- `POSCAR` —— 切面已转到 **xy 平面**，`c` 轴沿法向
- `SURF_INFO.txt` —— 面指数、层间距、周期层数、厚度、扩胞、暴露层、真空、平移量、成分汇总
- 重跑同名目录时，旧的 `POSCAR` 备份成 `POSCAR.before_model`

想换目录名用 `--out=`：

```bash
python vaspflow.py model surf --out=Nb110_6L
```

```bash
cd ~/vasp/wf/CIF/V/110_v2
python vaspflow.py model surf
```

**注意**：如果切出来只有 1–2 层，脚本会提示"通常太薄"，用 `2.0` / `3.0` 个周期即可。

### `gpu` / `cpu` / `sol` / `vtst` / `w90` —— SLURM 作业脚本生成

在母版目录执行，通过 `scontrol` / `lscpu` / `nvidia-smi` 探测节点硬件与负载，交互选定资源后生成 `vasp_slurm.sh`。

**内存也会问**（`gpu` 与 `cpu` 系都问了）：探测到节点的 Slurm `RealMemory` 后，默认给它的 95%（保证申请得到），可以直接改：

```
3. 内存配置（节点内存 1007G，Slurm 可申请上限约 956G）
   直接回车 = 956G（推荐，留 5% 给系统）；输入 0 = 不设限制
   -> 申请内存 --mem (GB) [回车默认 956]: 300
   [√] --mem=300G
```

- 回车 → `#SBATCH --mem=956G`
- 输入数字 → `#SBATCH --mem=<数字>G`（超过上限会被回落到上限）
- 输入 `0` → 不写 `--mem`，交 Slurm 分配整节点内存

### `script <type>`
**执行**：`python vaspflow.py script cpu|sol|gpu|vtst|w90`。
**作用**：上面五个指令的显式写法，`<type>` 即 `cpu` / `sol` / `gpu` / `vtst` / `w90`。

### 机器配置（换服务器必读，代码不用改）

上面五个脚本里所有**机器相关**的东西（VASP 二进制路径、`srun`/`mpirun` 启动方式、账户、是否钉节点、墙钟、环境注入）都集中在 `slurm_gen.py` 的 `DEFAULT_CONFIG`，并可用一个 `vaspflow.conf.json` 覆盖。

**加载顺序（前者优先）**：
1. 环境变量 `VASPFLOW_MACHINE_CONFIG`（推荐）或 `VASPFLOW_CONFIG` 指向的文件
2. 当前工作目录的 `./vaspflow.conf.json`（按项目覆盖，例如临时切到 `vasp_gam`）
3. `~/.config/vaspflow/vaspflow.conf.json`（按机器覆盖）

> 外部工具配置（`setup` 写入的 `~/.vaspflow.json` / `.vaspflow.json`）与机器配置是两份独立文件；同一个 `VASPFLOW_CONFIG` 若指向工具配置，会被机器配置加载器识别并跳过。
4. 内置 `DEFAULT_CONFIG`（**旧集群原行为**）

**默认 = 旧集群**：不提供任何配置文件时，生成的 `vasp_slurm.sh` 与历史版本**逐字节一致**，老机器不受影响。

**字段**：

| 键 | 默认 | 说明 |
|---|---|---|
| `vasp_exe.{cpu,sol,gpu,vtst,w90}` | `null` | 各类型的可执行文件路径；`null` 表示沿用模板里写死的旧路径。被注释掉的备用行（通常是 `vasp_gam`）会一起指到同目录 |
| `vasp_bin_dir` | `null` | **只换目录、保留文件名**（`vasp_std`/`vasp_gam`/`vasp_ncl`）。⚠️ 仅当**所有**二进制（CPU/GPU/各补丁版）都在**同一个目录**时才用；若 CPU 与 GPU 分目录，必须设为 `null`，否则继承来的 GPU 脚本会被改写成 CPU 路径 |
| `launcher` | `"srun"` | `srun` 或 `mpirun`。**OpenMPI 编译的 VASP 必须用 `mpirun`**（`srun --mpi=pmi2` 是 Intel MPI 的协议） |
| `srun_mpi` | `"pmi2"` | `launcher=srun` 时 `--mpi=` 的取值；OpenMPI 环境用 `pmix` |
| `account` | `null` | `-A` 的值；`null` 时看下一条 |
| `account_from_node` | `true` | `true` = 旧行为（`-A <节点名>`）；`false` = 不写 `-A` |
| `pin_node` | `true` | 是否用 `-w <节点>` 钉住具体节点 |
| `walltime` | `"72:00:00"` | `-t` |
| `partition` | `null` | 分区队列（`-p`）；`null` 表示沿用各模板内置的旧分区 |
| `lobster_mem` | `null` | COHP 自动生成的 LOBSTER 作业脚本内存申请（`--mem`）；`null` 表示沿用旧模板的 `350G` |
| `prelude` | `[]` | 追加在 `ulimit -s unlimited` 之后的环境行。**写具体行 → 作业脚本自包含**；也可以只写 `"source $HOME/env-vasp.sh"`。支持按类型区分：`{"cpu": [...], "gpu": [...]}`（列表形式则对所有类型生效）。模板里已有的行（`ulimit`/`OMP_NUM_THREADS`/`MKL_NUM_THREADS`）会自动跳过，不会重复 |
| `env_block` | `null` | **整体替换**脚本里"2. 环境配置"那一整段。同样支持列表或 `{"gpu": [...]}` 形式。模板里的 NVHPC/CUDA/OneAPI 版本路径是写死的，换机器必须整段换掉——典型症状是 `OPAL_PREFIX` 指向不存在的目录，OpenMPI 直接崩 |

**示例**（新服务器，OpenMPI + gfortran 编译的 VASP，见 `conf/vaspflow.conf.new-server.json`）：

```json
{
  "vasp_exe": {"cpu": "/opt/vasp/vasp.6.5.0/bin/vasp_std"},
  "vasp_bin_dir": "/opt/vasp/vasp.6.5.0/bin",
  "launcher": "mpirun",
  "account": null,
  "account_from_node": false,
  "prelude": [
    "export PATH=$HOME/dft_software/vasp.6.5.0/bin:/usr/local/bin:/usr/bin:/bin",
    "export OPENBLAS_NUM_THREADS=1",
    "unset OMPI_FC OMPI_CC OMPI_CXX",
    "export LD_LIBRARY_PATH="
  ]
}
```

`prelude` 里的 `PATH` 把 `/usr/bin` 钉在 conda/CP2K 环境之前 —— 否则作业里的 `mpirun` 可能被 conda 的 MPICH 抢走，OpenMPI 编的 VASP 会直接报 MPI 版本冲突。

启用方式：`cp ~/vasp/vaspflow-ui/conf/vaspflow.conf.new-server.json ~/.config/vaspflow/vaspflow.conf.json`。配置坏了不会崩——解析失败只会打印一行警告并回落到默认。

**继承母版脚本的流程也会自动修正**

`cell` / `geo_opt` / `defect_opt` / `dos` / `bader` / `bader_vtst` / `chgspin` / `neb` / `aimd` / `freq` / `wf` / `parchg` 等流程是**复制母版的 `vasp_slurm.sh`**（不重新生成）。母版若来自另一台机器，直接拷过来会指向不存在的二进制、用错 MPI 启动方式。

这类脚本在 `TaskSubmitter.submit_job` 这**一个收口处**被就地修正（钩子由入口层 `vaspflow.py` 注入，`ui.py` 本身不认识 VASP）：

- 只改机器相关的几行：`VASP_EXE` 的目录、`srun`/`mpirun`、`-A`、`-w`、`-p`、`-t`、`prelude`；脚本正文（如 NEB 的 `IMAGES` 整除校验、用户手改的计划）**原样保留**；
- `--no-submit` 演练模式下**同样生效**，所以你随后手工 `sbatch` 也是对的；
- 默认配置下不改动任何字节；重复调用**幂等**（`prelude` 不会重复插入）；钩子抛异常**不会阻断**提交。

---

## ⚙️ OPT 模块 — 结构优化与拓扑缺陷工程

> **离子弛豫算法 IBRION（所有会写 INCAR 的弛豫命令都会询问）**
> `cell` / `geo` / `surf` / `adsorb` / `defect` / `sym` 在生成 INCAR 前都会问一次 `IBRION`，并列出适用场景：
> - **`1` 准牛顿**（构建 Hessian）→ 自由度少 + 体系硬 + **要变胞**（`ISIF=3` 的小/中单胞、半导体氧化物）
> - **`2` 共轭梯度 CG**（不用曲率）→ 自由度多 + 体系软 + **只弛豫原子**（大 slab、超胞、非晶）
> - **`3` 阻尼 MD** → 前两者都失败时用，配 `POTIM = 0.1~0.3`
>
> 默认值按上下文给建议：`ISIF=3` → 建议 1；`ISIF=2` 且自由原子 ≤ 12 → 建议 1，否则建议 2。
> `defect`/`sym` 这类在循环里反复部署的流程只问一次。
> **不询问的命令**（算法由其物理意义固定）：`aimd`（`IBRION=0`）、`freq`（`IBRION=5`）、`neb`（`IBRION=3`）、`bader`/`dos`/`elf`/`cohp`/`wf`/`parchg`（单点 `IBRION=-1`）、`cont`（继承）。


### `cell [dir]` · 别名 `i`
**执行**：母版目录执行；给出目录名则**隔离输出**到该目录。**交互式**（确认参数）。
**作用**：全胞变胞完全优化。`ISIF=3`，晶格常数、体积与原子坐标全放开弛豫。
**纯金属体系**：`POSCAR` 只含金属元素时（如纯 Mo、FeNi），自动把 `ISMEAR` 设为 `1`（Methfessel-Paxton），并**交互询问 `SIGMA`**（默认 `0.2`，回车即可）。含非金属元素时保持模板原值不变。
**产出**：目标目录（或原位）的 `INCAR`/`POSCAR`/`KPOINTS`/`POTCAR` 与提交脚本。

### `check [dir...]` · 别名 `chk` —— 提交前自检

```bash
python vaspflow.py check              # 检查当前目录
python vaspflow.py check d1 d2 d3     # 批量检查
```

检查项（`[✗ 致命]` 一律不要提交，`[! 提醒]` 建议改）：

| 项 | 说明 |
|---|---|
| **POTCAR / POSCAR 元素顺序** | VASP 只认 POTCAR 的类型编号，POSCAR 的名字会被覆盖。顺序不一致 → 能量照常收敛但体系是错的 |
| **POSCAR 名称行 vs 计数行** | 名字少写/写连（如 `FeCoO`）会让类型整体错位 |
| MAGMOM 展开后的个数 | 必须等于 NIONS（VASP 把整行 token 全算进去）|
| **f 元素加 U 的 LDAUL** | La–Lu / Ac–Lr 的 **LDAUU ≠ 0** 时 LDAUL 必须是 3（d 电子才是 2），否则 U 加错轨道；`LDAUL=-1` 且 `LDAUU=0` 表示该元素不加 U，属合法配置 |
| f 元素 LMAXMIX | **必须 6**；<6 直接判致命（`EDDDAV/ZHEGV` 失败常见原因）。含 f 区元素的 INCAR 生成/改写由 `smart_modify_incar` 自动补到 6（显式覆盖/禁用者除外）|
| 重复标签 | 后者生效，容易误判 |
| f 区元素默认数据 | 内置全部镧系/锕系（`core.F_BLOCK_ELEMENTS`）；`setup_magmom_and_u` 会为 f 区写 `LDAUL=3`（加 U 时）与默认 MAGMOM。f 元素的 U/MAGMOM 只是初始建议，请按氧化态和文献核对 |
| f 区 U 建议输出 | 检测到 f 区元素时，`setup_magmom_and_u` / INCAR 改写会自动打印 U 值设置建议（默认 Ueff/范围、是否通常需要 U、当前采用值）；同一进程内相同 f 元素组合只提示一次 |

`TaskSubmitter.submit_job` 在 `sbatch` 前会自动跑这套检查：有致命问题时**询问是否仍然提交**（默认否）。批量脚本里想跳过：

```bash
VASPFLOW_IGNORE_CHECK=1 python vaspflow.py cell
```

### `cell [dir]` · 别名 `i` —— 变胞弛豫（ISIF=3）

母版目录执行（需 `POSCAR`），交互顺序：

1. **是否开启自旋极化**（y/n）
2. **色散校正**（每种方法都可选，数值取自 VASP wiki 的 `IVDW`）

```
[*] 色散校正（vdW）——
      [0] 沿用母版 INCAR 的设置（默认）
      [1] 关闭色散校正                        IVDW = 0
      [2] DFT-D3 (Becke-Johnson 阻尼)         IVDW = 12   最常用，推荐
      [3] DFT-D3 (零阻尼)                      IVDW = 11
      [4] DFT-D2 (Grimme)                     IVDW = 1
      [5] TS (Tkatchenko-Scheffler)           IVDW = 20
      [6] TS/HI (迭代 Hirshfeld)               IVDW = 21
      [7] dDsC                                IVDW = 4
      [8] DFT-ulg                             IVDW = 3
      [9] MBD@rsSCS（多体）                    IVDW = 202
      [10] MBD@rSC/FI（多体）                  IVDW = 263
      [11] DFT-D4（外部包）                    IVDW = 13
      [12] libMBD（外部包）                    IVDW = 14
      [13] simple-DFT-D3（外部包）             IVDW = 15
      也可直接输入 IVDW 数值（如 12）或短名（d3bj / d3zero / ts / mbd / novdw）
```

3. 收敛参数（ALGO / NELM / NSW / EDIFF / EDIFFG / ISYM / LREAL / K-Spacing / IBRION）
4. 提交

命令行跳过提问：

```bash
python vaspflow.py cell --novdw        # 关闭
python vaspflow.py cell --vdw          # D3-BJ（IVDW=12）
python vaspflow.py cell --vdw=11       # 指定 IVDW 数值
python vaspflow.py cell --vdw=mbd      # 也接受短名：d3bj/d3zero/d2/ts/tshi/ddsc/ulg/mbd/mbdfi/d4
```

- 选「关闭」→ `IVDW`、`LVDW`、`LUSE_VDW`、`VDW_S6/S8/A1/A2/R0/RADIUS/C6/D` 全部注释
- 选具体方法 → 写 `IVDW = <值>`，并注释掉手写 vdW 参数（避免两套混用）
- 若母版是 **`GGA = PS`（PBEsol）** → 会提示冲突并**自动注释 IVDW**（PBEsol 与 IVDW 共存会让 VASP 报 "Only one functional" 直接退出）

> `geo` / `defect` 走同一个装配函数，默认 `vdw=None`（沿用母版），行为不变。

### `geo [dir]`
**执行**：母版目录执行；可给出目录名隔离输出。
**作用**：固定单胞几何优化。`ISIF=2`，固定晶格参数与体积，仅优化原子内部坐标。
**纯金属体系**：同上——只含金属元素时 `ISMEAR` 自动为 `1`，`SIGMA` 交互询问（默认 `0.2`）。

### `surf [dir]` · 别名 `surf_opt`
**执行**：**不带目录名时原位生成**（直接写在当前目录，不建 `surf/`）；带目录名才隔离输出到该目录。**交互式**（固定方式、K 点、LREAL/ENCUT）。源结构优先 **`POSCAR_surf`**，没有则回退 **`POSCAR`** 并校验真空层 ≥ 8 Å（体相会被拒绝）。
**作用**：表面平板模型定向固定与结构弛豫。自适应检测最大真空层指向轴，支持厚度区间选择性固定，自适应继承并对齐自旋与 Hubbard U。
**固定方式（两选一）**：
  - **`[1]` 按厚度区间（Å）**：原有逻辑，输入 `0 5` 之类，固定该厚度范围内的所有原子（相对底层最小坐标，含 −0.5 Å 容差）。
  - **`[2]` 按原子层数**：沿真空轴自动把原子聚成层（与本层首原子坐标差 ≤ 0.5 Å 归为同层，因此层内 buckling 不会被拆开、相邻层也不会被合并），打印每层的 z 范围与原子数，再由你输入 **N** —— 从最靠近底部的一侧固定第 1 层到第 N 层。回车默认 `1`。
**基底金属判定**：只看**被固定的那部分原子**（衬底）。若衬底元素全是金属，自动 `ISMEAR = 1`（Methfessel-Paxton）并**交互询问 `SIGMA`**（默认 `0.2`，回车即可）；若衬底含非金属（如 TiO₂ 的 O），保持模板原值不动。判定只看衬底的好处是"分子吸附在金属表面"也能正确识别（吸附分子不会被固定，不会把整体误判为非金属）。
**K 点**：随后单独询问 K-Spacing（默认 `0.04`，`0` = 单 Gamma），并把真空法向的 k 点自动折为 1。
**母版来源**：INCAR / vasp_slurm.sh / POSCAR 都按"当前目录 → 上一级 → 上两级"查找（`find_ancestor_file`，**当前目录优先**）。当前目录显式放置的 INCAR / KPOINTS / 作业脚本不会被上级同名文件覆盖；只有本地缺失时才向上继承。典型布局 `Mo/{INCAR,POSCAR,...}` + `Mo/001/{POSCAR}` 时，在 `001/` 里跑 `surf` 会继承 **`Mo/INCAR`**，并打印实际来源路径。
**LREAL / ENCUT**：再各问一次，`LREAL` 默认沿用母版（母版没有则 `Auto`）；`ENCUT` 默认取本目录 `POTCAR` 的 `1.3 × max(ENMAX)`（读不到才退回母版值），输入数字即覆盖。
**产出**：`surf/POSCAR`（带 `Selective dynamics`，底层 `F F F`、其余 `T T T`）、`INCAR`（`ISIF=2`、`ISYM=0`、`LDIPOL/IDIPOL` 自动指向真空轴）、`KPOINTS`（真空法向 k 点折为 1）、`vasp_slurm.sh`。

### `adsorb [outdir]` · 别名 `ads`
**执行**：在**已含吸附分子**的模型目录执行（读 `./POSCAR`，没有则向上查找）。**交互式**。默认在当前目录下按距离建子目录 `d2.00/`、`d2.10/`…；给出输出目录名则全部生成在其下。
**作用**：吸附构型**距离扫描**。固定基底（按层数），可选固定整个分子或分子中的指定原子，再按一串「分子参考原子到基底表面的距离」生成一批构型，批量提交结构优化。
**交互顺序**：
1. **组成识别确认** —— 基底元素 = 最底层元素集合；分子 = 其余原子（基底与分子共元素时也能靠「高于基底顶面」区分）。打印基底原子数、分子原子标签（`O1`/`H1`/`H2`）与基底表面参考面高度；
2. 固定基底底部层数 N（层检测同 `surf`）；
3. 分子处理：`[0]` 不固定 / `[1]` 固定整个分子（默认）/ `[2]` 只固定指定原子 —— 选 `2` 时列出分子内元素与全部原子标签，可输入 `O1` 或 `O1 H1`；
4. **距离基准原子**：选了固定原子就用其中最低的那个，否则用分子中最低原子；打印它到表面的当前距离；
5. 目标距离序列：`2 3.5 0.1`（范围+步长）、`2,2.1,2.5`（手写列表）、`2.0`（单点）；
6. 色散校正：`[0]` 不开 / `[1]` `IVDW=11` D3-BJ（默认）/ `[2]` `IVDW=12` / `[3]` `IVDW=21` / `[4]` `IVDW=20`；
7. `LREAL`（默认沿用母版）、`ENCUT`（默认 POTCAR 推荐 `1.3×max(ENMAX)`）；
8. 是否立即批量提交。
**几何处理**：分子按**刚性平移**（内部相对位置不变）使参考原子恰好落在目标距离；基底原子不动；POSCAR 带 `Selective dynamics`（基底与指定分子原子 `F F F`，其余 `T T T`）。
**继承**：`INCAR`/`KPOINTS`/`POTCAR`/`vasp_slurm.sh` 都从当前目录向上找母版。`INCAR` 继承全部参数后覆写 `ISIF=2`、`IBRION=2`、`NSW=500`、`EDIFF`、`EDIFFG`、`ISYM=0`、`LREAL`、`ENCUT`、`LDIPOL=.TRUE.`+`IDIPOL=真空轴`、`IVDW`；基底全金属时自动 `ISMEAR=1` 并交互确认 `SIGMA`（只问一次）。
**产出**：`<输出根>/d<dist>/` 系列，每个含 `POSCAR`/`INCAR`/`KPOINTS`/`POTCAR`/`vasp_slurm.sh`，并按需批量 `sbatch`。

### `adsorb [outdir]` · 别名 `ads` —— 吸附构型距离扫描

**执行**：在含吸附分子的目录执行（优先读 `CONTCAR`，没有则用 `POSCAR`）。

**基底/分子怎么分** —— 按**层原子数的周期**判定（基底沿 z 是周期排列的）：

1. 沿真空轴分层，得到每层原子数，例如 `8,8,8,8,8,1,2`；
2. 从底部起找最长的**周期前缀**（周期 1/2/3…，至少重复两个完整周期，允许 ±20% 偏差）：
   - `8,8,8,8,8` → 周期 1
   - `6,4,6,4,6,4` → 周期 2（交替层）
3. 前缀之后往上的原子**全部是分子** —— 吸附物破坏了周期性。

判据不依赖层间距（bcc(110) 的 2.1 Å 层间距、台阶面都没问题），也不依赖元素（H₂O/TiO₂ 共用的 O 也能正确归到分子）。判定结果会打印出来，并问一句"分子识别是否正确？"：

```
[+] 组成识别：
    • 基底元素   : V
    • 层原子数   : 8,8,8,8,8,1,2   （基底 5 层：8,8,8,8,8，周期 1）
    • 基底原子数 : 40
    • 分子原子   : 3 个  ->  O1(z=10.64Å), H1(z=11.23Å), H2(z=11.23Å)
    • 基底表面参考面: Z = 8.639 Å（基底顶层平均）
```

**识别错了怎么办**：回答 `n`，然后二选一

```
  [?] 分子包含哪些原子: O H          ← 给元素：只挑基底顶层之上的同种原子
  [?] 分子包含哪些原子: O1 H1 H2     ← 给精确标签：按元素各自编号，不做高度过滤
```

标签沿用 `atom_labels` 的全局编号（`V1..V40`、`O1`、`H1`、`H2`），脚本会先列出"基底顶层之上的原子"供参考。

### `cont [dir]` · 别名 `restart`
**执行**：在**已算完的计算目录**内执行。
**作用**：无损接续计算。提取 `CONTCAR` 转成 `POSCAR`，继承已收敛的 `WAVECAR`/`CHGCAR` 并配置热启动标签。

### `defect [dir]`
**执行**：母版目录执行，**交互式**（选择缺陷/掺杂元素、扣除数量、是否随机乱序与随机种子）。默认收纳到 **`defect/`**；给出 `dir` 时三种造样模式（含位点能量引导模式）都输出到该目录，母版仍从当前目录读取。
**作用**：缺陷/掺杂与梯度剥离高通量引擎。支持 Spglib 空间群位点反演、链式梯度剥离与随机种子可复现乱序；全量深度继承母版收敛参数，并按**扣除原子数升序**批量提交。
**产出**：`defect/<subdir>/` 系列；其子目录名通常形如 `Na15_del1`（元素 + 剩余数 + `_del` 扣除数）。

### `sym [dir]`
**执行**：在含 `POSCAR` 的目录执行（读 `POSCAR`，**不读** `CONTCAR`）；默认收纳至 **`./sym/`**，可给出目录名改写。交互问 `symprec`（默认 0.01）。
**作用**：晶体空间群与 Wyckoff 位点深度解析。流式反演点阵对称性及原子点群；支持**防 SCF 震荡的不等价点位**定向造样。
**只读模式**：不造样时**不写任何文件**，只打印空间群符号/编号/晶系与逐原子 `Atom_ID | Wyckoff | 点群对称性 | 分数坐标` 表。
**造样模式（交互选 `1` 或 `2`）**：
- **`1` 单点位**：每个不等价位点各造一个（空位 `Fe1_vacancy` 或替换 `Fe1`），可用"组内第几个原子"控制等价位点取样。
- **`2` 共掺枚举**：选中后再选枚举方式。
  - **`2-1` 分步取代（默认，推荐）**
    1. 选母体元素 → 打印不等价位点及每个位点的全部等价原子；
    2. 桥接约束：桥接元素（默认 `O`）、`M–桥接元素` 键长上限（默认 `2.4 Å`）；
    3. 输入置换元素（1–3 个）；
    4. 枚举：`元素1` 铺到**每个不等价位点**，`元素2..n` 依次放到与**前一个**位点由桥接元素相连的原子上；再叠加**元素全排列（含互换）**；
    5. 候选数 = Σ(每个不等价位点的桥接链数目) × `m!`。例：3 个不等价 Fe、每个各有 2 个 O 桥连伙伴、掺 2 个元素 → 3×2×2 = **12 个候选**；
    6. **判重（两道）**：
       - **对称性判重**：用**母体**结构的全部对称操作（含纯平移，即超胞镜像）比对"哪些原子被换成什么"，等价者只留一个，其余标 `[=] … 与 … 等价` 后剔除；
       - **POSCAR 逐字节判重**：建目录后再比 `POSCAR` 文本，完全相同的删除后建的那个；
       - 最后打印一行汇总：`候选 12 -> 对称性剔除 N -> POSCAR 重复剔除 M -> 最终 K`，并给出每个不等价类的**等价写法数**（如 `候选 32 -> 不等价 8（每类 4 种写法）`）；
       - ⚠️ **判重必须用母体的群，不能用掺杂后的群**：掺杂只改元素、不改坐标，因而 `G_doped ⊆ G_parent`；掺杂后多半是 **P1**，用它判重等于不判。若程序提示"只找到恒等操作"，说明你给的是**已掺杂**结构，请改用母体（未掺杂）POSCAR；
       - `symprec` 默认 `0.01`，仅当只找到恒等操作时自动放宽到 `0.05` 并明确打印"已放宽"；
    7. 确认后建目录，可选一键批量提交。
  - **`2-2` 团内全排列**
    1. 选母体元素；
    2. 桥接约束：额外选连通模式（`1` 链式＝相邻两对都要有桥；`2` 全连接＝任意两对都要有桥）；
    3. 选团大小 `k`，或**直接输入原子编号**（多个，或只给第一个——只给一个时会列出与它桥接相连的全部母体原子，你再挑 0–2 个）；
    4. 按团内两两距离给出 Top-N 候选团（标注桥接关系如 `O: 19-23(via 20)`），也可按编号自选；
    5. 输入置换元素，做 `C(k,m) × m!` 完全枚举，再按桥接约束剔除（会打印剔除了哪几种）；
    6. 确认后建目录，可选一键批量提交。
  - 两种方式的共同点：
    - 桥接**只认同种母体元素**——指定 `Fe` 就是 `Fe–O–Fe`，`Fe–O–P`、`Fe–O–Na` 这类混搭一律不算；
    - 目录名统一为 `p01_Al@17_Gd@18/`（`元素@原子编号`，1-based）；
    - 与原位点元素相同的方式会被标注；若全部方式都是"无变化"，则一个目录都不建；
    - 批量提交的等价手动命令会一并打印，方便你稍后自己跑。
**产出**：每个构型目录内含重排后的 `POSCAR`（元素块连续，新元素紧随被替换元素之后）、继承母版并改写过的 `INCAR`（ISPIN/LDAU/AMIX 沿用母版策略）、`KPOINTS`、`vasp_slurm.sh`，以及 `vaspkit 103` 生成的 `POTCAR`（无 vaspkit 时只提示、不中断）。两种造样模式在结束时都可以**一次性批量提交**所有构型（走 `TaskSubmitter.submit_batch`，`--no-submit` 同样生效），也可以选择只建目录稍后自己 `sbatch`。

**f 区元素交互建议**：检测到 f 区元素时，会按具体元素打印 U 值设置建议（La/Lu 通常不需要 U；Ce/Eu/Yb 通常建议 U 或 HSE06；其他开壳镧系/锕系给出参考 Ueff 与默认值/当前采用值），并询问一次是否将 `LREAL` 设为 `.FALSE.`（CLI 交互模式、同一进程只问一次，选中后写入所有后续生成的 INCAR）。注意 `PREC` 的合法值是 `Normal/Accurate/...`，不是逻辑值；需要关闭实空间投影时应改 `LREAL = .FALSE.`，不是 `PREC = .FALSE.`。

**报告与已有目录复用**：造样结束后会在母目录 `<dir>/` 中生成 `SYM_REPORT.txt`（初始为进度报告）。再次执行 `python vaspflow.py sym <dir>` 且该目录已存在时，不要求当前目录有 POSCAR，也不会重新造样/提问，而是检查该目录内已有构型子目录（含 `INCAR/POSCAR` 等）：
- 计算全部结束且报告已是最新 → 打印报告并提示“计算任务与报告都已完成”；
- 计算全部结束但报告缺失/过旧 → 在目录内生成/刷新报告，表中列出各构型状态、TOTEN、E(sigma->0)、离子步与组分，给出最稳定结构（TOTEN 最低），并复制其 `CONTCAR` 为 `STABLE_CONTCAR`；
- 计算尚未全部结束 → 刷新进度报告并提示稍后重跑。
报告以末尾 `[REPORT_STATUS] COMPLETE/INCOMPLETE` 标记完成状态；`STABLE_CONTCAR` 仅在计算全部完成后生成。判定与 `conv status/sym_energy` 一致：以 `core.inspect_dir` 的 `完成(收敛)`/正常收尾为准；能量取最后一次 `FREE ENERGIE` 的 TOTEN，只有已结束且能读到 TOTEN 的构型参与排名，不同组分/ENCUT 仅作提示。

---

## 🔥 MD 模块 — 分子动力学、热力学退火与阿伦尼乌斯扩散

### `aimd [dir]`
**执行**：母版目录执行，**交互式**（可切除特定原子构建缺陷初态、确认系综与时间步长）。
**作用**：常规定温分子动力学控制台。自动重置自旋 `MAGMOM`，配置 `NVT` 系综与时间步长。

### `aimd gradient [dir]` · 别名 `aimd grad`
**执行**：`python vaspflow.py aimd gradient [dir]`，**交互式**（元素种类、步长、随机种子）。
**作用**：可复现随机接续梯度脱出高通量中心。按指定种子严格递进缺损，继承母版 INCAR 泛函，统一下发动力学参数。

### `aimd dp [dir]` · 别名 `aimd nn` / `aimd dp_gen`
**执行**：`python vaspflow.py aimd dp [dir]`。
**作用**：神经网络力场（NN/DP）高通量造样矩阵。**多浓度 × 各浓度多组独立无序构型 × 多温区**的笛卡尔积采样。
**产出**：目录格式为 `c浓度_s构型_温度K`。

### `arrhenius [dir]` · 别名 `arr` / `aimd arrhenius`
**执行**：母版目录执行，**交互式**（温度区间与步长，会校验 `T_step>0`、`T_min<=T_max` 且温区数不超过上限）。
**作用**：阿伦尼乌斯公式多温区扩散激活能流水线。第一阶段自动随机缺陷造样并在 `opt/` 执行优化，**后台守护监听收敛后**全自动生成指定温区工作区并批量下发 AIMD 动力学任务。

### `anneal [dir]`
**执行**：母版目录执行；可给出目录名隔离输出。
**作用**：升温熔融-降温退火全自动控温流水线。后台静默双阶段自动衔接。
**产出**：连续拼接轨迹 `XDATCAR_anneal` 与热力学大表 `AIMD_THERMO.dat`。

---

## 🔋 VOLT 模块 — 开路电压与晶格形变后处理分析

### `volt [dir]` · 别名 `voltage` / `voltage_calc`
**执行**：`python vaspflow.py volt [dir]`；**默认分析 `defect/`**。也接受 `volt calc [dir]`（`calc` 会被自动剥离）。
**相目录与返回码**：子相扫描 `dir/`；母相优先读当前目录的 `CONTCAR` + `OUTCAR`，当前目录缺失时回退读取 `dir/` 中的母相并打印来源。目录不存在、扫描不到候选相或有效收敛相不足 2 个时打印原因并返回非零退出码。非交互运行（stdin 关闭/管道）时交互提问采用默认值。
**作用**：脱嵌理论电压台阶与晶格演化求解。自动扫描并比对母相与子相收敛资产，**自动跳过未收敛子目录**。
**产出**：晶格形变大表 `LATTICE_PARAMETERS.dat`、理论开路电压曲线 `VOLTAGE_PROFILE.dat`，以及骨架配位多面体 Baur 畸变指数/体积演化大表。

---

## 🧭 NEB 模块 — 过渡态橡皮筋能带寻径

### `pack [dir...]` —— 指定目录打包，其余不受影响

```bash
python vaspflow.py pack                 # 打包当前目录
python vaspflow.py pack systemA           # 只打包 systemA
python vaspflow.py pack systemA systemB     # 分别独立打包 A、B，其它目录完全不动
python vaspflow.py pack A B --depth=2 --name=LOCPOT --list
```

多个文件夹时逐个独立扫描、独立生成压缩包，互不影响；未指定的目录不会被读取或修改。

- 多层级选择文件时，用**表格**展示：首列是序号，之后每个层级一列，单元格 `2/2` 表示该层 2 个目录里都有此文件，`-` 表示该层没有；
  可输入**序号**（`1 3`）、**区间**（`2-5`）、**文件名**或 `all`。

```
[*] 可选文件（每层一列，数字=该层有几个目录含此文件，- 表示没有）：
     #  文件            depth 0    depth 2
  --------------------------------------
     1  CHGCAR            1/1        2/2
     2  INCAR               -        1/2
     3  POSCAR              -        2/2
```

- 压缩包名**带上被指定的文件夹名**：`pack CeO3_v2` → `CeO3_v2_CHGCAR_depth0.tar.gz`；不带目录（打包当前目录）时无前缀。
- 压缩包输出到**执行命令时的当前目录**。
- 扫描层级包含 `depth 0`（体系目录自身），因此 `CeO3_v2/CHGCAR` 这类文件可选。
- **每一层级都会列出**（`depth 0` 体系目录自身、`depth 1..5` 各级子目录），即使该层只有 1 个目录、或里面只有子目录没有文件；表格里该列显示 `-` 即可。
- 若想收紧（只列 ≥N 个目录的层级），可用 `--min-dirs=N`。

### `neb`
**执行**：母版目录执行，**交互式**（自选 Linear / IDPP 插值算法）。
**作用**：NEB 全自动一键流水线。串联 `neb1` 与 `neb2`，后台静默双重守护。
**产出**：势垒报告及轨迹。

### `neb multi` · 别名 `neb chain`
**执行**：`python vaspflow.py neb multi`，**交互式**（指定迁移原子与多位点顺序）。
**作用**：多段连续跃迁 NEB 流水线。A → B → C… 多位点智能解耦、链式串联多段寻径；当连续 10 步能垒波动 < 0.002 eV 时**自动早停**并推进下一段。
**产出**：长程轨迹 `POSCAR_traj_all` 与 `MULTI_NEB_REPORT.txt`。

### `neb` 的断点续算与资源控制

- 若 `neb/` 下**已有** `IS/`、`FS/`：不再生成端点、不再提交弛豫，直接校验两端是否收敛；
  收敛则把旧 `path/` 备份为 `path_bak_<时间戳>` 并按当前两端结构**重建 path**；未收敛则终止并提示提高 NSW。
- 建 path 前会按服务器配置给出 **CPU / GPU / 内存** 推荐并允许修改：

```
[*] 节点资源: gpu-node  128 核, 8 × GPU, 内存 1007 GB
    NEB 每个作业跑 IMAGES=5 个可动像：ntasks 必须是 5 的整数倍，且 ntasks × cpus-per-task ≤ 128
  [?] 使用几张 GPU (1-8, 回车默认 5): 5
  [?] 每个 rank 的 CPU 线程数 (回车默认 25 = 128 核 / 5): 25
  [?] 内存 (GB, 回车默认 855 = 节点 1007 GB × 85%): 855
  [√] 本次配置: ntasks=5, --cpus-per-task=25, --gres=gpu:5, --mem=855G
```

### NEB 的资源分两组设置

`neb` 与 `neb multi` 都会**先后询问两组** CPU/GPU：

```
[*] ① 端点结构优化（IS / TS_n / FS 的弛豫）
  [?] 使用几张 GPU (1-8, 回车默认 2): 2
  [?] 每个 rank 的 CPU 线程数 (回车默认 64): 32
  [√] 结构优化: --gres=gpu:2，--cpus-per-task=32

[*] ② 过渡态 NEB 路径（每个作业跑 IMAGES=5 个可动像）
  [?] 使用几张 GPU (1-8, 回车默认 5): 5
  [?] 每个 rank 的 CPU 线程数 (回车默认 25): 25
  [√] 过渡态  : --gres=gpu:5，--cpus-per-task=25（ntasks=5，5 × 25 = 125 核）
```

两组互不影响：端点目录（`IS/`、`TS_n/`、`FS/`）按①重调，路径目录（`*_path/`）按②重调。

### `neb`（自动 NEB）的收敛门禁

`neb [NEB目录]` 的端点搜索顺序（明确、不静默）：

1. 给了位置参数 → 用它作为 NEB 目录（如 `neb neb2` 会创建/使用 `./neb2/`）
2. 当前目录含 `IS/`、`FS/` → 就地执行
3. 只有 `neb/` 里含 `IS/`、`FS/` → **询问**：`y` 用 `neb/`；`n` 退出，并提醒用 `neb <目录名>` 指定
4. 都没有 → 新建 `./neb/`

`neb` 会先提交 IS / FS 两个弛豫作业，等它们结束后**再校验是否真正收敛**：

- 两端都出现 `reached required accuracy` → 插值建路径、提交 NEB
- 任一端缺失 `CONTCAR` / `NSW` 用完仍未收敛 / 无收敛标记 → **终止**，不提交 NEB，
  日志给出 `[门禁终止]` 与处理建议（提高 NSW 重跑该端点）
- 确需强行继续：`export VASPFLOW_NEB_FORCE=1`

### `neb multi [dir]` · 别名 `neb chain` —— 多段连续迁移

在母版目录（含 `POSCAR`/`CONTCAR`、`INCAR`、`vasp_slurm.sh`）执行：

```bash
python vaspflow.py neb multi              # 输出到 ./neb_multi/
python vaspflow.py neb multi my_neb       # 自定义目录名
python vaspflow.py neb multi --name=my_neb
```

**所有产物都在 `neb_multi/` 内**，母版目录不再被 IS/TS/FS 污染：

```
neb_multi/
├── IS/  TS_1/  TS_2/  FS/      各端点构型与计算
├── path_.../                    各段 NEB 计算域
├── multi_neb_daemon.log         守护日志
├── MULTI_NEB_REPORT.txt         最终报告
└── POSCAR_traj_all              缝合后的长轨迹
```

母版文件（`CONTCAR`/`POSCAR`、`INCAR`、`vasp_slurm.sh`、`OUTCAR` 的 FFT 网格）从**上一层**读取，产物写到子目录。

**断点续算**：若 `neb_multi/`（或执行目录）里已经存在 `IS` / `TS_n` / `FS` 目录，`neb multi` 不再重新生成、也不重复提交，而是按已有目录列出现状（已收敛 / 有 CONTCAR 未收敛 / 无 CONTCAR），只对**两端都已收敛**的分段建路径；某段端点未收敛则跳过该段并在报告里列出。

**收敛门禁**：守护进程会等每个端点出现 `reached required accuracy` 才开始插值建路径。若某端点用尽 `NSW` 仍未收敛，流水线**直接停止**并提示提高 `NSW` 重跑；确需强行继续可设 `export VASPFLOW_NEB_FORCE=1`。

### NEB 的核数与 GPU 分配

一个 NEB 作业里有 **IMAGES + 2** 个构型（两个端点 + 中间像）。VASP 把 MPI rank 均分给这些构型，
所以：

- `--ntasks-per-node` 要设成 **构型数 × 每构型 rank 数**（工具会自动对齐成整数倍，且至少等于构型数）
- GPU 数建议 ≥ 构型数，让每个构型用一张卡：`--gres=gpu:<构型数>`
- `--cpus-per-task` 是每个 rank 分到的核（OpenMP 线程）

`neb multi` 支持 `--images=N`（中间像数，默认 5；也可用 `--n-replicas=R`，N=R-2）。
未给出时，若已有 `*_path/INCAR` 则沿用其中的 `IMAGES`。

`neb multi` 启动时会**检测节点 CPU/GPU**，让你选择用几张 GPU、每 rank 多少 CPU 线程，并把已有（以及新生成）的 `*_path/vasp_slurm.sh` 自动改成合适配置：

```
[*] 节点资源: gpu-node  64 核，8 × A10
  [?] 使用几张 GPU (1-8, 回车默认 7): 7
  [?] 每个 rank 的 CPU 线程数 (回车默认 9 = 64 核 / 7 构型): 8
  [√] 本次配置: 每构型 1 rank，--gres=gpu:7，--cpus-per-task=8
    [√] IS_TS_1_path/vasp_slurm.sh -> ntasks=7, cpus-per-task=8, gres=gpu:7
```

推荐关系（工具按此计算默认值）：

| 项 | 规则 |
|---|---|
| `--ntasks-per-node` | **必须是 `IMAGES` 的整数倍**（实测：VASP 把 rank 分给 IMAGES 个可动像，端点由主 rank 处理）；给 `IMAGES+2` 会报 `M_divide: can not subdivide N nodes by 5` |
| `--gres=gpu:N` | N ≤ 构型数；N = 构型数时每像独占 1 卡，N 小时多像共享 |
| `--cpus-per-task` | = ⌊节点核数 / ntasks⌋；**`ntasks × cpus-per-task` 必须 ≤ 节点核数**（超了作业会一直 `PD` 且 `REASON=PartitionConfig`，例如 5×32=160 > 128 核）|

例：`IMAGES = 5` → 7 个构型，单节点 8 卡 A10：

```bash
#SBATCH --nodes=1
#SBATCH --ntasks-per-node=7
#SBATCH --cpus-per-task=8
#SBATCH --gres=gpu:7
```

`mpirun -np 7 vasp_std` → 每构型 1 rank、1 卡、8 线程。

> 若 `--ntasks-per-node` 小于构型数（例如只有 2），VASP 无法给每个像分配 rank，会报错或退化成串行。

### `neb1`
**执行**：母版目录执行，**交互式**（指定迁移原子与目标占据空位）。
**作用**：智能缺陷初末态切片衍生。
**产出**：原地衍生 `IS/` 与 `FS/` 初始构型。

### `neb2 [dir]`
**执行**：可给出目录名；`n_replicas` 需 ≥ 3。
**作用**：跨周期智能路径插值与算力对齐。支持初末态 MIC 位移拓扑诊断，消除跨周期边界撕裂，自适应对齐并行核数与 `IMAGES`。

### `neb3`
**执行**：母版目录执行。
**作用**：过渡态链式无损续算空间构建。从已有镜像中提取演化构型并重构自旋/DFT+U 资产。
**产出**：`path_restart/`。

---

## 📊 CONV 模块 — 多维数据矩阵监控中心

### `status [dir]` · 别名 `conv_status` / `done` / `check`
**执行**：在**容器目录**（如 `defect/`、`sym/`、`H2O/`）执行，扫描其下一层子目录；给目录名则扫描该目录。
**作用**：批量检查「一个系列文件夹是否算完」，不依赖目录名，只看 VASP 自己的输出标志。
**判定依据**：
| 标志 | 位置 | 含义 |
|---|---|---|
| `reached required accuracy` | `OUTCAR` | **结构弛豫收敛 = 真正算完** |
| `General timing and accounting` | `OUTCAR` | VASP 正常跑完（含单点）|
| `Job finished at` | `vasp.log` | 作业脚本正常结束 |
**五种状态**：`✓ 完成(收敛)` / `! 结束未收敛`（NSW 用完、单点、或 EDIFFG 过严）/ `▶ 运行中` / `✗ 异常中断`（超过 30 分钟无更新）/ `○ 未开始`。
**输出**：每个目录的状态、最后能量 `F`（eV）、离子步数、备注；末尾给出完成率、仍在运行的目录、需要处理的目录，以及可直接执行的 `sbatch` 命令。
**参数**：
- `-r` / `--recursive`：递归扫描（例如 `sym/Fe1/dos` 这种嵌套）
- `--depth=N`：扫描 N 层（默认 1）
- `--pending` / `-p`：只列未完成的
- `--csv`：输出 CSV，便于二次处理
- `--stale=分钟`：判定"异常中断"的无更新阈值（默认 30）
**返回码**：全部完成返回 `0`，否则 `1` —— 可直接用于脚本判断。
```bash
cd ~/vasp/nfpp
python vaspflow.py status defect              # 检查 16 个缺陷构型
python vaspflow.py status sym -r --pending    # 递归、只看没算完的
python vaspflow.py status H2O --csv > st.csv
```

### `neb_energy [n]` · 别名 `energy`
**执行**：在 NEB 根目录执行；`n` 为**滑动采样步长**，默认 `15`。
**作用**：势垒收敛大表与滚动统计面板。以初末态为基准流式提取各步正向能垒 Ea(fwd) 与逆向能垒 Ea(rev)。

### `neb_force [f_tol]` · 别名 `force`
**执行**：在 NEB 根目录执行；可选给出力收敛阈值 `f_tol`。
**作用**：原生解析各镜像 `OUTCAR` 受力收敛，输出全路径梯度力学收敛大表。

### `neb_traj` · 别名 `traj`
**执行**：在 NEB 根目录执行，无参数。
**作用**：真实优化路径轨迹无损熔炼。消除周期性边界断裂与跳跃。
**产出**：可直接在 VESTA 中播放动画的轨迹文件 `POSCAR_traj`。

### `sym_energy [dir]` · 别名 `symen` / `defect_energy`
**执行**：在 `sym/` 这类**母容器目录**执行（每个一级子目录 = 一种掺杂/缺陷构型），无参数；也可给出目录名。**纯分析，不提交作业、不改任何输入文件**。
**作用**：逐个读取子目录 `OUTCAR` **最后一段** `FREE ENERGIE OF THE ION-ELECTRON SYSTEM (eV)`，取 `free energy TOTEN` 与 `energy(sigma->0)`，汇总成**一张总表**（与子目录名一一对应，**不分组**），并指出**能量最低**的构型。缺 `OUTCAR` 时回退 `vasp.log` / `vasp_*.out`。
**表格**：`Rank | 子目录 | 组分 | TOTEN (eV) | 离子步 | 状态`（按 TOTEN 升序；不设 ΔE 列，需要时用首行减该行即可）。
**收集 CONTCAR 并归档**：把各子目录的 `CONTCAR` **复制**到 `<目录>/CONTCARs/<子目录名>_CONTCAR`（与各子目录同级，供 VESTA 逐个打开对比；原始文件不动；内容未变则不重写）。两份报告也写进 `CONTCARs/`，随后整目录打成 `<目录>/CONTCARs_results.tar.gz`（有 `pigz` 则并行压缩）并**删除 `CONTCARs/`**；**打包失败则保留目录并如实提示**，不谎报已删除。查看报告：`tar -xzOf CONTCARs_results.tar.gz CONTCARs/SYM_ENERGY_REPORT.txt | less`。
**比较口径（重要）**：
  - 只有正常收尾（OUTCAR 含 `General timing and accounting`）的结果参与排名；被杀的作业最后一次 SCF 能量是半成品，会单独列出，**不会**被误当成"能量很低"而当选。
  - 状态列区分 `完成` / `未正常收尾` / `达步数上限未收敛`（离子步数由 `free energy TOTEN` 出现次数统计，静态单点计算本来就没有 `reached required accuracy`）。
  - 组分与 `ENCUT` 只作**提示列**：总能量不含化学势基准，不同组分或不同截断能的能量严格来说不可直接相减；检出多种组分或不同 `ENCUT` 时会告警。
**产出**：`<目录>/CONTCARs_results.tar.gz` —— 内含 `CONTCARs/<子目录名>_CONTCAR`（各构型结构）＋ `CONTCARs/SYM_ENERGY_REPORT.txt`（人读总表 + 能量最低构型 + 口径说明）＋ `CONTCARs/SYM_ENERGY_REPORT.dat`（机读，列：`name composition toten_eV esigma0_eV n_steps status`）。解包后目录即 `CONTCARs/`；扫描时该目录不会被当成构型。

---

## 🔬 ESC 模块 — 电子结构特性分析

### `bader [dir]`
**执行**：在**已算完并带有 `CHGCAR`** 的计算目录执行；默认子目录 `bader/`。若缺 `CHGCAR` 会直接报错退出。
**作用**：自动化网格常规 Bader 价电子电荷布居拓扑拆解（本地直接调用 `bader` 可执行文件，**不提交 Slurm**）。
**产出**：`bader/ACF.dat`，以及融合 POTCAR 价电子数（ZVAL）后的 9 列精细报告 `bader/bader.out`。

### `bader batch`
**执行**：三种位置均可——
1. 在 `defect/` **内部**执行；
2. 在 `defect/` 的**同级**执行（自动进入 `./defect/`，避免把同级的 `bader/`、`elf/` 等满钠结果目录误当成待处理子目录）；
3. 显式指定容器：`python vaspflow.py bader batch <文件夹名> [--label=列名] [--force]`（该文件夹下的子目录名**不必**是 `Na15_del1` 形式，执行逻辑完全一致）。

**作用**：批量 Bader。逐子目录校验 `CHGCAR`，**缺失即跳过并报"缺少 CHGCAR 文件"**；随后在后台守护进程内**本地顺序**执行 bader 引擎。
**目录筛选**：容器里跟本轮计算无关的目录不会被当成"缺资产的待算目录"来报 —— 本工具自己的输出目录（`bader/`、`bader_vtst/`、`elf/`、`dos/` …）以及不含任何 VASP 标记文件（`OUTCAR`/`CONTCAR`/`POSCAR`/`INCAR`/`CHGCAR`/`WAVECAR`）的目录，会被单独列为 `• 非计算目录(已忽略)`，不计入 Skipped。
**幂等（不重复计算）**：某子目录若已存在 `<subdir>/bader/bader.out`（判据就是本轮要归集的那个产物；`ACF.dat` 只是它的来源），则**跳过计算、只做归集与汇总**——所以"补算缺的那几个 + 重新整理总表"直接再跑一次 `bader batch` 即可。此时即使该子目录的 `CHGCAR` 已被清理，它仍会被算作就绪（因为它有结果、只差归集）。加 `--force` 可强制全部重算。
**归集**：结果**复制**到 `<容器>/bader/<子目录名>/`（`bader.out` + `ACF.dat`；必须分子目录，因为各目录产物同名）。**各子目录内的 `bader/bader.out`、`bader/ACF.dat` 原样保留**——它们既是上面那条幂等判据，也方便逐个回看；这也与 `dos`/`elf`/`chgspin` 保留中间目录的约定一致。
**汇总**：额外生成 ZVAL-CHARGE 大表 `<容器>/bader/bader_ZVAL_CHARGE.dat`：
  - 第一行 = 列名，第一列 = 元素符号，其后每行一个原子；
  - 第二列 = **满钠参考态**（取自容器同级的 `bader/bader.out`）；
  - 其后的列按扣除数升序（`del1`、`del2`…；`del_1`/`del-1` 也识别）；
  - 满钠列名**优先从子目录命名反推**（`Na15_del1` → `Na16_del0`，即名字中的计数 + 扣除数，使满钠列与各缺陷列处于同一数字体系；命名互相矛盾时取最大值并告警）；反推不出时退回"元素依据实际内容判定（子目录命名 → 结构比对 → 碱金属，**而非第一个元素**）+ 原子数取容器同级的 `CONTCAR`/`POSCAR`"；
  - **行按 `(元素, 该元素内序号)` 对齐**，不按绝对行号：缺陷系列每扣掉一个原子，其后所有原子的行号都会前移，按行号拼列会让未参与扣除的元素错位（逐步扣 Na 时，P 与 V 的值会被摆到 P 行上）。按元素内序号对齐与"扣了几个"无关，也不受各目录 `POSCAR` 元素块顺序不同的影响；
  - 某一列缺该原子（如 `Na17_del1` 没有第 18 个 Na）时，该格留空白；某列多出的新元素会追加成新行，不会丢原子；可用 `--label=<列名>` 强制指定满钠列名。
**原子集合差异**：日志会逐列给出它相对满钠参考列的原子增减（如 `Na17_del1 相对参考列的原子集合差异: 少 Na×1`），便于一眼核对扣的是不是预期元素。
**收尾**：打包 `<容器>/bader_results.tar.gz` → 删除临时归集目录 `<容器>/bader/`（各子目录内的 `bader/`、`dos/` 等中间目录及其产物全部保留）。
**日志**：`<容器>/bader_daemon.log`。

### `bader_vtst [dir]`
**执行**：在计算目录执行；默认子目录 `bader_vtst/`。**前置**：需 `CHGCAR`（缺则退出）。
**作用**：全电子 VTST-Bader 高精电荷拆解。自动识别 `AECCAR0`/`AECCAR2` 资产；缺失时自动部署 `LAECHG=.TRUE.`、`NSW=0`、锁定原网格与波函数热启动的静态作业并**提交 Slurm**，实时监听收敛后调用 `chgsum.pl` 融合核心电荷，再以 `CHGCAR_sum` 为参考跑 bader。
**产出**：`bader_vtst/CHGCAR_sum` 与 9 列精细报告 `bader_vtst/bader.out`。

### `bader_vtst batch`
**执行**：与 `bader batch` 相同的三种位置、`--label=` 与 `--force` 参数。
**作用**：逻辑与 `bader batch` 一致，但先**并发提交**各子目录的 LAECHG 自洽作业，守护等待**全部**收敛后再逐个执行 `chgsum.pl` + `bader -ref` 并归集。
**幂等（不重复提交）**：某子目录若已存在 `<subdir>/bader_vtst/bader.out`，则**不再提交作业、也不再重做后处理**，只做归集与汇总——省下的是实打实的队列时间。加 `--force` 可强制全部重新提交。控制台与日志都会列出复用名单（`[=] 其中 N/M 个已存在 bader.out…`），不会静默少算。
**归集**：**复制**到 `<容器>/bader_vtst/<子目录名>/`，各子目录内的 `bader_vtst/bader.out`、`bader_vtst/ACF.dat` 原样保留。
**产出**：`<容器>/bader_vtst/<subdir>/`、ZVAL-CHARGE 汇总大表与 `bader_vtst_results.tar.gz`。

### `elf [dir]`
**执行**：在计算目录执行；默认子目录 `elf/`。
**作用**：建立电子定位函数静态分析子目录（`LELF=.TRUE.` 环境一键切换并通过统一接口派发）。
**产出**：`elf/` 下的 VASP 输入与提交脚本；计算完成后得到 `ELFCAR`。

### `elf batch`
**执行**：与 `bader batch` 相同的三种位置与 `--force` 参数。
**幂等（不重复提交）**：某子目录若已存在 `elf/ELFCAR`，则**不再提交作业**，只做归集——省下队列时间。加 `--force` 可强制全部重新提交。
**产出**：`<容器>/elf/<subdir>/ELFCAR` 与 `elf_results.tar.gz`。

### `elf batch`
**执行**：与 `bader batch` 相同的三种位置。
**作用**：批量 ELF。逐子目录校验重启资产（`WAVECAR` **或** `CHGCAR`，缺失即跳过）→ **并发提交** `LELF` 静态作业 → 守护等待。
**归集**：`ELFCAR` **复制**到 `<容器>/elf/<子目录名>/`。
**收尾**：打包 `<容器>/elf_results.tar.gz` → 删除临时归集目录（**不生成汇总大表**）。

### `dos [dir]` · 批量子模式 `dos batch [dir]`
**执行**：
- **批量（推荐）**：`python vaspflow.py dos batch [dir] [--force]` —— 目录名缺省为 `defect`（`./defect/` 不存在时退回当前目录）。可直接在 `defect/` 的**同级**执行，不必先 `cd defect`。容器解析规则与 `bader` / `bader_vtst` / `elf` / `chgspin` 的 batch **完全一致**。
- **单目录**：在已算完的单目录内执行 `python vaspflow.py dos [dir]`（`[dir]` 是**作业工作子目录名**，缺省 `dos`）。
- 不带 `batch` 而在母容器目录执行时，仍按历史行为把当前目录当容器（向后兼容）。
**作用**：态密度高密网格分析执行环境（`LORBIT=11` 高阶投影、`NEDOS` 采样对齐、KPATH 自动重构；支持高通量自动后处理 PDOS 矩阵融合与 `pigz` 并行压缩打包）。
**幂等（不重复提交）**：某子目录若 `<subdir>/dos/` 的 `DOSCAR` 非空**且** vaspkit 已产出元素级 PDOS（`PDOS_<元素>_UP/DW.dat`），则**不再提交作业、也不重跑 vaspkit**，只做归集——省下队列时间。加 `--force` 可强制重算。
**PDOS 融合**：UP/DW 两个通道合并成**一个** `PDOS_TOTAL_MERGED.dat`（自旋极化时先排全部 UP 元素列、再接全部 DW 元素列，如 `O_UP P_UP O_DW P_DW`；非自旋为 `O P V …`）。`PDOS_TOTAL_MERGED_UP.dat` / `_DW.dat` 仅作单自旋中间产物保留在 `dos/` 内，不再归集。
**产出**：批量模式归集到 `<容器>/dos_all_results/<子目录名>/`——含 `BAND.dat`、`BAND_GAP`、`KLABELS`、`KLINES.dat`、合并总表 `PDOS_TOTAL_MERGED.dat`，以及 vaspkit 生成的元素级 `PDOS_<元素>_UP/DW.dat`；随后打包为 `<容器>/dos_all_results.tar.gz`（**归集目录保留**，便于逐个回看，需要清理时手动删）。单目录模式归集到 `<目录>_collected/`；两种模式都**不动**各子目录内的 `dos/` 与原始产物。

### `dos_90 [dir]` · 别名 `dos90` / `wannier_dos`
**执行**：计算目录执行，**交互式**（配置能窗与轨道投影）。
**作用**：Wannier90 辅助高精态密度前处理，激活 `LWANNIER90=.TRUE.` 接口。

### `cohp [dir]`
**执行**：计算目录执行；默认子目录 `cohp/`。
**作用**：晶体轨道哈密顿布居分析。支持点对点成键、单中心配体及类中心批量搜索，一个参数自由控制 COHP/COOP/COBI 开关；VASP 收敛后**自动级联提交 LOBSTER**（经统一调度器，`--no-submit` 同样生效）。LOBSTER 可执行文件统一经由 `config` 工具登记表解析（环境变量 `LOBSTER_BIN`、工具配置、PATH、常见解压位置）；生成的 LOBSTER 作业脚本同样应用当前机器配置（账户、节点、分区、墙钟、prelude；内存由 `lobster_mem` 控制，默认 `350G`）。
**产出**：可直接在 Origin 绘图的规整大表 `COHP_PLOT_DATA.dat`。

### 真空能级怎么取：非对称 slab 的两个平台

开了 `LDIPOL` 的**非对称** slab（一面金属、一面吸附物），平面平均势在真空里会出现**一个阶跃**，于是有两个平台：

```
[slab] | 平台①（吸附物这一侧） ──阶跃 ΔV── 平台②（对侧/裸面） | [下一个镜像]
```

两者都是真实表面，差值 ΔV = 两侧功函数之差（等于 slab 的极板矩）。所以：

| 想报哪个面 | 取哪个平台 |
|---|---|
| **吸附物这一侧**（通常是要研究的那个）| **紧贴表面的平台**（默认）|
| 对侧裸面 | 对侧平台（交互里选 2）|

`wf report` 和 `wf plot` 检测到多个平台时会**交互问一次**：

```
[*] 检测到真空里有 2 个平台（非对称 slab 的偶极阶跃）：
      [1] 近表（吸附物这一侧）：z ≈  12.9 Å，V = 3.340 eV
      [2] 对侧（远离吸附物的那一面）：z ≈  19.5 Å，V = 3.550 eV
      两侧差 ΔΦ = +0.210 eV（= 两侧功函数之差，也就是极板矩）
  [?] 功函数取哪一侧 (1=近表 / 2=对侧, 回车默认 1):
  [√] 取近表平台（2/2 个构型有多个平台）
```

只有一个平台时不会问。批量脚本里想跳过提问也可以用 `--near` / `--far`。
| ❌ 平均值 | 会得到两个面之间的无物理意义数值 |
| ❌ 一味取最高平台 | 通常是**对侧裸面**的值，会把吸附物的影响算反 |

`wf report` 的备注列会列出所有识别到的平台：

```
d2.00    -1.5000   2.8000   4.3000   平台 13.0Å→2.800eV, 20.5Å→3.900eV（取近表平台）
```

> **`DIPOL`** 决定偶极积分中心，影响阶跃出现的位置以及数值的稳健性（VASP 建议取原子质心，未设置时自动按电荷密度极小值 + 半个晶格矢量推断）；它**不会**把两个平台合并成一个。真正决定平台高度的是 slab 的极板矩。

**自检**：

| 现象 | 含义 |
|---|---|
| 真空里只有一个平台 | slab 对称，或偶极很小 |
| 两个平台，都在原子之上 | 非对称 slab + LDIPOL，正常 ✓ |
| 靠近晶胞上下边界曲线开始下弯 | 真空太薄，周期镜像开始影响，c 再加 5–10 Å |
| 某个平台宽度 < 3–4 Å | 真空不足，该平台不可信 |

### `wf [dir]` · 别名 `workfunction`

#### `wf batch [容器目录]` —— 批量功函数计算
**执行**：在**容器目录**（如 `H2O/`、`defect/`）执行，扫描含 `CONTCAR`/`POSCAR` 的子目录。
**作用**：为每个子目录装配 `wf/` 并批量提交功函数静态计算：
- `wf/POSCAR` ← 子目录的 `CONTCAR`（优先）；`INCAR`/`KPOINTS`/`POTCAR`/`vasp_slurm.sh`/`CHGCAR` 从子目录继承
- `INCAR` 注入 `NSW=0`、`IBRION=-1`、`LVHAR=.TRUE.`、`LVTOT=.TRUE.`、`LDIPOL=.TRUE.` + `IDIPOL=真空轴`，并移除弛豫标签（`ISIF`/`EDIFFG`/`POTIM` 等）
- 没有 `POTCAR` 时在该目录跑 `vaspkit 103` 生成
**参数**：`--no-submit` 只装配不提交；`--force` 重做已有 `LOCPOT` 的目录（默认跳过已完成的）。

#### 泛函选择（`wf` 与 `wf batch` 共用）
两个命令都会先问一次用哪种交换关联泛函，写进 `wf/INCAR` 的 `GGA`：

| 选项 | INCAR | 说明 |
|---|---|---|
| `1`（默认）| `GGA = PE` | PBE，母版常用 |
| `2` | **`GGA = PS`** | **PBEsol**，固体晶格常数更准 |

`wf` 问一次；`wf batch` 只问一次、整批统一。也可用命令行跳过：

```bash
python vaspflow.py wf --gga=PS --no-ask            # 单目录，直接用 PBEsol
python vaspflow.py wf batch --gga=PS               # 批量统一 PBEsol
python vaspflow.py wf --gga=PE --no-ask            # 显式回到 PBE
```

⚠️ **`GGA_COMPAT` 必须去掉** —— VASP 的 `XC_FOCK_READER` 按前缀读 `GGA`，`GGA_COMPAT` 会被当成**第二个**泛函标签，直接报
```
XC_FOCK_READER: Only one functional can be specified with the GGA or METAGGA tag.
  ---->  I REFUSE TO CONTINUE WITH THIS SICK JOB ... BYE!!! <----
```
所以写 `GGA` 时脚本会自动把母版里的 `GGA_COMPAT` 注释成 `#GGA_COMPAT = ... # Disabled by VASPFLOW`。

⚠️ **`IVDW`（DFT-D3）也要去掉** —— D3 的参数是按 PBE 拟合的，和 `GGA = PS` 共存会触发同一条报错。选 PBEsol 时脚本会自动把 `IVDW` 注释掉；PBE 时保留。功函数是静态单点，几何已经由带 D3 的弛豫确定，去掉色散项不影响功函数。

⚠️ **描述里的 `GGA` 也要清掉** —— VASP 的 `XC_FOCK_READER` 是对整行做子串搜索，母版里这行
```
ISYM = 0   (Symmetry: 0=none, 2=GGA, 3=hybrids)
```
注释中的 `2=GGA` 也会被当成第二个 functional。所以写 `GGA` 时脚本会把所有生效行末尾的 `(...)` 描述删掉（VASP 本来也不读它们）。

**色散校正可逐个方法选**，目录名自动带方法后缀，互不覆盖：

```
[*] 色散校正（vdW）——
      [0] 沿用母版 INCAR 的设置（默认）
      [1] 关闭色散校正                        IVDW = 0
      [2] DFT-D3 (Becke-Johnson 阻尼)         IVDW = 12   最常用，推荐
      ...（同 cell，共 13 种）
```

| 选择 | 后缀 | 示例目录（PBE） |
|---|---|---|
| 沿用母版 | 无 | `wf/` |
| 关闭 | `_novdw` | `wf_novdw/` |
| DFT-D3(BJ) | `_d3bj` | `wf_d3bj/` |
| DFT-D3(零阻尼) | `_d3zero` | `wf_d3zero/` |
| DFT-D2 | `_d2` | `wf_d2/` |
| TS | `_ts` | `wf_ts/` |
| TS/HI | `_tshi` | `wf_tshi/` |
| MBD@rsSCS | `_mbd` | `wf_mbd/` |
| MBD@rSC/FI | `_mbdfi` | `wf_mbdfi/` |
| dDsC / DFT-ulg / D4 / libMBD / simple-D3 | `_ddsc` / `_ulg` / `_d4` / `_libmbd` / `_d3simple` | … |

PBEsol 时前面再加 `_sol`，例如 `wf_sol_d3bj/`。

命令行：`--novdw`（关闭）、`--vdw`（D3-BJ）、`--vdw=11` / `--vdw=mbd`（指定方法）。
`wf report` 会自动列出所有 `wf*` 目录让你选，`wf plot` 也能逐个识别。

**PBEsol 的输出目录是 `wf_sol/`**（PBE 仍是 `wf/`），这样两套结果共存、互不覆盖。`wf batch` 同理：整批用 `--gga=PS` 时每个构型下生成 `wf_sol/`。`wf report` 会在 `wf/` 与 `wf_sol/` 都存在时让你选（`--dir=wf_sol` / `--sol` / `--pbe` 可直接指定），`wf plot` 两者都会扫到。

⚠️ **POTCAR 不需要换** —— PBEsol 用的还是 `potpaw_PBE` 里的 `PAW_PBE` 势，只是 INCAR 里加 `GGA = PS`。但要注意：**母版弛豫用的泛函必须和功函数一致**，否则 `E_Fermi` 与电荷密度不是同一个泛函下的结果。
**不要求弛豫收敛**：只要子目录里有 `CONTCAR`（非空）就用它的几何算功函数，哪怕母计算标为「结束但未收敛」。输出里会标注 `弛豫未收敛（仍用 CONTCAR 的几何算功函数）`，报表的备注列也会带上 `弛豫未收敛`。只有既没有 `CONTCAR` 也没有 `POSCAR` 的目录才会被跳过。
**说明**：`LDIPOL` 默认开启（与单目录 `wf` 一致）。若做对称平板、希望用未修正的真空能级，可在生成后把 `wf/INCAR` 里的 `LDIPOL` 关掉再算。


### `cdd batch [dir]` · 别名 `cdd3` / `cdd_delta` / `cdd_sub` —— 三分量电荷密度差分
**执行**：在 `d**` 的上两级（如 `Mo/001/H2O/`）执行，按层级选择 `d**` 层。
**作用**：对每个 `d**` 目录

    d2.00/
    ├── CONTCAR            弛豫后的整体（基底 + 分子），复用它的 CHGCAR
    └── cdd/
        ├── CONTCAR1/POSCAR  干净基底（取上层最近的、原子数更少的 CONTCAR）
        ├── CONTCAR2/POSCAR  只保留分子原子，**晶胞与整体完全相同**
        ├── CONTCAR1/CHGCAR  单点算完
        ├── CONTCAR2/CHGCAR  单点算完
        └── CHGCAR           = 整体 − CONTCAR1 − CONTCAR2

**两步**：
1. `cdd batch` → 建目录、写 `POSCAR`/`INCAR`/`KPOINTS`/`POTCAR`/`vasp_slurm.sh`，**批量提交**两个单点（`NSW=0 IBRION=-1 LCHARG=.TRUE. ISTART=0 ICHARG=2`，去掉 ISIF/EDIFFG/LDIPOL）。层级自动取**最浅层**（就是 `d**` 那层），不再提问；提交完会询问是否**后台监视**——选 y 就在后台跑 `cdd batch --diff --wait`，每个结构的两张 CHGCAR 一凑齐就自动做差分，日志写 `cdd_watch.log`。
2. 也可手动 `cdd batch --diff [--wait]` → 逐点相减写成 `cdd/CHGCAR`（可直接拖进 VESTA），并打印**积分自检**（应 ≈ 0）和最大 |Δρ|

#### 三种调用方式

```bash
python vaspflow.py cdd                     # 当前目录：单目录模式（depth 0），先选任务类型
python vaspflow.py cdd batch [dir]         # 容器目录：自动取最浅层，逐个建 cdd/
python vaspflow.py cdd total [dir]       # 旧的「只建静态计算环境」（复制 CHGCAR/INCAR 后提交一个作业）
```

`cdd` 不带参数时，如果当前目录就有 `CONTCAR`，会识别为**单目录模式**（depth 0），直接在该目录建 `cdd/`；否则扫描其下子目录让你选层级。

#### 任务类型（表面模型 / 掺杂模型）

`cdd batch` 建目录前先问一句：

```
[*] 差分任务类型 ——
      [1] 表面模型  基底取上层干净的 CONTCAR，分子按元素计数差切出来
      [2] 掺杂模型  基底 = 整体去掉分子（同一个掺杂结构，没有干净参考）
  [?] 选择任务类型 (1/2, 回车默认 1):
```

| 类型 | `CONTCAR1` | `CONTCAR2` |
|---|---|---|
| **表面模型** | 上层最近那个**原子数更少**的 `CONTCAR`（干净基底） | 吸附分子：整体 − 基底的元素计数差，几何取整体末尾 |
| **掺杂模型** | **其余原子**（宿主，含可能存在的吸附物） | **你在 CONTCAR 里选中的掺杂元素本身** |

掺杂模型只问一项 —— 掺杂元素（会先列出 CONTCAR 里有哪些元素以及个数）：

```
[*] d2.00/CONTCAR 里的元素：Mo(13) V(1) O(1) H(2)
  [?] 掺杂元素（从 CONTCAR 里选，逗号或空格分隔，如 V 或 V,Fe）  可选：Mo V O H: V
  [i] d2.00: 掺入 V1，其余 16 个原子作宿主
```

也可以命令行直接给：

```bash
python vaspflow.py cdd batch --task=doped --dopant=V
python vaspflow.py cdd batch --task=doped --dopant=V,Fe
python vaspflow.py cdd batch --task=surface            # 等价于原来的行为
```

物理含义：`整体 − 宿主 − 掺杂原子` = **掺杂原子与宿主成键引起的电荷重分布**（掺杂体系的 CDD 图）。三个结构同晶胞、坐标全部取自整体弛豫后的位置，所以 FFT 网格一致、可以逐点相减。

掺杂模型的校验：

- 所选元素必须出现在结构里，否则报错跳过该目录（交互输入时会忽略不存在的元素并提示）
- 不能把全部元素都选上（没有宿主结构）
- 若所选元素同时出现在别处（例如 `O` 既是掺杂又是水的成分），会全部归入 `CONTCAR2`，并在 `[i]` 行打印掺入数量，注意核对

两类都会在 `cdd/CDD_INFO.txt` 记下任务类型与切分结果，事后可查：

```
task     = doped            ← 或 surface
dopants  = V
n_total  = 19
part1    = 16  (Mo15 V1)   # 宿主（其余原子）
part2    = 3  (O1 H2)   # 掺杂元素
```

**差分阶段完全一样**：`整体 − CONTCAR1 − CONTCAR2`，所以 `--diff` 不用再问任务类型。

**关键约束**：三个结构的**晶胞必须相同**、INCAR 的 `ENCUT/PREC/NGXF` 一致，否则 FFT 网格对不上。脚本会检查并明确报错。
**参数**：`--depth=N` 跳过层级选择、`--list` 只看层级、`--no-submit` 只生成不提交。
```bash
cd ~/vasp/wf/CIF/Mo/001/H2O
python vaspflow.py cdd batch --list        # 看有哪些层级
python vaspflow.py cdd batch               # 建目录并批量提交（自动选层）
python vaspflow.py cdd batch --diff --wait # 手动轮询做差分（或让后台监视自动跑）
```

### `chg [dir]` · 别名 `chgprof` / `chg_plot` —— 平面平均电荷密度剖面
**执行**：在含 `CHGCAR` 的目录（画单份），或在含一系列子目录的目录（批量）。
**批量模式先选层级、再选文件夹类型**：`d*/CHGCAR`、`d*/wf/CHGCAR`、`d*/cdd/CHGCAR` 都会命中，所以
1. 先列出每个 depth 有多少个目录与样例路径，让你选一层（回车默认**最浅**层，通常是真正的计算目录）；
2. 若该层里存在多种文件夹类型（如 `d*/wf` 与 `d*/cdd`），再列出各类的数量让你选一种（`d2.00`/`d2.10` 这类只是数字不同，归为同一类；回车默认数量最多的那类，输入 `all` 处理全部）。

`--depth=N` 直接指定层级、`--name=wf` 直接指定类型、`--list` 只看层级不处理。
**作用**：沿真空轴对 CHGCAR 做平面平均，得到 `ρ(z)`：

    rho(z) = (1/NxNy) Σ_xy rho(x,y,z)

⚠️ **CHGCAR 里存的是 `rho × V_cell`**（VASP 约定），所以代码会除以晶胞体积才是 e/Å³；这一点与 `LOCPOT`（直接是 eV）不同。

**产出**（每个目录）：`chg_profile.csv`（`z_Angstrom, density_e_per_A3, layer_charge_e_per_A`）与 `chg_profile.png`（横轴密度、纵轴 z，灰色点线标出原子最高点，竖直虚线为原子层）。
**批量模式**额外产出：`chg_profile_merged.csv`（第一列 z，之后每个子目录一列）、`chg_profile_merged.png`（叠加图），并把所有结果打包成 `chg_profile_all.tar.gz` 放在执行目录；各子目录内的结果保留、重复执行覆盖。
**参数**：`--integrate` 让图画积分电荷（e/Å）而非密度；`--out=名字`；`--dpi=300`。
```bash
cd ~/vasp/wf/CIF/Mo/001/H2O/d2.00
python vaspflow.py chg                 # 单份

cd ~/vasp/wf/CIF/Mo/001/H2O
python vaspflow.py chg                 # 批量：各 d*/CHGCAR
```

### `chgspin`
**执行**：在**带 `CHGCAR`** 的计算目录执行，无参数、**纯本地**（不提交任何作业）。
**作用**：流式扫描并剥离 `CHGCAR`，无损提取三维自旋密度区块。
**产出**：纯自旋密度文件 `CHGCARspin`。

### `chgspin batch`
**执行**：与 `bader batch` 相同的三种位置与 `--force` 参数。
**作用**：批量自旋密度提取。逐子目录校验 `CHGCAR`（缺失即跳过并报"缺少 CHGCAR 文件"）；容器里跟本轮计算无关的目录会单独列为 `• 非计算目录(已忽略)`，不计入 Skipped → 在后台守护内本地顺序解析。
**幂等（不重复计算）**：某子目录若已存在 `CHGCARspin`，则跳过解析、只做归集；`--force` 可强制全部重算。
**归集**：`CHGCARspin` **复制**到 `<容器>/chgspin/<子目录名>/`。
**收尾**：打包 `<容器>/chgspin_results.tar.gz` → 删除临时归集目录（**不生成汇总大表、不提交任何作业**）。

### `mag [dir]`
**执行**：计算目录执行。
**作用**：磁矩三维空间矢量造样与演化追踪。捕获自洽前后分原子磁矩分量。
**产出**：VESTA 与 MCIF 矢量可视化文件。

### `parchg`
**执行**：在**含 `EIGENVAL`** 的计算目录执行，**交互式**（选择通道 t/u/d 与 vbm/cbm）。
**作用**：解析 `EIGENVAL` 局部波函数精细造样。智能切分能级，提取指定通道的 VBM/CBM 并自动下发计算。

### `parchg batch`
**执行**：`python vaspflow.py parchg batch`，容器为当前目录。
**作用**：全自动批量并发计算 **6 个**前线轨道（t/u/d × vbm/cbm），后台独立静默守护。
**产出**：完工后自动打包归档 `PARCHG_all_orbitals.tar.gz`。

### `f-band [dir]` · 别名 `fband` / `forbidden_band`
**执行**：`python vaspflow.py f-band [dir]`。
**作用**：全自旋物理真禁带边缘电子态并发流水线。采用严格 **2σ 展宽判据**排除碎片微能隙，提取真禁带上下边缘 4 通道电子密度，自动提交并守护打包。

### `cdd` 掺杂模型 → 掺位点比对（掺杂元素选完之后追问）

顺序是 **先选任务类型 → 再选掺杂元素 → 最后问要不要做位点比对**（不是并列的第三项）。

```
[*] 差分任务类型 ——
      [1] 表面模型
      [2] 掺杂模型  你选一个元素：CONTCAR2 = 该元素本身，CONTCAR1 = 其余原子
  [?] 选择任务类型 (1/2, 回车默认 1): 2

[*] nfpp/CONTCAR 里的元素：Fe(12) O(16) In(4)
  [?] 掺杂元素（从 CONTCAR 里选，逗号或空格分隔，如 V 或 V,Fe）  可选：Fe O In: In

[*] 掺位点比对（可选）——
     把当前掺杂结构与一份**未掺杂**参考结构逐点相减，
     并按分数坐标找出掺杂物对应母体的哪个原子。
     参考结构必须是同晶胞的取代关系，且已有 CHGCAR。
  [?] 是否做掺位点比对？(y/n, 回车默认 n): y

[*] 上级目录里找到这些可能的未掺杂参考：
      [1] nfpp_pristine            相比当前少了: In
  [?] 未掺杂参考目录（序号或路径，如 ../nfpp_pristine）: 1

[*] 掺杂（当前）: /path/to/calc/nfpp
[*] 未掺杂参考  : /path/to/calc/nfpp_pristine
  [i] Δρ = ρ(掺杂) − ρ(未掺杂)，全胞积分 +0.4437 e
  [√] In6 ↔ Fe6  偏差 0.058 Å   半径 1.6 Å 内 ΔQ = +0.4437 e
```

不做位点比对（回车 n）就还是原来的三分量流程。

**不重算**：两个单点的 CHGCAR 都在就几秒出结果。

命令行跳过交互：

```bash
python vaspflow.py cdd --task=doped --dopant=In --ref=../nfpp_pristine
python vaspflow.py cdd --task=doped --dopant=In --ref=../nfpp_pristine --radius=2.0
```

产出**在当前（掺杂）目录的 `cdd/` 下**：

| 文件 | 内容 |
|---|---|
| `CHGCAR` | Δρ 网格（VESTA 直接看 3D 差分图）|
| `SITE_MAP.txt` | 位点对应表、偏差、全胞积分 |
| `site_charge.csv` | 每个掺位点的球内电荷转移 ΔQ |

```
未掺杂目录 : /path/to/calc/nfpp_pristine
掺杂目录   : /path/to/calc/nfpp
球半径     : 1.6 Å
全胞积分   : +0.4437 e

掺杂物序号  元素  宿主序号  元素  偏差(Å)  球内ΔQ(e)
       6  In          6  Fe     0.0574    +0.4437
```

> 全胞积分不必为 0：In 与 Fe 价电子数不同，取代本身改变总电子数。

### `chg [dir]` —— 平面平均电荷密度剖面

执行时会先问**沿哪个晶轴**做平面平均，并列出 a/b/c 各自的实际长度：

```
[*] 沿哪个晶轴做平面平均？（长度取自 POSCAR 晶胞）
      [1] a 轴   长度    6.542 Å
      [2] b 轴   长度   10.348 Å
      [3] c 轴   长度   18.045 Å   ← 真空轴（推荐）
  [?] 选择 (1/2/3 或 a/b/c，回车默认 c=18.045 Å):
```

- 回车 = 自动检测到的**真空轴**（推荐，slab/分子体系都是它）
- 想沿 a 或 b（比如看层状材料的层间电荷）直接输 `1` / `a`
- 批量模式（`chg batch`）只问一次，整批统一用同一个轴，长度按各自晶胞算
- 命令行跳过：`--axis=a` / `--axis=2`（也接受 `x`/`y`/`z`）

### `cdd [dir]`
**执行**：`python vaspflow.py cdd [dir]`。
**作用**：差分电荷密度高精度静态分析区构筑。VASPKIT 自动重构匹配 `POTCAR`/`KPOINTS`，锁定母版格点并提交任务。

### `cfs` · 别名 `10dq`
**执行**：在含 LOBSTER 输出的计算目录执行，无参数，**交互式**（接受或指定 `n_d,HS/LS` 组态）。
**作用**：从 `RealSpaceHamiltonians.lobster` 取每个 TM 位点的 5×5 局域 d 子块做酉对角化，给出本征 10Dq 与晶体场稳定化能，消除配位多面体几何倾角的投影伪影。
**产出**：`CFS_LOBSTER_REPORT_TOTAL.txt`（总览）与 `CFS_LOBSTER_REPORT_SPIN.txt`（自旋分辨本征能级）。
**说明**：
- **流形归属按轨道特征**：用本征矢量在各 d 轨道上的投影权重把本征态归入 eg / t2g（特征加权重心），**不再**用"能量最低 3 个当 t2g、最高 2 个当 eg"——那只在近八面体场成立，四面体场中 e 在 t2 之下，固定顺序会把两个流形互换。报告带 `Purity`（最低归属纯度）与 `Field`（正常场 / 反演场）：纯度接近 0.5 表示混合极强，单一 10Dq 意义有限；`10Dq` 为负是反演场的正常结果。
- **`Δexch` 是交换劈裂**（两个自旋通道的本征能级位移，按 3:2 加权），**不是**自旋成对能——成对能需由 HS/LS 总能量差给出，本模块没有该信息。
- **CFSE 为一电子求和** `Σ n_i (ε_i − ε̄_d)`，直接由实算能级得到，不再套用理想八面体的 `−0.4 / +0.6` 系数（四面体场与强畸变因此自动被正确处理）。它只描述 d 能级分裂带来的占据稳定化，**不含**形成共价键本身的能量下降。

### `pbc` · 别名 `pband` / `p_band`
**执行**：在含 `POSCAR` + `DOSCAR` 的计算目录执行，无参数，**交互式**（选择目标元素或自动识别到的聚阴离子基团；可调平谷判定阈值与最小能宽）。
**作用**：配体 p-带中心分析。自动识别 CN/PO/SO/BO/SiO 聚阴离子基团并可整组求和；在**完整已占据 p 带**窗口内计算一阶矩（标准 p-band center）。
**产出**：`PBC_REPORT_TOTAL.txt`。
**说明**：平谷探测结果只作为诊断量打印。**不再**用硬编码化学窗口切"前线/深层"子带，也**不再**按绝对能量阈值给 p 带中心贴"活性/惰性"标签。

### `dbc` · 别名 `dband` / `d_band`
**执行**：在含 `POSCAR` + `DOSCAR` 的计算目录执行，**交互式**（输入过渡金属元素；可调平谷判定阈值与最小能宽）。
**作用**：过渡金属 d-带中心分析。自动提取 5 个 d 轨道求和，在**完整已占据 d 带**（及可选的前线导带）窗口内计算一阶矩，即标准 d-band center；同时给出 `INCAR` 里的 Hubbard U 供参考（仅展示，不参与积分）。
**产出**：`DBC_REPORT_TOTAL.txt`。
**说明**：**不再**输出 eg/t2g 轨道中心与 `10Dq_split`。在全局笛卡尔框架对投影态密度积分，会在低对称/八面体倾角体系下产生几何投影混叠的虚假分裂（见 `docs/README.md` 第七节）——这正是 `cfs` 存在的理由。需要本征 10Dq 请用 **`cfs`**。

## 🧪 COHP 子模块（LOBSTER，代码在 `esc/cohp/`）

### `cohp [dir]` —— 构建 COHP 计算

生成 `lobsterin` 并提交 VASP + LOBSTER 级联作业，产物在 `cohp/`。

### `cohp report [dir]` · 别名 `cohp csv` / `cohp post` —— COHP 数据整理

LOBSTER 跑完后（目录里有 `COHPCAR.lobster` / `ICOHPLIST.lobster`），一条命令出作图数据和报表：

```bash
cd <cohp 目录>
python vaspflow.py cohp report
```

```
  [√] COHPCAR.lobster: 401 个能量点 × 3 条曲线
        cohp_curves.csv
  [√] ICOHPLIST.lobster: 24 条键 -> cohp_pairs.csv
  [√] cohp_report.md
```

| 产出 | 内容 |
|---|---|
| `cohp_curves.csv` | 宽表：第一列能量(eV，相对 E_F)，其余每列一条键（COOP/COBI 同名规则）|
| `cohp_pairs.csv` / `coop_pairs.csv` / `cobi_pairs.csv` | 每条键一行：原子对 + 键长 + ICOHP / ICOP / ICOBI 积分 |
| `cohp_report.md` | 上面两者的汇总说明 |
| `cohp_curves.png` / `coop_curves.png` / `cobi_curves.png` | 三类曲线图：灰色细线 = 全部键，黑色粗线 = 平均，彩色 = 峰值最强的 4 条 |
| `cohp_panels.png` | **标准 pCOHP 分面图**：4 列 × N 行，每格一条键，右上角标 键名 / d / ICOHP，虚线标 E_F |
| `cohp_integrals.png` / `coop_integrals.png` / `cobi_integrals.png` | 键积分**点线图**（x=键，y=ICO*；默认按**中心原子分组**：Fe1 的所有键连在一起，再 Fe2…，组间有分隔线）|

### 只补图 / 重画

```bash
python vaspflow.py cohp report --plot-only   # 数据已算完，只补 PNG
python vaspflow.py cohp report --replot      # 强制重画（改过样式后）
python vaspflow.py cohp report --no-plot     # 只要 CSV，不画图
python vaspflow.py cohp report --panels=16   # 分面图放 16 条键（默认 8）
python vaspflow.py cohp report --no-panels   # 不画分面图
python vaspflow.py cohp report --top=20      # 积分图只画最强的 20 条（默认全部）
python vaspflow.py cohp report --sort=value  # 改成按 |ICOHP| 排序（默认按中心原子分组）
```

LOBSTER 那一侧的 `post_lobster.py` 跑完也会自动生成这些图片，一般不需要额外操作。
缺 matplotlib 时只会跳过绘图并提示 `pip install matplotlib`，不影响 CSV。

缺 `COHPCAR.lobster` 时不会瞎算，而是直接告诉你原因和处理步骤：

```
[-] 没有找到 COHPCAR.lobster / COOPCAR.lobster / COBICAR.lobster
    常见原因：lobsterin 里写了 skipCOHP/skipCOOP/skipCOBI，
    或者运行 LOBSTER 时选的曲线模式是『不输出曲线』。
    处理办法：
      1) grep -n 'skip' lobsterin
      2) 删掉对应那行（或重新跑 cohp 选模式 1/2/3）
      3) sbatch lobster_slurm.sh           # WAVECAR 在，不用重算 VASP
```

### `cohp compare [A] [B]` · 别名 `cohp cmp` / `cohp diff` —— 两个结构对比

比较两个 COHP 结果（如 `nfpp/cohp` 与 `nfpp_In/cohp`），自动把两套原子一一对应。

```bash
cd /path/to/calc
python ~/vasp/vaspflow/vaspflow.py cohp compare nfpp/cohp nfpp_In/cohp
```

不带参数则交互询问两个目录。产物写在**执行命令的目录**：

| 文件 | 内容 |
|---|---|
| `cohp_compare.csv` | `bond_A, ICOHP_A, bond_B, ICOHP_B, delta` —— 对应的键放相邻列 |
| `cohp_compare.png` | 两条点线图叠加（蓝=结构A，红方=结构B），横轴按中心原子分组 |
| `cohp_compare.md` | 目录与产物说明 |
| `coop_compare.*` / `cobi_compare.*` | 有 ICOP/ICOBI 数据时同样输出 |

**原子对应规则**

1. 读两边 `CONTCAR`（或 `POSCAR`）
2. 同元素内按**最小像距离最近**配对（默认 1.6 Å 内）
3. 对方结构里没有的元素（掺杂，如 In）→ **跳过**
4. 本方多出来的原子（被取代掉的 Fe）→ 该键在表里留空

例子：

```
bond_A,ICOHP_A,bond_B,ICOHP_B,delta(ICOHP)
Fe5-O11,-1.000000,Fe5-O11,-0.700000,0.300000
Fe6-O12,-0.800000,Fe6-O12,,
```

第三行是「被 In 取代的那个 Fe」——B 里没有对应键，所以只列 A 的值。

### `rsh` · 别名 `hamiltonian` / `hopping`
**执行**：在含 LOBSTER 实空间哈密顿矩阵的计算目录执行，**交互式**（配对被原子、`R_cut`、ZSA 参考 `U_eff`）。只依赖 `numpy`。
**作用**：LOBSTER 实空间哈密顿矩阵解析。提取 `R_cut` 内的 t_dp/t_dd 轨间跳跃积分，按轨道对称性解耦 σ/π 成键，给出归一化杂化混合系数 `α = t/√(t²+(Δ/2)²)`、`α²`、以及微扰近似共价混合权重 `t²/Δ²`（见 `docs/README.md` 第七节），并给出闭式两能级相干周期 `τ_coh` 与最大转移概率 `P_max`。
**产出**：各自旋通道的 `RSH_HOPPING_SPIN_*.txt` 与综合报告 `RSH_COMPREHENSIVE_REPORT.txt`。
**说明**：**已移除**原先的 Lindblad 主方程动力学层及其 `Ultrafast / Intermediate / Bottleneck` 分档（含 `RSH_DYNAMICS_SPIN_*.txt`）：该层的输出基本由人为给定的声子退相干/弛豫时间常数决定，不是从第一性原理算出的物理量。分类阈值也已**统一**到归一化杂化系数 `α`：`α ≥ 1/√2`（≈0.7071，即 `2t = Δ` 的临界点）→ Strong Covalent，`α ≥ 0.5` → Intermediate，否则 Localized；逐对跳跃报告的 `Strong Cov!` 标注与综合报告 `Regime` 列现在用**同一套**判据（此前一个是 `t > 0.5Δ`、一个是 `t/Δ ≥ 1.0`，互相矛盾）。

### `bca` · 别名 `band_coupling` / `coupling`
**执行**：在含 `POSCAR` + `DOSCAR` 的计算目录执行，**交互式**（中心过渡金属、配体阴离子可多元素 → `TM–配体近邻截断 R_cut`（默认 3.00 Å）→ 平谷阈值与最小能宽 → 其余窗口参数）。
**作用**：给出每个 TM 位点的 d 带中心与**该位点近邻配体** p 带中心之差 **`Δ_CT(d−p) = ε_d − ε_p`**，即 Zaanen–Sawatzky–Allen 图意义上的**电荷转移能代理量**。
**产出**：`BCA_REPORT_TOTAL.txt`。
**说明**：
- **粒度一致**：TM 侧逐原子，配体侧取**该 TM 位点在 `R_cut` 内的配体原子平均**（Ligand 列的 `_xN` 即参与平均的配体原子数）。近邻判定使用最小镜像（MIC），跨周期边界不会漏配。若 `POSCAR` 的晶格/坐标无法解析，退回元素级平均并标注 `_elemmean`——此时两侧粒度不一致，`Δ_CT` 只能粗略参考。
- **不再**按 `|Δ|` 的 0.85 / 1.50 eV 阈值给位点贴"强共价 / 中等 / 弱耦合"标签：那类阈值是体系相关的经验数，而且把"能级错位"等同于"共价性"在概念上并不成立（共价性应由 COHP/COOP 积分或杂化矩阵元给出）。报告只如实给出 `Δ_CT` 数值。

---

## 🎵 FREQ 模块 — 振动频率与吉布斯自由能分析

### `freq [dir]` · 别名 `frequency`
**执行**：计算目录执行，**交互式**（选择完全固定基底或放开表层成键原子的 Selective dynamics 模式）。
**作用**：振动频率计算自动化环境组装。自适应识别孤立分子 vs 表面吸附；表面模型自动定位吸附质；激活 `IBRION=5` 与精密自洽收敛。

---

## ❓ 帮助系统

### `help` · 别名 `-h` / `--help`
**执行**：`python vaspflow.py help`；或直接 `python vaspflow.py`（不带参数）。
**作用**：打印 `docs/help.md` 渲染出的彩色速查手册（超过一屏自动分页）。
**进阶**：本详解手册即 `docs/commands.md`，速查版为 `docs/help.md`。

## ⚙️ SETUP — 外部程序配置（`tools/setup.py`）

`cohp`（LOBSTER）、`bader` 等命令依赖外部程序。`setup` 把它们的位置记下来，之后各模块自动使用。

```bash
python vaspflow.py setup
```

```
 ⚙️  VASPFLOW SETUP: 外部程序配置
  配置文件: $HOME/.vaspflow.json

[1/3] LOBSTER（COHP / COOP / COBI）
      当前: 未找到
  [?] 安装位置（目录或可执行文件，回车跳过）: ~/vasp/lobster-6.0.0
      [√] 找到: $HOME/vasp/lobster-6.0.0/lobster-6.0.0

[2/3] bader（Bader 电荷分析）
      当前: 未找到
  [?] 安装位置（目录或可执行文件，回车跳过）: ~/vasp/bader
      [√] 找到: $HOME/vasp/bader/bader

[3/3] chgsum.pl（VTST 工具，bader_vtst 需要）
  [?] 安装位置（目录或可执行文件，回车跳过）: 
      - 跳过

  lobster  $HOME/vasp/lobster-6.0.0/lobster-6.0.0（已配置）
  bader    $HOME/vasp/bader/bader（已配置）
  chgsum   未找到

[√] 配置已写入: $HOME/.vaspflow.json
```

**给目录就行**：程序会在里面递归找（最多 5 层），匹配文件名含 `lobster` / `bader` 且**有执行权限**的文件（自动跳过 `.so`/`.py`/`.sh`）。也可以直接给可执行文件的完整路径。

### 查找优先级

| 顺序 | 来源 |
|---|---|
| 1 | 环境变量（`LOBSTER_BIN` / `BADER_BIN` / `CHGSUM_BIN`）|
| 2 | 配置文件（`~/.vaspflow.json` 或当前目录 `.vaspflow.json`）|
| 3 | `PATH` 里的同名命令 |
| 4 | 常见安装位置（`~/vasp/lobster-*/lobster-*` 等）|

### 非交互用法

```bash
python vaspflow.py setup --list                                    # 查看状态
python vaspflow.py setup --tool=lobster --path=~/vasp/lobster-6.0.0
python vaspflow.py setup --reset                                   # 清空
```

### 想加新的外部程序

编辑 `tools/setup.py` 顶部的 `TOOLS`，加一条即可 —— 交互提问、探测、保存、各模块读取全部自动生效：

```python
TOOLS = {
    "lobster": {...},
    "vaspkit": {
        "label": "vaspkit（输入文件生成）",
        "exe": ["vaspkit"],
        "env": "VASPKIT_BIN",
        "globs": ["~/vasp/vaspkit*/bin/vaspkit"],
    },
}
```

配置文件也可以随项目走：把 `.vaspflow.json` 放到计算目录，`setup` 会优先读它。

---

## 🧰 TOOL 模块 — 辅助工具

和具体计算类型无关的通用工具。`pack` 原属于 ESC 的功函数子模块，现已独立到这里
（`wf pack` 仍可用，会提示改用 `pack`）。

### `pack [root]` · 别名 `tool pack` —— 层级扫描与打包（TOOL 模块）
**执行**：在**体系根目录**（如 `CIF/`）执行，**逐层**扫描并让你选层级。
**层级**（以 CIF 为例，`<subdir>` 不限定叫 001）：
| depth | 含义 | 例子 |
|---|---|---|
| 2 | 体系 / 子目录 | `Al/001` |
| 3 | 分子目录 | `Al/001/H2O` |
| **4** | **距离目录（常是中间层）** | `Al/001/H2O/d2.00` |
| 5 | 功函数目录 | `Al/001/H2O/d2.00/wf` |

工具对 1..5 每一层都算「该层所有目录的共同文件」，只保留非空的那几层，先把**可选层级**列出来，再按你选的层级列出共同文件（每个名字只列一次，带合计大小与覆盖数），最后打包到根目录。

**参数**：`--depth=N` 直接指定层级（跳过选择）、`--name=X` 直接指定文件、`--list` 只列出全部层级与它们的共同文件、`--out=名字.tar.gz` 自定义输出名。
**产出**：根目录下 `<名字>_depth<N>.tar.gz`。包内路径**不保留完整层级** —— 只留 `CIF` 下的一级文件夹名 + `d*` 距离层，其余中间层（`001`/`001_v2`/`H2O`/`wf`）压平：
```
Al/d2.00/LOCPOT   Al/d2.10/LOCPOT   Mo/d2.00/LOCPOT   TiO2/d2.00/LOCPOT
```
分子层（depth 3）则压平为 `<system>/POSCAR`。重名时自动追加 `_2`、`_3`。原文件不删除。

**报表合并（只对 csv 生效）**：如果打包的文件里有 `*.csv`（例如各体系的 `wf_report.csv`），打包后会询问是否额外整理成三张总表，写在**根目录**（原报表仍按原方式打包，互不影响）：
- `wf_E_fermi.csv` —— 费米能级
- `wf_E_vac.csv` —— 真空能级
- `wf_work_function.csv` —— 功函数

三张表是**宽表**：第一列表头为 `距离`，内容是纯数字（`2.00`、`2.10` …，按数值排序；不带 `d` 前缀），之后**每个体系占一列**（取 `CIF` 下的一级文件夹名），某体系缺某个构型时该格留空：
```
距离,Al,Mo,Nb,Ta,Ti_c,Ti_h,TiO2/001,TiO2/001_v2,V
2.00,4.23916,4.18404,...
2.10,4.25915,4.17186,...
```
列名取"最短唯一前缀"：通常就是 `CIF` 下的一级文件夹名；若同一体系存在多个子目录（如 `TiO2/001` 与 `TiO2/001_v2`），会自动展开成 `TiO2/001`、`TiO2/001_v2` 两列，互不覆盖。
**这三张表同时会写进压缩包的根目录**（与各体系的原始报表并列），但也会在 `CIF` 下留一份明文副本。`--merge-csv` 强制合并、`--no-merge-csv` 强制不合并。
```bash
cd ~/vasp/wf/CIF
python vaspflow.py pack --list                     # 看有哪些层级、各层有哪些共同文件
python vaspflow.py pack --depth=4 --name=POSCAR    # 打中间层（各 d*/ 的 POSCAR）
python vaspflow.py pack --depth=5 --name=LOCPOT    # 打 wf 层的 LOCPOT
python vaspflow.py pack                            # 交互选层级与文件（回车默认最深层）
```

#### `wf plot [dir]` —— 平面平均静电势曲线
**执行**：在 `wf/` 目录（或它的上级，会自动进入 `wf/`）执行。
**作用**：把 `LOCPOT` 沿真空轴做平面平均得到 `V_avg(z)`，再减去 `OUTCAR` 的 `E_Fermi`，画出标准的功函数示意图：
- 黑实线：`V_avg(z) − E_Fermi`
- 红色虚线：`E_f`（= 0，因为已减去费米能级）
- 灰色点线：真空能级平台
- 竖直虚线：各原子层的 z 位置
- 双箭头标注 `Φ`
**产出**：`wf_potential.csv`（`z_Angstrom, V_avg_eV, V_minus_Ef_eV`）与 `wf_potential.png`（需要 matplotlib；缺失时只出 csv 并提示）。
**参数**：`--both` 同时画 `V_avg`（灰）与 `V_avg − E_f`（黑），像 csv 里那样两条并排；`--shift=none` 图里只画绝对势（不减 `E_F`）；`--out=名字`；`--dpi=300`。
**csv 内容与参数无关**：始终三列 `z_Angstrom, V_avg_eV, V_minus_Ef_eV`，两条曲线都在里面（二者只差一个常数 `E_Fermi`）。

**两种模式（自动判断）**

| 运行位置 | 行为 |
|---|---|
| `wf/` 里（有 `LOCPOT`+`OUTCAR`+`POSCAR`）| 只画这一份，产出 `wf_potential.csv` / `.png` |
| 含一系列 `*/wf` 的目录（如 `H2O/`、`CIF/`）| 递归找所有含 `LOCPOT` 的 `wf/`，逐个画；然后把**生成的** `wf_potential.csv/.png` 打包成 `wf_potential_all.tar.gz` 放在**执行目录** |

- 各 `wf/` 内的结果文件**保留不删**，压缩包里只放生成的 csv/png（不含 LOCPOT/OUTCAR 等原始文件）
- 包内路径为「最短唯一前缀 / 文件名」，如 `d2.00/wf_potential.png`、`TiO2/001_v2/d2.00/wf_potential.png`
- **重复执行会覆盖**同名结果（并提示「覆盖已有」）
- **多种功函数目录**：同一构型下若同时存在 `wf/` 与 `wf_sol/`（甚至 `wf_xxx/`），会先按目录名分组让你选一类（回车默认数量最多的那类，`all` 绘制全部）；`--dir=wf_sol` 直接指定。选了 `wf_sol` 时输出名自动带后缀（`wf_potential_wf_sol.csv/.png`、`wf_potential_wf_sol_all.tar.gz`），不会和 `wf/` 的结果混淆
- 缺 `LOCPOT`/`OUTCAR`/`POSCAR` 或没有 `E-fermi` 的 `wf/` 会被跳过并列出

**批量模式额外产出（放在执行目录）**

| 文件 | 内容 |
|---|---|
| `wf_potential_merged_raw.csv` | 第一列 `z_Angstrom`，之后每个 `d*` 占一列，值为**未扣**费米能级的绝对势 |
| `wf_potential_merged_shifted.csv` | 同上，但每条曲线各自减去自己的 `E_Fermi` |
| `wf_potential_merged.png` | 所有曲线叠加图（viridis 色带，红色虚线为 `E_f`）|

这几份文件既留在执行目录，也会打进 `wf_potential_all.tar.gz` 的**根目录**；各 `wf/` 里的单条 `wf_potential.csv/.png` 仍然保留。
```bash
cd ~/vasp/wf/CIF/Al/001/H2O/d2.00
python vaspflow.py wf plot            # 自动进 wf/
# 得到 wf/wf_potential.png 与 wf/wf_potential.csv
```

#### `wf report [容器目录]` —— 功函数汇总报表
**执行**：在同一容器目录执行（`wf batch` 的作业算完后）。
**作用**：逐个读取 `<subdir>/wf/`：
- `E_Fermi` ← `OUTCAR` 的 `E-fermi :`
- `E_vacuum` ← `LOCPOT` 的**平面平均**在真空区的**平台值**（真空区 = 原子最高点之上，取其中段均值）
- **功函数 = E_vacuum − E_Fermi**
**产出**：容器目录下的 `wf_report.csv`（`config,E_fermi_eV,E_vac_eV,work_function_eV,note`）与 `wf_report.md`（带区间与平均值的表格）。
**只出报表、不打包** —— 需要把各构型的 `LOCPOT` 收集起来时用 `pack --name=LOCPOT`（在体系根目录执行，保留完整层级）。
**返回码**：全部成功 `0`，否则 `1`。
```bash
cd ~/vasp/wf/CIF/Mo/001/H2O
python vaspflow.py wf batch --no-submit      # 先装配检查
python vaspflow.py wf batch                  # 提交
# 等作业算完
python vaspflow.py wf report                 # 生成 wf_report.csv / .md
```

**执行**：默认输出目录 **`wf/`**。
**作用**：表面静电势与功函数计算。自动定位真空层法向轴，开启 `LVHAR`/`LVTOT` 及对应方向的 `IDIPOL` 偶极矩修正。

> 以下三个命令的代码在 `esc/charge_density/`（`chg_profile.py` / `cdd.py` / `cdd_delta.py`）。


### 两种执行模式

```
[*] 打包模式 ——
      [1] 单一层级：选一层，再从这一层的文件里挑几个打包
      [2] 多层级：选几层（如 1 和 3），把每层里指定文件名的文件都打进去
  [?] 选择模式 (1/2, 回车默认 1):
```

| 模式 | 交互 | 命令行 |
|---|---|---|
| **1 单一层级** | 选 depth → 看该层文件与覆盖率 → 挑文件 | `pack --mode=single --depth=3 --name=wf_report.csv` |
| **2 多层级** | 选几个 depth（如 `1 3`）→ 输入文件名（如 `CHGCAR POSCAR`）| `pack --mode=multi --levels=1,3 --name=CHGCAR,POSCAR` |

模式 2 的包内路径**保留相对层级**，所以不同深度的同名文件不会互相覆盖：

```
a/CHGCAR
a/cdd/CHGCAR
b/CHGCAR
b/cdd/CHGCAR
```

`--depth=1,3` 这种逗号写法会**自动**进模式 2。

---


### cdd 分子识别的成键容差

`cdd --task=molecule --formula=H2O` 的成键判据默认为：含 H 的键 1.25 Å、其它键 1.12×(r_i+r_j)。
可用 `--bond-tolerance=1.1` 整体缩放（默认 1.0）。


### pack 的同名文件夹

多个文件夹同名时（如 `A/x` 与 `B/x`），压缩包前缀自动用 `<父目录>_<名>` 去重；也可用 `--tag=` 显式指定前缀。


### check 的 JSON 输出

`check gpu --json`、`check cpu --json`、`check slurm --json` 输出机器可读 JSON。
