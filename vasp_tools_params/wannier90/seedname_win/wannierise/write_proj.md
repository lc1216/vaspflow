# write_proj

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-write_proj)

| 字段 | 值 |
| --- | --- |
| 参数 | `write_proj` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If `write_proj = true`, then the projection of each of the
original Bloch states lying in the outer energy window onto the space
spanned by the WFs,
$\sum_{n} |U^{\mathrm{dis}(\mathbf{k})}_{mn}|^{2}$, is written to the
master output file `seedname.wout`, together with the corresponding
k-point, band index and eigenvalue. This is only meaningful, and is only
done, if disentanglement is used, that is if
`num_bands` > `num_wann`. Note that nothing is written if
`iprint = 0`.

The default value of this parameter is `false`.
