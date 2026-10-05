# hr_cutoff

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-hr_cutoff)

| 字段 | 值 |
| --- | --- |
| 参数 | `hr_cutoff` |
| 类型 | real(kind=dp) |
| 默认值 | 0 |

## 官方文档

The absolute value of the smallest matrix element of the Hamiltonian in
the WF basis. If $h_{mn}(\mathbf{R})>\:$`hr_cutoff`, then the matrix
element $h_{mn}(\mathbf{R})$ is retained and used in the band structure
interpolation (when `bands_plot_mode = cut`) or in the
transport calculation. Otherwise it is deemed to be insignificant and is
discarded. Units are eV.

The default value is 0.0.
