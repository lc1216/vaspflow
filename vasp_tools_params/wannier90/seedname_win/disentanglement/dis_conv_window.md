# dis_conv_window

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-dis_conv_window)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_conv_window` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

In the disentanglement procedure, the minimisation is said to be
converged if the fractional change in the spread between successive
iterations is less than `dis_conv_tol` for `dis_conv_window` iterations.

The default value of this parameter is 3.
