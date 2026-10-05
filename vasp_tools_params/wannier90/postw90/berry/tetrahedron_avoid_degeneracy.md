# tetrahedron_avoid_degeneracy

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-tetrahedron_avoid_degeneracy)

| 字段 | 值 |
| --- | --- |
| 参数 | `tetrahedron_avoid_degeneracy` |
| 类型 | real(kind=dp) |
| 默认值 | $3\times10^{-4}$ |

## 官方文档

Threshold below which a band splitting at a corner of a tetrahedron is
treated as an accidental degeneracy rather than a real one. The splitting
is then replaced by `tetrahedron_avoid_degeneracy`, keeping its sign, and
the corresponding matrix element is set to zero so that the pair of bands
does not contribute. This is applied to the zero-frequency contribution
only, and is used only if `tetrahedron_method = true`.

Units are eV. The default value is $3\times10^{-4}$.
