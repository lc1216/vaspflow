# Solvent specification

溶剂物性：介电常数、分子数密度、溶剂半径

共 8 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`EB_K`](EB_K.md) | 78.4 | — | — | Bulk dielectric constant of the solvent |
| [`LNLDIEL`](LNLDIEL.md) | .TRUE. | — | — | * LNLDIEL = use a nonlinear dielectric screening model * LNLDIEL =.FALSE. use a linear dielectric screening model |
| [`EPSILON_INF`](EPSILON_INF.md) | 1.78 | — | — | Bulk optical dielectric constant of the solvent |
| [`N_MOL`](N_MOL.md) | 0.0335 | — | — | Density of solvent molecules in the bulk (Å-3) |
| [`P_MOL`](P_MOL.md) | 0.50 | — | — | Dipole moment of a solvent molecule (e-Å) |
| [`R_SOLV`](R_SOLV.md) | 1.40 | — | — | Solvent radius (Å) for constructing the solvent cavity |
| [`R_DIEL`](R_DIEL.md) | 1.00 | — | — | Dielectric radius (Å) for constructing the dielectric cavity |
| [`R_B`](R_B.md) | A_K | — | — | Smearing length (Å) for the bound charge, used to reduce FFT truncation error |

---

由 `fetch_tool_params.py` 自动生成；上游：[vaspsol]()。
