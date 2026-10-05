# sc_w_thr

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-sc_w_thr)

| 字段 | 值 |
| --- | --- |
| 参数 | `sc_w_thr` |
| 类型 | real(kind=dp) |
| 默认值 | 5 |

## 官方文档

Parameter $\alpha_{t}$ for speeding up the frequency integration in
shift-current calculations. It settles the frequency threshold
$\omega_{t}=\alpha_{t}\eta_{n{\bf k}}$ (a factor times the broadening)
beyond which the delta functions are taken as zero.

The default value is 5.0.
