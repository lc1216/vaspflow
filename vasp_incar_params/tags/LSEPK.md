# LSEPK

> 来源：[VASP Wiki · LSEPK](https://vasp.at/wiki/LSEPK)

**说明**：Specifies whether the partial charge density is summed up for all selected k points or separated and printed out in different files.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSEPK` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Specifies whether the [partial charge density](https://vasp.at/wiki/Band-decomposed_charge_densities) is summed up for all selected **k** points or separated and printed out in different files.

> **Mind**: If the k points are separated, each k point weight is set to 1. To get the correct results in this case it is necessary to turn off symmetry (ISYM = -1) for the initial ground state calculation and the post-processing partial charge calculation in most cases. However, the correct weight of each k point is determined from the KPOINTS file if all contributions are summed up.

---


Here are four examples to illustrate the interplay of [LSEPB](https://vasp.at/wiki/LSEPB) and LSEPK. in all cases, the following settings apply, selecting three specific bands and two **k** points `IBAND =  9 10 11`, `NBMOD = 3`, and `KPUSE =  1 34`:

- `LSEPB = .FALSE.`, `LSEPK = .FALSE.`

> **output files**: PARCHG

- `LSEPB = .TRUE.`, `LSEPK = .FALSE.`

> **output files**: PARCHG.0009.ALLK, PARCHG.0010.ALLK, PARCHG.0011.ALLK

- `LSEPB = .FALSE.`, `LSEPK = .TRUE.`

> **output files**: PARCHG.ALLB.0001, PARCHG.ALLB.0034

- `LSEPB = .TRUE.`, `LSEPK = .TRUE.`

> **output files**: PARCHG.0009.0001, PARCHG.0009.0034, PARCHG.0010.0001, PARCHG.0010.0034, PARCHG.0011.0001, PARCHG.0011.0034

> **Mind**: If VASP 6.5.0 or later is used, the code is compiled with HDF5 support, and LPARDH5 = .TRUE., all output will be redirected to the vaspout.h5 file, where it can be analyzed with py4vasp.

### Related tags and articles

[LPARD](https://vasp.at/wiki/LPARD),
[IBAND](https://vasp.at/wiki/IBAND),
[EINT](https://vasp.at/wiki/EINT),
[NBMOD](https://vasp.at/wiki/NBMOD),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSEPB%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
