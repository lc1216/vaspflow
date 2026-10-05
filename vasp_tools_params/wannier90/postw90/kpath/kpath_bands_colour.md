# kpath_bands_colour

> 来源：[wannier90 · kpath](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-kpath_bands_colour)

| 字段 | 值 |
| --- | --- |
| 参数 | `kpath_bands_colour` |
| 类型 | character(len=20) |
| 默认值 | none |

## 官方文档

When `kpath_task=bands`, colour code the energy bands according to the
specified quantity.

The valid options for this parameter are:

- `spin` Spin projection (in units of $\hbar/2$) along the
    quantization axis defined by the variables `spin_axis_polar` and
    `spin_axis_azimuth`, for a spinor calculation

- `shc` Band-projected Berry curvature-like term of spin Hall
    conductivity (in units of
    `berry_curv_unit`) defined by the variables `shc_alpha`, `shc_beta`
    and `shc_gamma`, for a spinor calculation

- `none` no colour coding

The default value is `none`.
