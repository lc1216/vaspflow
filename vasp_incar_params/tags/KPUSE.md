# KPUSE

> 来源：[VASP Wiki · KPUSE](https://vasp.at/wiki/KPUSE)

**说明**：sets a list of k points that contribute to calculating the partial charge density.

| 字段 | 值 |
| --- | --- |
| 标签 | `KPUSE` |
| 类型 | [integer array] |
| 默认值 | not set |

## 官方文档

KPUSE sets a list of **k** points that contribute to calculating the [partial charge density](https://vasp.at/wiki/Band-decomposed_charge_densities).

---

[IBAND](https://vasp.at/wiki/IBAND) selects a subset of *k'* points for which the partial charge density is calculated when [LPARD](https://vasp.at/wiki/LPARD) = .TRUE..
Partial charge densities are written to the [PARCHG](https://vasp.at/wiki/PARCHG) file, or one of its variants, depending on the setting of [LSEPB](https://vasp.at/wiki/LSEPB) and [LSEPK](https://vasp.at/wiki/LSEPK).

> **Mind**: All k point weights will be internally reset to 1 if KPUSE is specified. Thus results are usually only correct if the groundstate calculation and the partial charge post-processing is performed with ISYM = -1.

the charge density will be calculated for the three **k** points 1, 4, and 7.

### Related tags and articles

[LPARD](https://vasp.at/wiki/LPARD),
[NBMOD](https://vasp.at/wiki/NBMOD),
[EINT](https://vasp.at/wiki/EINT),
[IBAND](https://vasp.at/wiki/IBAND),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22KPUSE%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
