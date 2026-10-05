# Electrolyte specification

电解质：离子浓度、价态、德拜屏蔽

共 6 个参数：

| 参数 | 默认值 | 类型 | 官方示例使用 | 说明 |
| --- | --- | --- | --- | --- |
| [`LAMBDA_D_K`](LAMBDA_D_K.md) | 0 | — | — | Set the Debye screening length (Å) for ISOL=1. Setting LAMBDA_D_K ≤ 0 will turn off ionic screening. Can also be used with ISOL=2 as an alternative to |
| [`LNLION`](LNLION.md) | .TRUE. | — | — | * LNLION = use a nonlinear ionic screening model * LNLION =.FALSE. use a linear ionic screening model |
| [`C_MOLAR`](C_MOLAR.md) | 0.0 | — | 1 | Concentration of the electrolyte (mol/L) |
| [`ZION`](ZION.md) | 1.0 | — | — | Electrolyte valency |
| [`D_ION`](D_ION.md) | 25/6R_ION | — | — | Packing diameter of the ions (Å), defaults to the close-packed diameter corresponding to R_ION |
| [`R_ION`](R_ION.md) | R_SOLV | — | 1 | Ionic radius (Å) for constructing the ionic cavity |

---

由 `fetch_tool_params.py` 自动生成；上游：[vaspsol]()。
