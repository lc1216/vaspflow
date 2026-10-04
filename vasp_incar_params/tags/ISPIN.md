# ISPIN

> 来源：[VASP Wiki · ISPIN](https://vasp.at/wiki/ISPIN)

**说明**：specifies whether a calculation is performed with or without spin polarization.

| 字段 | 值 |
| --- | --- |
| 标签 | `ISPIN` |
| 类型 | 1 2 |
| 默认值 | 1 |

## 官方文档

ISPIN specifies whether a calculation is performed with or without spin polarization.

---

In spin-polarized calculations, VASP treats spin-up and spin-down electrons separately, allowing each spin channel to develop a different charge density and occupation. This is essential for magnetic systems; for nonmagnetic systems it is generally unnecessary and increases computational cost.


- ISPIN=2: VASP performs a spin-polarized collinear calculation. Spin-up and spin-down electrons are treated separately.

Spin-polarized calculations are commonly used for magnetic materials such as Fe, Co, Ni, and magnetic oxides. To initialize magnetic moments on atoms, combine ISPIN=2 with [MAGMOM](https://vasp.at/wiki/MAGMOM).

```
ISPIN = 2
MAGMOM = 2*5.0 2*-5.0
```

This example initializes two atoms with positive magnetic moments and two atoms with negative magnetic moments, which may be useful for antiferromagnetic calculations.

> **Mind**: For noncollinear calculations, ISPIN is ignored; use LNONCOLLINEAR=.TRUE. instead.

> **Mind**: Since VASP 6.5.0, the calculation exits with an error if ISPIN=2 and MAGMOM are used together with LNONCOLLINEAR=.TRUE.

### Related tags and articles

[MAGMOM](https://vasp.at/wiki/MAGMOM)
[LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ISPIN%22_incategory:%22Howto%22)

---

分类：INCAR tag、Magnetism
