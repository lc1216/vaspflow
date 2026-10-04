# NFREE

> 来源：[VASP Wiki · NFREE](https://vasp.at/wiki/NFREE)

**说明**：depending on, specifies the number of remembered steps in the history of ionic convergence runs, or the number of ionic displacements in frozen phonon calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `NFREE` |
| 类型 | [integer] |
| 默认值 | 1 if IBRION =2 = 0 else |
| 默认值条件 | if 2 → 0 |

## 官方文档

depending on [IBRION](https://vasp.at/wiki/IBRION), NFREE specifies the number of remembered steps in the history of ionic convergence runs, or the number of ionic displacements in frozen phonon calculations.

---

- [IBRION](https://vasp.at/wiki/IBRION)=1 (quasi-Newton algorithm for ionic relaxation):

(i) If  NFREE is set, only up to NFREE ionic steps are kept in the iteration history (the rank of the approximate Hessian matrix is not larger than NFREE).

(ii) If NFREE is **not** specified, the criterion whether information is removed from the iteration history is based on the eigenvalue spectrum of the inverse Hessian matrix: if one eigenvalue of the inverse Hessian matrix is larger than 8, information from previous steps is discarded.

For complex problems NFREE can usually be set to a rather large value (i.e. 10-20), however systems of low dimensionality require a careful setting of NFREE (or preferably an exact  counting of the number of degrees of freedom). To increase NFREE beyond 20 rarely improves convergence. If NFREE is set to too large, the RMM-DIIS algorithm might diverge.

- [IBRION](https://vasp.at/wiki/IBRION)=5 (from VASP.4.5) or [IBRION](https://vasp.at/wiki/IBRION)=6 (from VASP.5.1): frozen phonon approach to calculate the zone-center vibrational frequencies of a system.

NFREE determines how many displacements are used for each direction and ion. The step size has to be given in [INCAR](https://vasp.at/wiki/INCAR), by the tag [POTIM](https://vasp.at/wiki/POTIM).  Displacements should be small enough to ensure that the harmonic approximation is safely fulfilled.   If too large values are supplied in the input file, it is defaulted to 0.015 Å up from VASP.5.1 (but *not* in all earlier releases). Expertise shows that this is a very reasonable compromise.


${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{x}   }$,

${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{y}   }$,

${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{z}   }$,

For NFREE = 4, four displacements are used

${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{x}   }$ and ${ \pm }$ 2 * [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{x} }$,

${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{y}   }$ and ${ \pm }$ 2 * [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{x} }$,

${ \pm }$ [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{z}   }$ and ${ \pm }$ 2 * [POTIM](https://vasp.at/wiki/POTIM) * ${ \hat{x} }$,

For NFREE=1, only a single displacement is applied (it is strongly recommend to avoid NFREE=1).

### Related tags and articles

[IBRION](https://vasp.at/wiki/IBRION),
[POTIM](https://vasp.at/wiki/POTIM)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NFREE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Ionic minimization、Molecular dynamics、Phonons
