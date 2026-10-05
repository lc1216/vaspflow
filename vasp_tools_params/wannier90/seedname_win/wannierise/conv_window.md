# conv_window

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-conv_window)

| 字段 | 值 |
| --- | --- |
| 参数 | `conv_window` |
| 类型 | integer |
| 默认值 | -1 |

## 官方文档

If `conv_window`$\:>1$, then the minimisation is said to be converged if
the change in $\Omega$ over `conv_window` successive iterations is less
than `conv_tol`. Otherwise, the minimisation proceeds for num_iter
iterations (default).

The default value is -1
