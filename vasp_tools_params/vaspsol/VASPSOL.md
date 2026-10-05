# VASPsol 参数总表

共 **26** 个参数（26 条参数条目，按官方层级分组；无跨层级重复。）

详细说明见各子目录。

### General（5 个参数）

通用开关：是否开启溶剂化、溶剂化模型选择

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`LSOL`](general/LSOL.md) | .FALSE. | — | 1 | * LSOL =.TRUE. turn on solvation * LSOL = turn off solvation |
| [`ISOL`](general/ISOL.md) | 1 | — | 1 | * ISOL = use the linear+local solvation model from the original VASPsol implementation * ISOL = 2 use the nonlinear+nonlocal solvation model |
| [`LSOL_SCF`](general/LSOL_SCF.md) | .TRUE. | — | — | * LSOL_SCF = include solvation in the SCF cycle * LSOL_SCF =.FALSE. (not recommended) do not include solvation in the SCF cycle, only as a correction at the end |
| [`SOLTEMP`](general/SOLTEMP.md) | 298 | — | — | Set the simulation temperature in K |
| [`A_K`](general/A_K.md) | 0.125 | — | — | Set the smoothing length (Å) for eliminating FFT errors. The default value works well for the standard FFT grid used to represent the charge density in VASP. |

### Cavity definition（4 个参数）

空腔定义：vdW 空腔判据与空腔生成自由能

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`NC_K`](cavity/NC_K.md) | 0.0025（默认条件：ISOL=1） | — | — | NC_K = Cut-off charge density (e/Å3) for determining the vdW cavity |
| [`SIGMA`](cavity/SIGMA.md) | 0.6 | — | — | Smoothness of the cavity transition. Increasing this value will make the cavity transition smoother, decreasing will make it sharper. |
| [`TAU`](cavity/TAU.md) | 5.25e-4（默认条件：ISOL=1） | — | — | TAU = Effective surface tension (eV/Å2) for computing the cavity formation free energy |
| [`R_CAV`](cavity/R_CAV.md) | 0. | — | — | Offset (Å) for determining the solute surface area used for calculating the cavity formation free energy |

### Solvent specification（8 个参数）

溶剂物性：介电常数、分子数密度、溶剂半径

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`EB_K`](solvent/EB_K.md) | 78.4 | — | — | Bulk dielectric constant of the solvent |
| [`LNLDIEL`](solvent/LNLDIEL.md) | .TRUE. | — | — | * LNLDIEL = use a nonlinear dielectric screening model * LNLDIEL =.FALSE. use a linear dielectric screening model |
| [`EPSILON_INF`](solvent/EPSILON_INF.md) | 1.78 | — | — | Bulk optical dielectric constant of the solvent |
| [`N_MOL`](solvent/N_MOL.md) | 0.0335 | — | — | Density of solvent molecules in the bulk (Å-3) |
| [`P_MOL`](solvent/P_MOL.md) | 0.50 | — | — | Dipole moment of a solvent molecule (e-Å) |
| [`R_SOLV`](solvent/R_SOLV.md) | 1.40 | — | — | Solvent radius (Å) for constructing the solvent cavity |
| [`R_DIEL`](solvent/R_DIEL.md) | 1.00 | — | — | Dielectric radius (Å) for constructing the dielectric cavity |
| [`R_B`](solvent/R_B.md) | A_K | — | — | Smearing length (Å) for the bound charge, used to reduce FFT truncation error |

### Electrolyte specification（6 个参数）

电解质：离子浓度、价态、德拜屏蔽

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`LAMBDA_D_K`](electrolyte/LAMBDA_D_K.md) | 0 | — | — | Set the Debye screening length (Å) for ISOL=1. Setting LAMBDA_D_K ≤ 0 will turn off ionic screening. Can also be used with ISOL=2 as an alternative to C_MOLAR. |
| [`LNLION`](electrolyte/LNLION.md) | .TRUE. | — | — | * LNLION = use a nonlinear ionic screening model * LNLION =.FALSE. use a linear ionic screening model |
| [`C_MOLAR`](electrolyte/C_MOLAR.md) | 0.0 | — | 1 | Concentration of the electrolyte (mol/L) |
| [`ZION`](electrolyte/ZION.md) | 1.0 | — | — | Electrolyte valency |
| [`D_ION`](electrolyte/D_ION.md) | 25/6R_ION | — | — | Packing diameter of the ions (Å), defaults to the close-packed diameter corresponding to R_ION |
| [`R_ION`](electrolyte/R_ION.md) | R_SOLV | — | 1 | Ionic radius (Å) for constructing the ionic cavity |

### Constant potential calculations（3 个参数）

恒电位（grand canonical）计算

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`EFERMI_ref`](constant_potential/EFERMI_ref.md) | 0 | — | 1 | Electron chemical potential with respect to vacuum. Runs a constant potential calculation when EFERMI_ref < 0 |
| [`EFERMI_tol`](constant_potential/EFERMI_tol.md) | 0 | — | — | Convergence criteria for the Fermi level. If EFERMI_tol ≤ 0, it is set to 10×EDIFF |
| [`capacitance_init`](constant_potential/capacitance_init.md) | 1.0 | — | — | Initial guess for the capacitance of the unit cell (e/V), used for updating the number of electrons |

## 原始版 VASPsol 增量参数（2 个）

| 参数 | 说明 |
| --- | --- |
| `LRHOB` | 把束缚电荷密度按 CHGCAR 格式写成 RHOB 文件（原始版 VASPsol 文档；VASPsol++ 里对应功能由 LVHAR/LVTOT 触发写出 RHOB 等文件）。 |
| `EB_k` | 溶剂的相对介电常数（原始版 VASPsol 文档里的写法，VASPsol++ 中写作 EB_K）。 |

## 官方推荐的 INCAR 片段

```text
LSOL = .TRUE.
ISOL = 2
C_MOLAR = 1.0        # set to the electrolyte concentration in mol/L
R_ION = 4.0          # set to the ionic radius in Angstrom
EFERMI_ref = -4.57   # set to the electron chemical potential in eV (read how to determine this value above)
```

---

由 `fetch_tool_params.py` 自动生成。
