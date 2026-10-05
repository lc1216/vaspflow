# postproc_setup

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-postproc_setup)

| 字段 | 值 |
| --- | --- |
| 参数 | `postproc_setup` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `postproc_setup`=`true`, then the wannier code will write
`seedname.nnkp` file and exit. If `wannier90` is called with the option
`-pp`, then `postproc_setup` is set to `true`, over-riding its value in
the `seedname.win` file.

The default value is `false`.
