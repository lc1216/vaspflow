# boltz_kmesh

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#integer-boltz_kmesh)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_kmesh` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

It determines the interpolation $k$ mesh used to calculate the TDF (from
which the transport coefficient are calculated). If
`boltz_calc_also_dos` is `true`, the same $k$ mesh is used also for the
DOS. Overrides the `kmesh` global variable (see
Sec. Global variables).
