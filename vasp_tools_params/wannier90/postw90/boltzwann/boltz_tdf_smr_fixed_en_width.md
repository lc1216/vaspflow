# boltz_tdf_smr_fixed_en_width

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-boltz_tdf_smr_fixed_en_width)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_tdf_smr_fixed_en_width` |
| 类型 | real(kind=dp) |
| 默认值 | 0 eV |

## 官方文档

Energy width for the smearing function. Note that for the TDF, a
standard (non-adaptive) smearing scheme is used.

The units are eV. The default value is 0 eV. Note that if the width is
smaller than twice the energy step `boltz_tdf_energy_step`, the TDF will
be unsmeared (thus the default is to have an unsmeared TDF).
