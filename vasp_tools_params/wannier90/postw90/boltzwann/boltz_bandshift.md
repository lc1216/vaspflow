# boltz_bandshift

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-boltz_bandshift)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_bandshift` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Shift all conduction bands by a given amount (defined by
`boltz_bandshift_energyshift`).

Note

this flag slightly differs from the global `scissors_shift` flag:
with `boltz_bandshift`, an exact rigid shift is applied *after*
interpolation; `scissors_shift` applies instead the shift *before*
interpolation. As a consequence, results may slightly differ (and this
is why we provide both possibilities). Note also that with
`scissors_shift` you have to provide the number of valence bands
`num_valence_bands`, while with `boltz_bandshift` you should provide the
first band to shift `boltz_bandshift_firstband` =
`num_valence_bands`$+1$.

The default value is `false`.
