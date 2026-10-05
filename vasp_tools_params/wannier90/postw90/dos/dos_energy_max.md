# dos_energy_max

> 来源：[wannier90 · DOS](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-dos_energy_max)

| 字段 | 值 |
| --- | --- |
| 参数 | `dos_energy_max` |
| 类型 | real(kind=dp) |
| 默认值 | the upper |

## 官方文档

Upper limit of the energy range for computing the DOS. Units are eV.

If an inner energy window was specified, the default value is the upper
bound of the innter energy window, plus 0.6667. Otherwise it is the
maximum value of the energy eigenvalues stored in `seedname.eig`, plus
0.6667.
