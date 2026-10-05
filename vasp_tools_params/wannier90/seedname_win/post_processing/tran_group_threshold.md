# tran_group_threshold

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-tran_group_threshold)

| 字段 | 值 |
| --- | --- |
| 参数 | `tran_group_threshold` |
| 类型 | real(kind=dp) |
| 默认值 | — |

## 官方文档

Used to group and sort Wannier functions according to the positions of
their centres. Wannier functions in a group are within
`tran_group_threshold` from one another in `x,y` and `z` directions.
Units are Å

The default is 0.15
