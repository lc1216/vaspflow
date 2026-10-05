# tetrahedron_cutoff

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-tetrahedron_cutoff)

| 字段 | 值 |
| --- | --- |
| 参数 | `tetrahedron_cutoff` |
| 类型 | real(kind=dp) |
| 默认值 | $10^{-4}$ |

## 官方文档

Relative threshold used to regularise the analytic integral over a
tetrahedron. If two of the four band-energy differences at the corners of
a tetrahedron lie closer together than this fraction of
$|\bar{D}+\hbar\omega|$, where $\bar{D}$ is their mean, they are moved
apart to exactly that separation. This avoids the near-cancellation that
would otherwise appear in the denominators of the non-dissipative part of
the Kubo formula. The parameter is dimensionless, and is used only if
`tetrahedron_method = true`.

The default value is $10^{-4}$.
