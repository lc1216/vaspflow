# EPSILON

> 来源：[VASP Wiki · EPSILON](https://vasp.at/wiki/EPSILON)

**说明**：sets the dielectric constant of the medium.

| 字段 | 值 |
| --- | --- |
| 标签 | `EPSILON` |
| 类型 | [real] |
| 默认值 | 1 |

## 官方文档

EPSILON sets the dielectric constant of the medium.

---

VASP uses this flag only to scale the calculated [monopole and dipole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections). EPSILON defaults to 1, which is the proper value for isolated atoms and molecules. For solids, the screening properties can and should be determined using the linear response routines of VASP (see [LEPSILON](https://vasp.at/wiki/LEPSILON) and/or [LCALCEPS](https://vasp.at/wiki/LCALCEPS)). Ionic contributions to the dielectric tensor should be included, if the ions are allowed to relax. Ionic contributions to the dielectric tensor can be calculated using [IBRION](https://vasp.at/wiki/IBRION)=8.

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[NELECT](https://vasp.at/wiki/NELECT),
[DIPOL](https://vasp.at/wiki/DIPOL),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[EFIELD](https://vasp.at/wiki/EFIELD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EPSILON%22_incategory:%22Examples%22)

---

---

分类：Electrostatics、INCAR tag、Molecules
