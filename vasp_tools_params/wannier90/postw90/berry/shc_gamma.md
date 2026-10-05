# shc_gamma

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-shc_gamma)

| 字段 | 值 |
| --- | --- |
| 参数 | `shc_gamma` |
| 类型 | integer |
| 默认值 | 3 |

## 官方文档

The $\gamma$ index of spin Hall conductivity
$\sigma_{\alpha\beta}^{\text{spin}\gamma}$, i.e. the spin direction of
spin current. Possible values are `1`, `2` and `3`, representing the
`x`, `y` and `z` directions respectively.

The default value is `3`.

If all the `shc_alpha`, `shc_beta` and `shc_gamma` are set as default
values, the $\sigma_{xy}^{\text{spin}z}$ is computed.
