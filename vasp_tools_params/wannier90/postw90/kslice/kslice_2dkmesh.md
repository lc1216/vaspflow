# kslice_2dkmesh

> 来源：[wannier90 · kslice](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-kslice_2dkmesh2)

| 字段 | 值 |
| --- | --- |
| 参数 | `kslice_2dkmesh` |
| 类型 | integer(2) |
| 默认值 | — |

## 官方文档

Dimensions of the $k$-point grid covering the slice. If two integers $m$
$n$ are given, the slice is sampled on a uniform $m\times n$ grid. If
only one integer $m$ is given, an $m\times m$ grid is used.

The default value for `kslice_kmesh` is 50.
