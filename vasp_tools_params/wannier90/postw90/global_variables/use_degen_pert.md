# use_degen_pert

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-use_degen_pert)

| 字段 | 值 |
| --- | --- |
| 参数 | `use_degen_pert` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, the band gradients needed for the Berry-phase, gyrotropic and
BoltzWann calculations are obtained, within each group of degenerate
bands, by diagonalising the matrix of $\partial H/\partial k$ over that
group (degenerate perturbation theory, Eq. (31) of
2), instead of simply taking the
diagonal elements. This removes the spurious band gradients that the
naive expression gives at degeneracies.

The default value is `false`.
