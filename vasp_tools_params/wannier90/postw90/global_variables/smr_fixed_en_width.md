# smr_fixed_en_width

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-smr_fixed_en_width)

| 字段 | 值 |
| --- | --- |
| 参数 | `smr_fixed_en_width` |
| 类型 | real(kind=dp) |
| 默认值 | 0 eV |

## 官方文档

Energy width for the smearing function for the DOS. Used only if
`adpt_smr` is `false`.

The units are eV. The default value is 0 eV. Note that if the width is
smaller than twice the energy step (e.g. `dos_energy_step` for the `dos`
module), the DOS will be unsmeared (thus the default is to have an
unsmeared properties when `adpt_smr` is set to `false`.).
