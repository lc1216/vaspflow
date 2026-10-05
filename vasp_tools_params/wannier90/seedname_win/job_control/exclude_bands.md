# exclude_bands

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-exclude_bands)

| 字段 | 值 |
| --- | --- |
| 参数 | `exclude_bands` |
| 类型 | integer(:) |
| 默认值 | — |

## 官方文档

A k-point independent list of states to exclude from the calculation of
the overlap matrices; for example to select only valence states, or
ignore semi-core states. This keyword is passed to the first-principles
code via the `seedname.nnkp` file. For example, to exclude bands 2, 6,
7, 8 and 12:

`exclude_bands : 2, 6-8, 12`
