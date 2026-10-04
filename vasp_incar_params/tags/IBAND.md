# IBAND

> 来源：[VASP Wiki · IBAND](https://vasp.at/wiki/IBAND)

**说明**：sets a list of bands that contribute to calculating the partial charge density.

| 字段 | 值 |
| --- | --- |
| 标签 | `IBAND` |
| 类型 | [integer array] |
| 默认值 | not set |

## 官方文档

IBAND sets a list of bands that contribute to calculating the [partial charge density](https://vasp.at/wiki/Band-decomposed_charge_densities).

---

IBAND selects a subset of bands for which the partial charge density is calculated when [LPARD](https://vasp.at/wiki/LPARD) = .TRUE..
Partial charge densities are written to the [PARCHG](https://vasp.at/wiki/PARCHG) file, or one of its variants, depending on the setting of [LSEPB](https://vasp.at/wiki/LSEPB) and [LSEPK](https://vasp.at/wiki/LSEPK).


E.g. if
`IBAND = 20 21 22 23 45`
the charge density will be calculated for the four bands 20 to 23 and band 45, and [NBMOD](https://vasp.at/wiki/NBMOD) will be set to 5.

### Related tags and articles

[LPARD](https://vasp.at/wiki/LPARD),
[NBMOD](https://vasp.at/wiki/NBMOD),
[EINT](https://vasp.at/wiki/EINT),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IBAND%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
