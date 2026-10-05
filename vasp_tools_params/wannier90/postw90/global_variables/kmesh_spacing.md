# kmesh_spacing

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-kmesh_spacing)

| 字段 | 值 |
| --- | --- |
| 参数 | `kmesh_spacing` |
| 类型 | real(kind=dp) |
| 默认值 | — |

## 官方文档

An alternative way of specifying the interpolation grid. This flag
defines the minimum distance for neighboring $k$ points along each of
the three directions in $k$ space.

The units are Å$^{-1}$.

If you use a module which needs a k-mesh, either `kmesh_spacing` or
`kmesh` must be defined.
