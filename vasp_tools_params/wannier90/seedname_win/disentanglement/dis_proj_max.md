# dis_proj_max

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dis_proj_max)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_proj_max` |
| 类型 | real(kind=dp) |
| 默认值 | No default |

## 官方文档

The upper bound for the projectability disentanglement procedure. For
states with projectability larger than or equal to `dis_proj_max`, they
will be freezed in the disentanglement procedure, i.e., similar to the
case of inside the inner energy window.

No unit.

There is no default value: either set both `dis_proj_min` and
`dis_proj_max` explicitly (e.g. 0.01 and 0.95), or leave both unset to
have them determined automatically (see `dis_proj_auto`).
