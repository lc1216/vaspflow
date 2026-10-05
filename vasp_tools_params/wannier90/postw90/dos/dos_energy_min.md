# dos_energy_min

> 来源：[wannier90 · DOS](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-dos_energy_min)

| 字段 | 值 |
| --- | --- |
| 参数 | `dos_energy_min` |
| 类型 | real(kind=dp) |
| 默认值 | the minimum value of the energy eigenvalues stored |

## 官方文档

Lower limit of the energy range for computing the DOS. Units are eV.

The default value is the minimum value of the energy eigenvalues stored
in `seedname.eig`, minus 0.6667.
