# EINT

> 来源：[VASP Wiki · EINT](https://vasp.at/wiki/EINT)

**说明**：sets the energy interval for bands contributing to the calculation of the partial charge density in eV.

| 字段 | 值 |
| --- | --- |
| 标签 | `EINT` |
| 类型 | [real1] [real2] [real1] |
| 默认值 | not set |

## 官方文档

EINT sets the energy interval for bands contributing to the calculation of the [partial charge density](https://vasp.at/wiki/Band-decomposed_charge_densities) in eV.

---


If two values are given, the energy interval between those values is used.

- EINT= [real1]:

If only one value is given, the Fermi energy ${ \epsilon_f }$ is used as the other limit [real2] of the interval.

---

> **Important**: The energies passed in EINT are used as set if NBMOD = -2, but will be added to the Fermi energy (${ \epsilon_f }$ + real1 and ${ \epsilon_f }$ + real2) if NBMOD = -3.

If [real1] is larger than [real2], the two values will be flipped internally, so a meaningful energy interval is used.

If EINT is set, but [NBMOD](https://vasp.at/wiki/NBMOD) is not, it will be internally set to [NBMOD](https://vasp.at/wiki/NBMOD) = -2, and the input values of EINT will be treated as absolute energies.

EINT can be conveniently used in combination with [NBMOD](https://vasp.at/wiki/NBMOD) = -3 to mimic the bias-voltage for [simulating a scanning-tunneling-microscope image](https://vasp.at/wiki/STM_of_graphene).

### Related tags and articles

[LPARD](https://vasp.at/wiki/LPARD),
[NBMOD](https://vasp.at/wiki/NBMOD),
[IBAND](https://vasp.at/wiki/IBAND),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EINT%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
