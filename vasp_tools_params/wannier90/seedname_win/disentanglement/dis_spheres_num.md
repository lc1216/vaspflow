# dis_spheres_num

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-dis_spheres_num)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_spheres_num` |
| 类型 | integer |
| 默认值 | — |

## 官方文档

Number of spheres in reciprocal space where the k-dependent
disentanglement is performed. No disentanglement is performed for those
k-points that are not included in any of the spheres.

The default is 0, which means disentangle at every k-point in the full
BZ (the standard mode in Wannier90).
