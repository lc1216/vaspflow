# General

通用开关：是否开启溶剂化、溶剂化模型选择

共 5 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`LSOL`](LSOL.md) | .FALSE. | — | 1 | * LSOL =.TRUE. turn on solvation * LSOL = turn off solvation |
| [`ISOL`](ISOL.md) | 1 | — | 1 | * ISOL = use the linear+local solvation model from the original VASPsol implementation * ISOL = 2 use the nonlinear+nonlocal solvation model |
| [`LSOL_SCF`](LSOL_SCF.md) | .TRUE. | — | — | * LSOL_SCF = include solvation in the SCF cycle * LSOL_SCF =.FALSE. (not recommended) do not include solvation in the SCF cycle, only as a correction  |
| [`SOLTEMP`](SOLTEMP.md) | 298 | — | — | Set the simulation temperature in K |
| [`A_K`](A_K.md) | 0.125 | — | — | Set the smoothing length (Å) for eliminating FFT errors. The default value works well for the standard FFT grid used to represent the charge density i |

---

由 `fetch_tool_params.py` 自动生成；上游：[vaspsol]()。
