# dos_smr_fixed_en_width

> 来源：[wannier90 · DOS](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-dos_smr_fixed_en_width)

| 字段 | 值 |
| --- | --- |
| 参数 | `dos_smr_fixed_en_width` |
| 类型 | real(kind=dp) |
| 默认值 | — |

## 官方文档

Overrides the `smr_fixed_en_width` global variable (see
Sec. Global variables).

Note that if the width is smaller than twice the energy step
`dos_energy_step`, the DOS will be unsmeared (thus the default is to
have an unsmeared DOS).
