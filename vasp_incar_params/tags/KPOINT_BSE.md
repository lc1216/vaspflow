# KPOINT BSE

> 来源：[VASP Wiki · KPOINT BSE](https://vasp.at/wiki/KPOINT_BSE)

**说明**：specifies the k-point index at which VASP calculates the dielectric matrix.

| 字段 | 值 |
| --- | --- |
| 标签 | `KPOINT BSE` |
| 类型 | [integer] (optionally [integer],[integer],[integer]) |
| 默认值 | — |

## 官方文档

KPOINT_BSE  specifies the k-point index at which VASP calculates the dielectric matrix.

---

In the simplest form, one can specify

```
```

Select the desired k point from the list of k points in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. Additionally, a shift by an arbitrary reciprocal lattice vector can be supplied by specifying three additional integer numbers:

```
 KPOINT_BSE = index_of_k-point  n1 n2 n3
```

This allows calculating the dielectric function at a k point outside of the first Brillouin zone corresponding to

${  \mathbf{k} + n_{1} \mathbf{b}_{1}+ n_{2} \mathbf{b}_{2} + n_{3} \mathbf{b}_{3}  }$

where ${ \mathbf{b}_{i} }$ are the reciprocal-lattice vectors of the unit cell.

> **Warning**: We strongly recommend using ANTIRES=2 for the finite wavevector calculations. The Tamm-Dancoff approximation can lead to unphysical results for the dielectric function at a finite wavevector.

### Related tags and articles

[BSE calculations](https://vasp.at/wiki/BSE_calculations),

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22KPOINT_BSE%22_incategory:%22HowTo%22)

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
