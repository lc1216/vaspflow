# boltz_bandshift_firstband

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-boltz_bandshift_firstband)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_bandshift_firstband` |
| 类型 | integer |
| 默认值 | No default |

## 官方文档

Index of the first conduction band to shift.

That means that all bands with index
$i\ge {\tt boltz\_bandshift\_firstband}$ will be shifted by
`boltz_bandshift_energyshift`, if `boltz_bandshift` is `true`.

The units are eV. No default value; if `boltz_bandshift` is `true`, this
flag must be provided.
