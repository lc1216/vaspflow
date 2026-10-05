# bands_plot_format

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-bands_plot_format)

| 字段 | 值 |
| --- | --- |
| 参数 | `bands_plot_format` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

Format in which to plot the interpolated band structure. The valid
options for this parameter are:

- `gnuplot` (default)

- `xmgrace`

Note

it is possible to request output in both formats eg
`bands_format = gnuplot xmgrace`
