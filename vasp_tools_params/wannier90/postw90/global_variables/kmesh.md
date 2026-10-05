# kmesh

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-kmesh)

| 字段 | 值 |
| --- | --- |
| 参数 | `kmesh` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

Dimensions of the interpolation grid used in `postw90.x`.

*Not to be confused with the `mp_grid` input flag, which instead
specifies the Monkhorst--Pack grid used in the ab-initio calculation!*

If three integers $l$ $m$ $n$ are given, the reciprocal-space cell
subtended by the three primitive translations is sampled on a uniform
$l\times m\times n$ grid (including $\Gamma$). If only one integer $m$
is given, an $m\times m\times m$ grid is used.

If you use a module which needs a k-mesh, either `kmesh_spacing` or
`kmesh` must be defined.
