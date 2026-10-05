# dis_spheres_first_wann

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-dis_spheres_first_wann)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_spheres_first_wann` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

Index of the first band that has to be considered as a Wannier function.
Used only if `dis_spheres_num` is greater than zero. At k-points where
disentanglement is not performed the bands from `dis_spheres_first_wann`
to `dis_spheres_first_wann+num_wann` are used to wannierise. The bands
excluded using `exclude_bands` should not be counted.

The default is 1, the band at the lowest energy.
