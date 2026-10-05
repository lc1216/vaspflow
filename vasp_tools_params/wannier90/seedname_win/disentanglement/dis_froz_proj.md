# dis_froz_proj

> 来源：[wannier90 · Disentanglement](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-dis_froz_proj)

| 字段 | 值 |
| --- | --- |
| 参数 | `dis_froz_proj` |
| 类型 | logical |
| 默认值 | — |

## 官方文档

To activate projectability disentanglement procedure, which selectively
discard/disentangle/freeze state $\vert n \mathbf{k}\rangle$ based on
its projectability onto some localized atomic orbitals.

Note

this requires the `amn` file is properly normalized, i.e.,
projectability computed from $A A^\dagger$ must be smaller than or equal
to 1. The pseudo-atomic projection satisfies such requirement, see
Projections via pseudo-atomic orbitals in pw2wannier90.

Additionally, one can combine projectability disentanglement with energy
disentanglement, i.e., enable both `dis_proj_min/max` and
`dis_froz_min/max` simultaneously in the `win` file. These settings will
freeze the union of inner energy window and high-projectability states,
and exclude the union of states outside outer energy window and having
low projectability.
