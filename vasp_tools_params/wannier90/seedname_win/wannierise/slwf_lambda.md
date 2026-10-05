# slwf_lambda

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-slwf_lambda)

| 字段 | 值 |
| --- | --- |
| 参数 | `slwf_lambda` |
| 类型 | real(kind=dp) |
| 默认值 | — |

## 官方文档

The value of the Lagrange multiplier $\lambda$ for the constraint term
in term added to modify the spread functional:
$\lambda \sum_{n=1}^{J'} \left(\overline{\mathbf{r}}_n - \mathbf{r}_{0n}\right)^2$,
where $J'$ is `slwf_num`, and $\overline{\mathbf{r}}_{n}$ and
$\mathbf{r}_{0n}$ are the centre and target centre, respectively, for
the $n^{\text{th}}$ objective WF.

The default is `0.0`.
