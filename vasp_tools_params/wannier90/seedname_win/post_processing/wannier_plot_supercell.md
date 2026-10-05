# wannier_plot_supercell

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-wannier_plot_supercell)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_supercell` |
| 类型 | integer |
| 默认值 | 2 |

## 官方文档

The code generates the WFs on a grid corresponding to a
'super-unit-cell'. If `wannier_plot_supercell` is provided as a single
integer, then the size of the super-unit-cell is
`wannier_plot_supercell` times the size of the unit cell along all three
linear dimensions (the 'home' unit cell is kept approximately in the
middle); otherwise, if three integers are provided, the size of the
super-unit-cell is `wannier_plot_supercell(i)` times the size of the
unit cell along the $i-$th linear dimension.

The default value is 2.
