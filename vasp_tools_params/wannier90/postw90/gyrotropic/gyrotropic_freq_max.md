# gyrotropic_freq_max

> 来源：[wannier90 · Gyrotropic](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-gyrotropic_freq_max)

| 字段 | 值 |
| --- | --- |
| 参数 | `gyrotropic_freq_max` |
| 类型 | real(kind=dp) |
| 默认值 | dis_froz_max |

## 官方文档

Upper limit of the frequency range for computing the optical activity.
Units are eV.

If an inner energy window was specified, the default value is
`dis_froz_max`-`fermi_energy`+0.6667. Otherwise it is the difference
between the maximum and the minimum energy eigenvalue stored in
`seedname.eig`, plus 0.6667.
