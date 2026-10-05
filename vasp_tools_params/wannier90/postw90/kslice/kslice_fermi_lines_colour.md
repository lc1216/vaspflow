# kslice_fermi_lines_colour

> 来源：[wannier90 · kslice](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-kslice_fermi_lines_colour)

| 字段 | 值 |
| --- | --- |
| 参数 | `kslice_fermi_lines_colour` |
| 类型 | character(len=20) |
| 默认值 | none |

## 官方文档

When `kslice_task=fermi_lines` (but not when combined with `curv` or
`morb`), colour code the Fermi lines according to the specified
quantity.

The valid options for this parameter are:

- `spin` Spin projection (in units of $\hbar/2$) along the
    quantization axis defined by the variables `spin_axis_polar` and
    `spin_axis_azimuth`, for a spinor calculation

- `none` no colour coding

The default value is `none`.
