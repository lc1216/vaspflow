# boltz_dos_energy_min

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-boltz_dos_energy_min)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_dos_energy_min` |
| 类型 | real(kind=dp) |
| 默认值 | minval(eigval)-0 |

## 官方文档

The minimum value for the energy grid for the calculation of the DOS.

The units are eV. The default value is `minval(eigval)-0.6667`, where
`minval(eigval)` i s the minimum eigenvalue returned by the ab-initio
code on the ab-initio $q$ me sh.
