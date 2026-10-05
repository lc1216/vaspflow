# slwf_num

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-slwf_num)

| 字段 | 值 |
| --- | --- |
| 参数 | `slwf_num` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

The number of objective Wannier functions for selective localisation in
the selectively localised Wannier function (SLWF) method of
Ref. 5. These functions are obtained by minimising the
spread functional only with respect to the degrees of freedom of a
subset of `slwf_num` < `num_wann` functions. At convergence, the
objective WFs will have a minimum cumulative spread, whereas the
remaining `num_wann - slwf_num` functions are left unoptimised. The
initial guesses for the objective WFs are given by the first `slwf_num`
orbitals in the `projections` block. If `slwf_num = num_wann` no
selective minimisation is performed. In this case, `wannier90` will
simply generate a set of `num_wann` MLWFs.

The default is `num_wann`.
