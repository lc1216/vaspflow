# fixed_step

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-fixed_step)

| 字段 | 值 |
| --- | --- |
| 参数 | `fixed_step` |
| 类型 | real(kind=dp) |
| 默认值 | No default |

## 官方文档

If this is given a value in the input file, then a fixed step of length
`fixed_step` (instead of a parabolic line search) is used at each
iteration of the spread function minimisation. Cannot be used in
conjunction with `trial_step`. This can be useful in cases in which
minimisation with a line search fails to converge.

There is no default value.
