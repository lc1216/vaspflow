# dos_task

> 来源：[wannier90 · DOS](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#characterlen20-dos_task)

| 字段 | 值 |
| --- | --- |
| 参数 | `dos_task` |
| 类型 | character(len=20) |
| 默认值 | dos_plot |

## 官方文档

The quantity to compute when `dos=true`

The valid options for this parameter are:

- `dos_plot` Density of states. An output data file `seedname-dos.dat`
    is created, containing the energy values in eV in the first column,
    and the total DOS per unit cell and unit energy range (in eV$^{-1}$)
    in the second. Two additional columns are present if
    `spin_decomp=true`

The default value is `dos_plot`.
