# SMEARINGS

> 来源：[VASP Wiki · SMEARINGS](https://vasp.at/wiki/SMEARINGS)

**说明**：defines the smearing parameters for in the calculation of the partial occupancies.

| 字段 | 值 |
| --- | --- |
| 标签 | `SMEARINGS` |
| 类型 | [real array of length (2 *)] |
| 默认值 | not set |

## 官方文档

SMEARINGS defines the smearing parameters for `ISMEAR = -3` in the calculation of the partial occupancies.

---

`ISMEAR = -3` performs a loop over smearing-parameters supplied in the [INCAR](https://vasp.at/wiki/INCAR) file. With the tag SMEARINGS, you select which smearings are used

```
```

> **Mind**: You must set NSW to the number of different smearings.

VASP will then read the provided smearings and conduct ([NSW](https://vasp.at/wiki/NSW) + 1) calculations with the different smearings.
For the first calculation, VASP uses tetrahedron smearing `ISMEAR = -5` to ensure that the tetrahedron information is present in case any of the selected smearings uses a tetrahedron method.
Since VASP uses the relaxation engine to loop over the different smearings you cannot combine SMEARINGS with other relaxation methods [IBRION](https://vasp.at/wiki/IBRION).

### Related tags and articles

[ISMEAR](https://vasp.at/wiki/ISMEAR),
[SIGMA](https://vasp.at/wiki/SIGMA),
[NSW](https://vasp.at/wiki/NSW),
[IBRION](https://vasp.at/wiki/IBRION),
[Smearing technique](https://vasp.at/wiki/Smearing_technique)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SMEARINGS%22_incategory:%22Examples%22)

---

分类：Electronic occupancy、INCAR tag
