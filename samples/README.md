# samples/ — 分析命令的最小可复现样例数据

给 `pbc` / `dbc` / `bca` / `cfs` / `rsh` 各准备一套**能在本机跑通、期望值可解析计算**的
最小输入。用途有两个：

1. 上集群之前先确认输出格式与数值口径 —— 不必等到真算完才发现列对不上；
2. 改动共享内核（窗口构造 / 能量轴参考系 / POSCAR 解析 / PDOS 列定位）后防回归。

## 怎么用

```bash
python samples/make_samples.py          # 生成到 samples/cases/（约 1.8 MB）
python samples/run_samples.py           # 跑全部命令并逐项比对期望值
python samples/run_samples.py dbc pbc   # 只跑指定命令
python samples/make_samples.py --list   # 只打印各 case 的期望值，不落盘
python samples/run_dos_batch_samples.py # dos batch 的幂等 / PDOS 融合 / 归集回归（不需要 numpy）
python samples/run_sym_cluster_samples.py # sym 的不等价原子团筛选与共掺杂枚举（纯 Python，不需要 numpy/spglib/ase）
```

依赖只有 numpy（vaspflow 本身就需要）。**不需要** vaspkit、LOBSTER、sbatch、tar。

`run_dos_batch_samples.py` 单独一个入口：它只碰 `esc/dos.py` 这条链路（不依赖 numpy），
自己造 `母容器 + 子计算 + dos/` 的临时样例，覆盖三件事——UP/DW 融合成单个
`PDOS_TOTAL_MERGED.dat`、已算完且有 PDOS 的子目录**不再提交作业**、元素级
`PDOS_<元素>_UP/DW.dat` 归集到 `<容器>/dos_all_results/<子目录>/`。临时样例写在
`samples/cases/_dos_batch_case/`（同样被 `.gitignore` 覆盖）。

`samples/cases/` 是生成物，已在 `.gitignore` 里；随时 `--clean` 重建。

## 为什么不需要 vaspkit

`pbc` / `dbc` / `bca` 只在"目标 PDOS 文件不存在"时才调用 vaspkit 115。样例把 vaspkit
的输出按调用方约定的命名（`<元素>_pdos/<标签>_pdos.dat`）预先放好，于是整条工作流走的是
**读现成文件**的分支。`cfs` / `rsh` 读的是 LOBSTER 已产出的
`RealSpaceHamiltonians.lobster`，这里直接合成该文本文件。

PDOS 文件用的就是真实 vaspkit 115 的表头形态：

```
#Energy           s          py          pz          px         dxy         dyz         dz2         dxz      dx2-y2       tot
```

## 期望值为什么可以"按位"断言

每条 PDOS 曲线都是**对称截断高斯**：

```
f(E) = A · max(0, exp(-(E-μ)²/2σ²) - exp(-W²/2))        W = 3
```

它在 ±3σ 之外**严格为 0**（所以零态密度平谷是干净的）、关于 μ **严格对称**。于是只要能量
窗覆盖整条曲线，它的一阶矩（能带中心）就**恰好等于 μ**，与窗口取多宽无关。报告里的能带中心
= μ + shift，而 shift 由能量轴参考系判定给出、也可从 fixture 直接算出 —— 因此期望值是闭式
的，而不是"看着差不多"。

唯一的例外是**金属**：它的价带在 0 eV 处被截断，能带中心是截断矩，没有闭式值。
`run_samples.py` 对这种情况改为"按报告里给出的实际窗口独立积分"再比对。

## 三个 case

| case | 体系 | 覆盖的命令 | 覆盖的关键路径 |
|---|---|---|---|
| `semiconductor_phosphate` | V1 + PO₄ 聚阴离子 + O/Na，**半导体**（有内部带隙） | `dbc` `bca` `pbc` | 能量轴参考系走**内部带隙**路线 → 判为绝对能量轴 → 自动平移 −1.75 eV；PO₄ 基团识别；TM–配体近邻配对（MIC）；前线导带窗口 |
| `metal_oxide` | 同上结构，**金属**（无内部带隙） | `dbc` `bca` | 参考系只能走 **DOSCAR 总量块 + NELECT** 路线；DOSCAR 用 ISPIN=2 的五列布局（up/dn 相加） |
| `lobster_v_oxide` | V 的 5 个 d + 两个 O 各 3 个 p（dim = 11） | `cfs` `rsh` | LOBSTER 解析（含"虚部块跳过"）；按轨道特征归入 t2g/eg；10Dq / Δexch / CFSE；V–O 跳跃积分与 α 自洽性 |

### 几何

10 × 10 × 12 Å 正交胞，9 个原子（V1 P1 O1–O6 Na1），笛卡尔坐标：

- P1 带一个 **P–O = 1.55 Å 的 PO₄ 四面体** → `pbc` 的基团识别（cut-off 1.78 Å）
- V1 与 O5/O6 各 **1.95 Å** → `bca` 的近邻配对与 `rsh` 的跳跃积分（默认 R_cut 覆盖）
- 全局序号：V1=1, P1=2, O1=3 … O6=8, Na1=9

### 期望值（半导体 case，报告里的数值 = μ + (−1.75)）

| 量 | 绝对轴 μ | 报告值 |
|---|---|---|
| V1 d 带中心 | −3.26（振幅加权：(3.0×−1.1 + 2.0×−6.5)/5） | **−5.0100** |
| V1 前线导带中心 | +4.00 | **+2.2500** |
| PO₄ 组 p 带中心 | −2.46（P1+O1…O4 平均） | **−4.2100** |
| O1 / O3 / O5 / O6 p 带中心 | −1.5 / −3.5 / −6.0 / −7.0 | −3.25 / −5.25 / −7.75 / −8.75 |
| `bca` Δ_CT(d−p) | −3.26 − (−6.5) = +3.24 | **+3.2400** |

LOBSTER case：V 在位 d 块 t2g = −1.0(×3) / eg = +1.5(×2) → **10Dq = +2.5**；少数自旋整体
上移 1.0 eV → **Δexch = 1.0**；`n_d=3, HS` → **CFSE = −3.0**；对角块 → 归属纯度 **1.000**。

## run_samples.py 检什么

1. **工作流能跑通**：非交互喂入 stdin，不抛异常、报告文件落地；
2. **参考系判定正确**：半导体报"绝对能量轴（依据: 内部带隙）"，金属报
   "DOSCAR+NELECT"，且平移量与 fixture 推算值一致；
3. **数值正确**：上表的每一项（容差 2e-3 eV，报告印 3~4 位小数）；
4. **自洽性**：`rsh` 报告里的 α 必须逐行满足 α = t/√(t²+(Δ/2)²)，且 `Regime` 分档必须
   与 `rsh.ALPHA_STRONG` / `ALPHA_INTERMEDIATE` 一致（防止报告与阈值脱钩）。

## 这套样例抓到的问题（已修）

写样例的过程本身暴露了三个真问题，都已在 `esc/pdos_common.py` 修掉：

1. **DOSCAR 表头被误认**。原判据是"前三个字段都是数字"，而 VASP5 的**原子计数行**
   （如 `72 18 18 12`）同样满足 —— 于是 NEDOS 被当成原子数、总量块从错误位置开始读，
   NELECT 积分与费米边全错。现在要求 EMAX/EMIN/EFERMI 至少两个是带小数点的浮点写法，
   并校验其后确实跟着一片数值型 DOS 行。
2. **导带窗定义错误**。旧实现取 `[0.00, 零区中点]`：那个窗口横跨带隙与价带尾巴、
   几乎不含导带态，算出来的"前线导带中心"没有物理意义（多半直接是 NaN）。现在取
   **第一个导带本身** = `[带隙终点, 下一个零区起点]`。
3. **导带窗判据与能量轴参考系不自洽**。旧规则要求零区**起点** > +0.5 eV；可能量轴
   一旦扣掉费米能，半导体的带隙就跨在 0 两侧、起点落在 −0.5…−1.5 eV，整条导带行被
   **静默丢弃**。现在改用零区的**终点**（≥ `conduction_start`，默认 0 eV）—— 这个
   判据与参考系无关。

## 两个值得知道的行为

- **参考系判定用的是各命令自己那份求和态密度**。同一目录下，`dbc` 只累加目标 TM 的
  d 态、而 `pbc`/`bca` 累加多个原子，两边的零区位置可能不同，于是**判定结果可能不同**
  （本 case 里三者恰好一致）。跨命令比较数值前请确认它们落在同一参考系 —— 报告表头的
  「能量轴参考系」段会写明。
- **`0 eV 与 E_fermi 同时落在带隙内**时，代码保守地判为"已是 E − E_F"且不平移。这是
  有意为之：此时两者几乎重合，平移量本就很小，猜错不如不动。

## 不在覆盖范围内

- `cohp`：它需要**真的跑 LOBSTER**（现场生成 `lobsterin` 并调用二进制），不属于"读现成
  VASP 输出"，因此没有样例。
- 任何依赖 `KPOINTS` / `POTCAR` / `sbatch` / `tar` 的流程（`dos`、`bader`、`wf`、
  `esc_core` 的造样流程等）：它们的瓶颈是外部工具与调度器，不是数值口径。
- 真实 vaspkit 的**自旋分辨**PDOS 列名（`up(...)/dw(...)`）：样例只覆盖 `#Energy` 单通道
  形态（即用户给的真实表头）。`find_orbital_cols` 另两种命名形态由之前的单元验证覆盖。

## 加一个 case

1. 在 `make_samples.py` 里加一个 dict：`name` / `title` / `efermi_abs` / `ispin` /
   `components`（原子标签 → `(μ, σ, 振幅)` 列表）/ `expect`（闭式期望值）；
2. 若需要新结构，改 `ATOMS` / `CELL`（注意全局序号 = 列表顺序）；
3. 在 `run_samples.py` 里加一个 `suite_*` 并挂到 `main` 的分发上。
