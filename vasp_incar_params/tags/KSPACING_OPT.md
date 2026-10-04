# KSPACING OPT

> 来源：[VASP Wiki · KSPACING OPT](https://vasp.at/wiki/KSPACING_OPT)

**说明**：Spacing between k points in the automatically generated mesh for the driver if the file is not present.

| 字段 | 值 |
| --- | --- |
| 标签 | `KSPACING OPT` |
| 类型 | [real] |
| 默认值 | 0.5 |

## 官方文档

Spacing between **k** points in the automatically generated mesh for the [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) driver if the [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) file is not present.

---

KSPACING_OPT is used to define the **k**-point mesh of the [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT) driver, where the wave functions are computed non-self-consistently. This is useful to obtain the density of states on a mesh finer than the one used in the SCF run.

KSPACING_OPT is the smallest allowed spacing between **k** points in units of ${ \AA^{-1} }$. The number of **k** points increases when the spacing is decreased.
The number of **k** points in the direction of the first, second and third reciprocal lattice
vector is determined by ${  N_i= \mathrm{max}(1, \mathrm{ceiling}( | \mathbf{b}_i| 2\pi / \mathrm{KSPACING\_OPT} )) }$,
where ${ \mathrm{ceiling}( x ) }$ returns the least integer that is equal or larger than ${ x }$. Here, ${  \mathbf{b}_i  }$ are the reciprocal lattice vectors ${  \mathbf{b}_i \mathbf{a}_j = \delta_{ij}  }$.
The generated grid is centered at the ${ \Gamma }$ point if `KGAMMA = T` (default), i.e., includes the ${ \Gamma }$ point. For `KGAMMA = F`, the grid is shifted away from the ${ \Gamma }$ point as done for Monkhorst-Pack grids.

> **Mind**: Available as of VASP 6.6.0

### Related tags and articles

Tags: [KSPACING](https://vasp.at/wiki/KSPACING), [KGAMMA](https://vasp.at/wiki/KGAMMA), [LKPOINTS_OPT](https://vasp.at/wiki/LKPOINTS_OPT)

Files: [KPOINTS](https://vasp.at/wiki/KPOINTS), [KPOINTS_OPT](https://vasp.at/wiki/KPOINTS_OPT)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22KSPACING_OPT%22_incategory:%22HowTo%22)

---

分类：Crystal momentum、INCAR tag
