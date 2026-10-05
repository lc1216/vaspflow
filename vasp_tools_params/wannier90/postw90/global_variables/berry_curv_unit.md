# berry_curv_unit

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-berry_curv_unit)

| 字段 | 值 |
| --- | --- |
| 参数 | `berry_curv_unit` |
| 类型 | character(len=20) |
| 默认值 | ang2 |

## 官方文档

Unit in which the Berry curvature is specified at input (in
`berry_curv_adpt_kmesh_thresh`) or written to file (when
`kpath_task=curv` or `kpath_task=shc` or `kslice_task=curv` or
`kslice_task=shc`).

- `ang2`: Angstrom$^2$

- `bohr2`: Bohr$^2$ (atomic units)

The default value is `ang2`.
