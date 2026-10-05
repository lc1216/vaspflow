# precond

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-precond)

| 字段 | 值 |
| --- | --- |
| 参数 | `precond` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Whether or not to use preconditioning to speed up the minimization of
the spreads. This is based on the same idea as the classical
Teter-Payne-Allan preconditioning for DFT and dampens the
high-frequency oscillations of the gradient due to contributions from
large real lattice vectors. It is useful when the optimization is slow,
especially on fine grids. When `optimisation<3`, this uses a slower
algorithm to save memory.

The default value is `false`.
