# shc_bandshift_firstband

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-shc_bandshift_firstband)

| 字段 | 值 |
| --- | --- |
| 参数 | `shc_bandshift_firstband` |
| 类型 | integer |
| 默认值 | No default |

## 官方文档

Index of the first conduction band to shift.

That means that all bands with index
$i\ge {\tt shc\_bandshift\_firstband}$ will be shifted by
`shc_bandshift_energyshift`, if `shc_bandshift` is `true`.

The units are eV. No default value; if `shc_bandshift` is `true`, this
flag must be provided.
