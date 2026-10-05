# dis_proj_auto_num_classes

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#integer-dis_proj_auto_num_classes)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_proj_auto_num_classes` |
| 类型 | integer |
| 默认值 | 5 |

## 官方文档

The number of classes used by the multi-level Otsu thresholding when
`dis_proj_auto = .true.`. A larger value widens the disentanglement window
between `dis_proj_min` and `dis_proj_max`. Must be between 3 and 8. If it
exceeds the number of populated histogram bins it is reduced to that
number at runtime (with a printed note).

The default value is 5.
