# tetrahedron_method

> 来源：[wannier90 · berry](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#logical-tetrahedron_method)

| 字段 | 值 |
| --- | --- |
| 参数 | `tetrahedron_method` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `true`, the Brillouin-zone integral for the spin Hall conductivity is
evaluated by the tetrahedron method of Ghim and Park,
Phys. Rev. B 106, 075126 (2022), instead of by a smeared sum over the
uniform mesh. The mesh defined by `berry_kmesh` (or `kmesh`) is divided
into tetrahedra following the optimised scheme of Kawamura *et al.*,
Phys. Rev. B 89, 094515 (2014), and the contribution of each tetrahedron
is then integrated analytically.

This is implemented for the spin Hall conductivity only: `berry_task`
must contain `shc`, otherwise the run stops with an error. It also
cannot be combined with `wanint_kpoint_file`.

The default value is `false`.
