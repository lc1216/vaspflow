# bands_plot

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-bands_plot)

| 字段 | 值 |
| --- | --- |
| 参数 | `bands_plot` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `bands_plot = true`, then the code will calculate the
band structure, through Wannier interpolation, along the path in k-space
defined by `bands_kpath` using `bands_num_points` along the first
section of the path and write out an output file in a format specified
by `bands_plot_format`.

The default value is `false`.
