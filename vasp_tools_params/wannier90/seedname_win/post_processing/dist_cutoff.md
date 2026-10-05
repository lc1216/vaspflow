# dist_cutoff

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dist_cutoff)

| 字段 | 值 |
| --- | --- |
| 参数 | `dist_cutoff` |
| 类型 | real(kind=dp) |
| 默认值 | 1000 |

## 官方文档

The largest distance between two WFs for which the Hamiltonian matrix
element is retained and used in the band interpolation (when
`bands_plot_mode = cut`) or in the transport calculation.
Units are Å.

The default value is 1000.0.
