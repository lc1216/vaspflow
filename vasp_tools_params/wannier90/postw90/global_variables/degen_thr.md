# degen_thr

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-degen_thr)

| 字段 | 值 |
| --- | --- |
| 参数 | `degen_thr` |
| 类型 | real(kind=dp) |
| 默认值 | $10^{-4}$ |

## 官方文档

Two consecutive bands are treated as degenerate, when `use_degen_pert`
is `true`, if their energies differ by less than `degen_thr`. Groups of
more than two degenerate bands are built by applying the same criterion
to successive pairs.

Units are eV. The default value is $10^{-4}$.
