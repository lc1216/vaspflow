# use_ws_distance

> 来源：[wannier90 · Post-Processing](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-use_ws_distance)

| 字段 | 值 |
| --- | --- |
| 参数 | `use_ws_distance` |
| 类型 | logical |
| 默认值 | true |

## 官方文档

Improves the interpolation of the k-space Hamiltonian, by applying a
translation to each WF by a basis vector of the super-lattice that
minimises the distance between their centres. The translation is
dependent on both WF and on the unit cell vector to which they belong,
i.e., translate function $W_j({\bf r}-{\bf R})$ inside the Wigner-Seitz
cell centred on WF $W_i({\bf r})$.

For a longer explanation, see
Chapter Some notes on the interpolation.

If `false` the code puts all the WF in the home cell, only possible
choice until wannier90 v2.0.1.

The default value is `true` (default changed since v.3.0). Introduced in
v2.1.
