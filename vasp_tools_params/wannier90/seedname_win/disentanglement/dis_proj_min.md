# dis_proj_min

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dis_proj_min)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_proj_min` |
| 类型 | real(kind=dp) |
| 默认值 | No default |

## 官方文档

The lower bound for the projectability disentanglement procedure.

For states with projectabilities smaller than `dis_proj_min`, they will
be discarded in the disentanglement procedure, i.e., similar to the case
of outside of the outer energy window.

For states with projectabilities larger than or equal to `dis_proj_min`,
they will be included in the disentanglement procedure, i.e., similar to
the case of inside the outer energy window.

No unit.

There is no default value: either set both `dis_proj_min` and
`dis_proj_max` explicitly (e.g. 0.01 and 0.95), or leave both unset to
have them determined automatically (see `dis_proj_auto`).
