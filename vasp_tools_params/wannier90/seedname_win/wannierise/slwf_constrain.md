# slwf_constrain

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-slwf_constrain)

| 字段 | 值 |
| --- | --- |
| 参数 | `slwf_constrain` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If `slwf_constrain=true`, then the centres of the objective Wannier
functions are constrained to either the centres of the first `slwf_num`
orbitals in the `projections` block or to new positions specified in the
`slwf_centres` block (see
Sec. Constraints on centres). In this case,
a modified spread
functional, $\Omega_c$, with the addition of a constraint term, as
described in Ref. 5.

The default is `false`
