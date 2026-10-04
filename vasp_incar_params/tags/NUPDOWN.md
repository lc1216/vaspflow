# NUPDOWN

> 来源：[VASP Wiki · NUPDOWN](https://vasp.at/wiki/NUPDOWN)

**说明**：Sets the difference between the number of electrons in the up and down spin components.

| 字段 | 值 |
| --- | --- |
| 标签 | `NUPDOWN` |
| 类型 | [positive real] |
| 默认值 | not set |

## 官方文档

Sets the difference between the number of electrons in the up and down spin components.

---

Allows calculations for a specific spin multiplet, i.e. the difference of the number of electrons in the up and down spin component will be kept fixed to the specified value.

> **Important**: If NUPDOWN is set in the INCAR file the initial moment for the charge density should be the same. Otherwise convergence can slow down. When starting from atomic charge densities (ICHARG=2), VASP will try to do this automatically by setting MAGMOM to NUPDOWN/NIONS (NIONS - total number of ions). The user can of course overwrite this default by specifying a different MAGMOM (which should still result in the correct total moment). If one initializes the charge density from the one-electron wavefunctions, the initial moment is always correct, because VASP "pushes" the required number of electrons from the down to the up component. Initializing the charge density from the CHGCAR file (ICHARG=1), however, the initial moment is usually incorrect!


### Related tags and articles

[MAGMOM](https://vasp.at/wiki/MAGMOM),[ICHARG](https://vasp.at/wiki/ICHARG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NUPDOWN%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Magnetism
