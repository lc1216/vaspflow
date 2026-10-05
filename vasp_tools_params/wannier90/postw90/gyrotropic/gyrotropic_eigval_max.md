# gyrotropic_eigval_max

> 来源：[wannier90 · Gyrotropic](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-gyrotropic_eigval_max)

| 字段 | 值 |
| --- | --- |
| 参数 | `gyrotropic_eigval_max` |
| 类型 | real(kind=dp) |
| 默认值 | the upper |

## 官方文档

Maximum energy eigenvalue of the eigenstates to be included in the
evaluation of the Natural optical activity. Units are eV.

If an inner energy window was specified, the default value is the upper
bound of the inner energy window plus 0.6667. Otherwise it is the
maximum energy eigenvalue stored in `seedname.eig` plus 0.6667.
