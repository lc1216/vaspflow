# symmetrize_eps

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-symmetrize_eps)

| 字段 | 值 |
| --- | --- |
| 参数 | `symmetrize_eps` |
| 类型 | real(kind=dp) |
| 默认值 | 1 |

## 官方文档

Convergence threshold to check whether the symmetry condition (Eq. (19)
in Ref. 4) on the unitary matrix
$\mathbf{U}^{(\mathbf{k})}$ is satisfied or not. See also Eq. (29) in
Ref. 4. Used when `site_symmetry = .true`.

The default value is 1.0E-3.
