# write_r2mn

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-write_r2mn)

| 字段 | 值 |
| --- | --- |
| 参数 | `write_r2mn` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If `write_r2mn = true`, then the matrix elements
$\langle m|r^2|n\rangle$ (where $m$ and $n$ refer to WF) are written to
file `seedname.r2mn` at the end of the Wannierisation procedure.

The default value of this parameter is `false`.
