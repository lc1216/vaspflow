# bands_plot_mode

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#characterlen20-bands_plot_mode)

| 字段 | 值 |
| --- | --- |
| 参数 | `bands_plot_mode` |
| 类型 | character(len=20) |
| 默认值 | — |

## 官方文档

To interpolate the band structure along the k-point path, either use the
Slater-Koster interpolation scheme or truncate the Hamiltonian matrix in
the WF basis. Truncation criteria are provided by `hr_cutoff` and
`dist_cutoff`.

The valid options for this parameter are:

- `s-k` (default)

- `cut`
