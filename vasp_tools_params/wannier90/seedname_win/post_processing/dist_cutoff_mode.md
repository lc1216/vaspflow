# dist_cutoff_mode

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-dist_cutoff_mode)

| 字段 | 值 |
| --- | --- |
| 参数 | `dist_cutoff_mode` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

Dimension in which the distance between two WFs is calculated. The
vector connecting two WFs may be projected to a line (`one_dim`) or a
plane (`two_dim`). The size of the projected vector is calculated, and
`dist_cutoff` is applied. When `one_dim` or `two_dim` is used,
`one_dim_axis` must be given to specify extended or confined direction.

The valid options for this parameter are:

- `three_dim` (default)

- `two_dim`

- `one_dim`
