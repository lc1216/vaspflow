# VASPsol 常用键清单

排序依据：**官方示例里的实际使用次数**（VASPsol++ README 推荐的 INCAR 片段）。

- 在官方示例里出现过的键：**5** 个（本目录共收录 26 个）
- 其余 21 个没在官方示例里出现，多为专用/后处理键。

| 排名 | 键 | 使用次数 | 默认值 | 所属层级 | 说明 |
| --- | --- | --- | --- | --- | --- |
| 1 | [`C_MOLAR`](electrolyte/C_MOLAR.md) | 1 | 0.0 | Electrolyte specification | Concentration of the electrolyte (mol/L) |
| 2 | [`EFERMI_ref`](constant_potential/EFERMI_ref.md) | 1 | 0 | Constant potential calculations | Electron chemical potential with respect to vacuum. Runs a constant potential calculation… |
| 3 | [`ISOL`](general/ISOL.md) | 1 | 1 | General | * ISOL = use the linear+local solvation model from the original VASPsol implementation * … |
| 4 | [`LSOL`](general/LSOL.md) | 1 | .FALSE. | General | * LSOL =.TRUE. turn on solvation * LSOL = turn off solvation |
| 5 | [`R_ION`](electrolyte/R_ION.md) | 1 | R_SOLV | Electrolyte specification | Ionic radius (Å) for constructing the ionic cavity |

## General（有使用的 2 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`LSOL`](general/LSOL.md) | 1 | .FALSE. |
| [`ISOL`](general/ISOL.md) | 1 | 1 |

## Electrolyte specification（有使用的 2 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`C_MOLAR`](electrolyte/C_MOLAR.md) | 1 | 0.0 |
| [`R_ION`](electrolyte/R_ION.md) | 1 | R_SOLV |

## Constant potential calculations（有使用的 1 个）

| 键 | 使用次数 | 默认值 |
| --- | --- | --- |
| [`EFERMI_ref`](constant_potential/EFERMI_ref.md) | 1 | 0 |

---

由 `fetch_tool_params.py` 自动生成。
