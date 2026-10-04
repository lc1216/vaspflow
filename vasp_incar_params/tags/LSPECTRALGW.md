# LSPECTRALGW

> 来源：[VASP Wiki · LSPECTRALGW](https://vasp.at/wiki/LSPECTRALGW)

**说明**：specifies to use the spectral method for calculating the self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSPECTRALGW` |
| 类型 | .FALSE..TRUE. |
| 默认值 | .FALSE. |

## 官方文档

LSPECTRALGW specifies to use the spectral method for calculating the self-energy.

---

${ W  }$ by ${  \pm \epsilon  }$, where ${  \epsilon  }$ are the poles of the Green's function ${  G }$.
Generally, LSPECTRALGW affects the compute time very little. QP energies also hardly
change when LSPECTRALGW  is modified.
However, LSPECTRALGW = .TRUE. is usually slightly more robust,
and should be selected for molecules and other systems with flat dispersion-less bands.
One the other hand, LSPECTRALGW = .TRUE. seems to converge slightly slower,
as the complex shift [CSHIFT](https://vasp.at/wiki/CSHIFT) is decreased. Set this flag, if the QP energies
show erratic behavior, for instance, if QP energies or Z-factors are not in the expected
range of values (0.5<Z<0.9).

### Related tags and articles

[LSPECTRAL](https://vasp.at/wiki/LSPECTRAL)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSPECTRALGW%22_incategory:%22Examples%22)

---

---

分类：GW、INCAR tag、Many-body perturbation theory
