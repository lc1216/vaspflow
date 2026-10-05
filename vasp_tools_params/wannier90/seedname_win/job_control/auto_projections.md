# auto_projections

> 来源：[wannier90 · Job Control](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-auto_projections)

| 字段 | 值 |
| --- | --- |
| 参数 | `auto_projections` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

If `.true.` and no projections block is defined, then `wannier90` writes
an additional block in the `.nnkp` file during the pre-processing step,
to instruct the interface code to automatically generate the
$A_{mn}^{(\mathbf{k})}$.

For additional information on the behavior and on the added block, see
Sec. `auto_projections` block.

Note

the interface code (e.g. `pw2wannier90.x`) must have at least
one implementation of a method to automatically generate initial
projections in order for this option to be usable.

The default value of this parameter is `false`.
