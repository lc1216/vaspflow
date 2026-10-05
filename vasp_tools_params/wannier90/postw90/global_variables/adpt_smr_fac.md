# adpt_smr_fac

> 来源：[wannier90 · Global variables](https://wannier90.readthedocs.io/en/latest/user_guide/postw90/postw90params/#realkinddp-adpt_smr_fac)

| 字段 | 值 |
| --- | --- |
| 参数 | `adpt_smr_fac` |
| 类型 | real(kind=dp) |
| 默认值 | $\sqrt{2}$ |

## 官方文档

The width $\eta_{n{\bf k}}$ of the broadened delta function used to
determine the contribution to the spectral property (DOS, ...) from
band $n$ at point ${\bf k}$ is calculated as
$\eta_{n{\bf k}}=\alpha\vert \nabla_{\bf k}
\varepsilon_{n{\bf k}}\vert \Delta k,$ where $\varepsilon_{n{\bf k}}$
is the energy eigenvalue and the dimensionless factor $\alpha$ is given
by `adpt_smr_fac`. $\Delta k$ is taken to be the largest of the mesh
spacings along the three reciprocal lattice vectors ${\bf b_1}$, ${\bf
  b_2}$, and ${\bf b_3}$. If the calculated value of $\eta_{n{\bf
    k}}$ exceeds `adpt_smr_max`, the latter value is used.

The default value is $\sqrt{2}$.
