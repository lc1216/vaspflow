# scissors_shift

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-scissors_shift)

| 字段 | 值 |
| --- | --- |
| 参数 | `scissors_shift` |
| 类型 | real(kind=dp) |
| 默认值 | 0 eV (i |

## 官方文档

Scissors shift applied to the conduction bands.

Note

This variable is deprecated and will be removed in future
versions of the code. This applies the scissors shift only to the
Hamiltonian, but also other matrices might need to be updated if a
scissors shift is applied. If you are using BoltzWann, consider using
`boltz_bandshift` instead. If you are calculating spin Hall
conductivity, consider using `shc_bandshift` instead.

The units are eV. The default value is 0 eV (i.e., no scissors shift
applied).
