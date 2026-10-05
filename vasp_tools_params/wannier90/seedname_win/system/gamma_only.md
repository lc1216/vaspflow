# gamma_only

> 来源：[wannier90 · System](https://wannier90.readthedocs.io/en/latest/user_guide/wannier90/parameters/#logical-gamma_only)

| 字段 | 值 |
| --- | --- |
| 参数 | `gamma_only` |
| 类型 | logical |
| 默认值 | false |

## 官方文档

If `gamma_only=true`, then `wannier90` uses a branch of algorithms for
disentanglement and localisation that exploit the fact that the Bloch
eigenstates obtained from the underlying ab initio calculation are
manifestly real. This can be the case when only the $\Gamma$-point is
used to sample the Brillouin zone. The localisation procedure that is
used in the $\Gamma$-only branch is based on the method of
Ref. 2.

The default value is `false`.
