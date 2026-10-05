# boltz_calc_also_dos

> 来源：[wannier90 · BoltzWann](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-boltz_calc_also_dos)

| 字段 | 值 |
| --- | --- |
| 参数 | `boltz_calc_also_dos` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

Whether to calculate also the DOS while calculating the TDF.

If one needs also the DOS, it is faster to calculate the DOS using this
flag instead of using independently the routines of the `dos` module,
since in this way the interpolation on the $k$ points will be performed
only once.

The default value is `false`.
