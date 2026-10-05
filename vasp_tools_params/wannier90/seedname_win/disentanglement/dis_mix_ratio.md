# dis_mix_ratio

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dis_mix_ratio)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_mix_ratio` |
| 类型 | real(kind=dp) |
| 默认值 | 0 |

## 官方文档

In the disentanglement procedure, the mixing parameter to use for
convergence (see pages 4-5 of Ref. 3). A value of 0.5 is a
'safe' choice. Using 1.0 (i.e., no mixing) often gives faster
convergence, but may cause the minimisation of $\Omega_{\mathrm{I}}$ to
be unstable in some cases.

Restriction: $0.0<\:$`dis_mix_ratio`$\:\leq 1.0$

The default value is 0.5
