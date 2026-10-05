# write_vdw_data

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-write_vdw_data)

| 字段 | 值 |
| --- | --- |
| 参数 | `write_vdw_data` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Determines whether to write `seedname.vdw` for subsequent
post-processing by the `w90vdw` utility (in the `utility/w90vdw/`
directory of the distribution) for calculating van der Waals energies.
Brillouin zone sampling must be at the Gamma-point only.

The default value is `false`.
