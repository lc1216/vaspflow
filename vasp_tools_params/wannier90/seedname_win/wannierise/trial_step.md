# trial_step

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-trial_step)

| 字段 | 值 |
| --- | --- |
| 参数 | `trial_step` |
| 类型 | real(kind=dp) |
| 默认值 | 2 |

## 官方文档

The value of the trial step for the parabolic fit in the line search
minimisation used in the minimisation of the spread function. Cannot be
used in conjunction with `fixed_step` (see below). If the minimisation
procedure doesn't converge, try decreasing the value of `trial_step` to
give a more accurate line search.

The default value is 2.0
