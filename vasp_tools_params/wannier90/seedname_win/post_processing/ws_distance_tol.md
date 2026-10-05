# ws_distance_tol

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-ws_distance_tol)

| 字段 | 值 |
| --- | --- |
| 参数 | `ws_distance_tol` |
| 类型 | real(kind=dp) |
| 默认值 | $10^{-5}$ |

## 官方文档

Tolerance when determining whether two values
$\|\mathbf{d}_{ij\mathbf{R}} + \tilde{\mathbf{R}}_{nml} \|$ and
$\|\mathbf{d}_{ij\mathbf{R}} + \tilde{\mathbf{R}}_{n'm'l'} \|$ (as
defined in
chapter Some notes on the interpolation)
for the shortest distance between two
Wannier functions are equivalent. If the difference in distance (in
Angstrom) is less than `ws_distance_tol`, they are taken to be
equivalent.

The default value is $10^{-5}$.
