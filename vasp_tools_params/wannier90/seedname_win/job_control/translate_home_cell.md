# translate_home_cell

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-translate_home_cell)

| 字段 | 值 |
| --- | --- |
| 参数 | `translate_home_cell` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Determines whether to translate the final Wannier centres to the home
unit cell at the end of the calculation. Mainly useful for molecular
systems in which the molecule resides entirely within the home unit cell
and user wants to write an xyz file (`write_xyz=.true.`) for the WF
centres to compare with the structure.

The default value is `false`.
