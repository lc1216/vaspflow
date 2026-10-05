# dist_cutoff_hc

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dist_cutoff_hc)

| 字段 | 值 |
| --- | --- |
| 参数 | `dist_cutoff_hc` |
| 类型 | real(kind=dp) |
| 默认值 | the value of |

## 官方文档

As `dist_cutoff`, but applied only when building the Hamiltonian of the
conductor region `hC` in an automated lcr transport calculation (see
Section
Automated lcr Transport Calculations: The 2c2 Geometry).
This makes it possible to keep longer-range matrix elements inside the
conductor than in the leads. Units are Å.

The default value is the value of `dist_cutoff`.
