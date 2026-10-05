# select_projections

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-select_projections)

| 字段 | 值 |
| --- | --- |
| 参数 | `select_projections` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

A list of projections to be included in the wannierisation procedure. In
the case that `num_proj` is greater than `num_wann`, this keyword allows
a subset of the projections in the projection matrices to be used. For
example, to select the projections given by the indices 2, 6, 7, 8 and
12:

`select_projections : 2, 6-8, 12`
