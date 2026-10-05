# VASP 生态工具参数总表

| 工具 | 参数数 | 层级组数 | 数据文件 |
| --- | --- | --- | --- |
| [Wannier90](wannier90/WANNIER90.md) | 248 | 13 | [wannier90/wannier90_params.json](wannier90/wannier90_params.json) |
| [VTST](vtst/VTST.md) | 42 | 5 | [vtst/vtst_params.json](vtst/vtst_params.json) |
| [VASPsol](vaspsol/VASPSOL.md) | 26 | 5 | [vaspsol/vaspsol_params.json](vaspsol/vaspsol_params.json) |

## Wannier90（248 个参数）

| 层级 | 参数数 | 说明 |
| --- | --- | --- |
| [System](wannier90/seedname_win/system/_INDEX.md) | 13 | 体系设置：单元格、k 点网格、投影基组、Shells |
| [Job Control](wannier90/seedname_win/job_control/_INDEX.md) | 14 | 任务控制：读写文件、重启、打印级别、单位 |
| [Disentanglement](wannier90/seedname_win/disentanglement/_INDEX.md) | 15 | 解纠缠：能量窗口与收敛控制 |
| [Wannierise](wannier90/seedname_win/wannierise/_INDEX.md) | 23 | Wannierise：展宽最小化的迭代与收敛 |
| [Post-Processing](wannier90/seedname_win/post_processing/_INDEX.md) | 55 | 后处理：能带/费米面绘图、输运、hopping 输出 |
| [Global variables](wannier90/postw90/global_variables/_INDEX.md) | 27 | postw90 全局量：后处理 k 网格、有效模型、能带插值 |
| [DOS](wannier90/postw90/dos/_INDEX.md) | 13 | 态密度（dos_task） |
| [kpath](wannier90/postw90/kpath/_INDEX.md) | 4 | 沿 k 路径的能带（kpath_task） |
| [kslice](wannier90/postw90/kslice/_INDEX.md) | 7 | k 空间切面 / 费米面（kslice_task） |
| [berry](wannier90/postw90/berry/_INDEX.md) | 32 | Berry 相位：反常霍尔、圆二色、位移电流等（berry_task） |
| [Gyrotropic](wannier90/postw90/gyrotropic/_INDEX.md) | 16 | 旋光（gyrotropic_task） |
| [BoltzWann](wannier90/postw90/boltzwann/_INDEX.md) | 26 | BoltzWann 玻尔兹曼输运（boltzwann） |
| [Generic Band Interpolation](wannier90/postw90/generic_band_interpolation/_INDEX.md) | 3 | 通用能带插值（geninterp） |

其中在官方示例里出现过的键 **168** 个，见 [`wannier90/COMMON_KEYS.md`](wannier90/COMMON_KEYS.md)。

## VTST（42 个参数）

| 层级 | 参数数 | 说明 |
| --- | --- | --- |
| [NEB](vtst/neb/_INDEX.md) | 8 | Nudged Elastic Band / CI-NEB：最小能量路径与鞍点搜索 |
| [Dimer](vtst/dimer/_INDEX.md) | 3 | Dimer 方法：只已知一个初态时寻找鞍点 |
| [Lanczos](vtst/lanczos/_INDEX.md) | 7 | Lanczos 方法：求最低曲率模式并沿其寻找鞍点 |
| [Optimizers](vtst/optimizers/_INDEX.md) | 36 | VTST 提供的离子/结构优化器（IOPT 系列） |
| [Dynamical Matrix](vtst/dymmat/_INDEX.md) | 6 | 有限差分动力学矩阵：振动模式与反应前置因子 |

其中在官方示例里出现过的键 **13** 个，见 [`vtst/COMMON_KEYS.md`](vtst/COMMON_KEYS.md)。

## VASPsol（26 个参数）

| 层级 | 参数数 | 说明 |
| --- | --- | --- |
| [General](vaspsol/general/_INDEX.md) | 5 | 通用开关：是否开启溶剂化、溶剂化模型选择 |
| [Cavity definition](vaspsol/cavity/_INDEX.md) | 4 | 空腔定义：vdW 空腔判据与空腔生成自由能 |
| [Solvent specification](vaspsol/solvent/_INDEX.md) | 8 | 溶剂物性：介电常数、分子数密度、溶剂半径 |
| [Electrolyte specification](vaspsol/electrolyte/_INDEX.md) | 6 | 电解质：离子浓度、价态、德拜屏蔽 |
| [Constant potential calculations](vaspsol/constant_potential/_INDEX.md) | 3 | 恒电位（grand canonical）计算 |

其中在官方示例里出现过的键 **5** 个，见 [`vaspsol/COMMON_KEYS.md`](vaspsol/COMMON_KEYS.md)。

---

由 `fetch_tool_params.py` 自动生成；每个参数的详细文档在其所属层级目录下。
LOBSTER 的资料由 `fetch_lobster.py` 生成，见 [`lobster/`](lobster/README.md)。

<!-- LOBSTER-SECTION -->
## LOBSTER（61 个 lobsterin 关键词）

| 层级 | 参数数 | 说明 |
| --- | --- | --- |
| [Standard commands](lobster/lobsterin/standard/_INDEX.md) | 33 | 标准命令：日常分析最常改的这些（都可选，不写就用默认） |
| [For experts only](lobster/lobsterin/experts/_INDEX.md) | 28 | 专家命令：只在明确知道后果时才用 |
| [Output files](lobster/output_files/_INDEX.md) | 33 | 手册 §3.1 的输出文件（不是参数，但是 LOBSTER 的产出清单）|

另有 FAQ 53 条、CHANGELOG 13 段、论文摘要，见 [`lobster/`](lobster/README.md)。
常用键清单见 [`lobster/COMMON_KEYS.md`](lobster/COMMON_KEYS.md)。
