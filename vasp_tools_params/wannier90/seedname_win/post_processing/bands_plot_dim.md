# bands_plot_dim

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-bands_plot_dim)

| 字段 | 值 |
| --- | --- |
| 参数 | `bands_plot_dim` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

Dimension of the system. If `bands_plot_dim < 3`
and `bands_plot_mode = cut`, lattice vector
$\mathbf{R}=N_1 \mathbf{A}_{1} + N_2 \mathbf{A}_{2} + N_3 \mathbf{A}_3$,
where $N_i=0$ if $\mathbf{A}_i$ is parallel to any of the confined
directions specified by `one_dim_axis`, are exclusively used in the band
structure interpolation.

The valid options for this parameter are:

- 3 (default)

- 2

- 1
