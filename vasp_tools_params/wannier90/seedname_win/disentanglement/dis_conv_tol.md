# dis_conv_tol

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-dis_conv_tol)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_conv_tol` |
| 类型 | real(kind=dp) |
| 默认值 | 1 |

## 官方文档

In the disentanglement procedure, the minimisation of
$\Omega_{\mathrm{I}}$ is said to be converged if the fractional change
in the gauge-invariant spread between successive iterations is less than
`dis_conv_tol` for `dis_conv_window` iterations. Units are Å$^2$.

The default value is 1.0E-10
