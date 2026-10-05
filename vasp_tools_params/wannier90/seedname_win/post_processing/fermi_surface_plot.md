# fermi_surface_plot

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-fermi_surface_plot)

| 字段 | 值 |
| --- | --- |
| 参数 | `fermi_surface_plot` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `fermi_surface_plot = true`, then the code will
calculate, through Wannier interpolation, the eigenvalues on a regular
grid with `fermi_surface_num_points` in each direction. The code will
write a file in bxsf format which can be read by XCrySDen in order to
plot the Fermi surface.

The default value is `false`.
