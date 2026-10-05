# wannier_plot_scale

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#realkinddp-wannier_plot_scale)

| 字段 | 值 |
| --- | --- |
| 参数 | `wannier_plot_scale` |
| 类型 | real(kind=dp) |
| 默认值 | 1 |

## 官方文档

If `wannier_plot_format=cube` and `wannier_plot_mode=crystal`, then the
code searches for atoms that are within a radius of `wannier_plot_scale`
$\times$ `wannier_plot_radius` of the WF centre and writes the
coordinates of these atoms to the cube file. In this way, when the cube
file is visualised, the WF appears superimposed on the nearest atoms to
the WF centre. `wannier_plot_scale` must be greater than 0. This
parameter is dimensionless.

The default value is 1.0.
