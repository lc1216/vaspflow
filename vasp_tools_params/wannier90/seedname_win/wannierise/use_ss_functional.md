# use_ss_functional

> 来源：[wannier90 · Wannierise](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-use_ss_functional)

| 字段 | 值 |
| --- | --- |
| 参数 | `use_ss_functional` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, use Stengel-Spaldin spread functional and if `false`,
use Marzari-Vanderbilt spread functional.

Both functionals converge to the same behavior if infinitely fine grid is used.
Both of them are translationally invariant,
but only Stengel-Spaldin functional is size consistent.

For more information, refer to Phys. Rev. B 73, 075121.

The default value is `false`.
