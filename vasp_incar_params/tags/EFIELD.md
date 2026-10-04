# EFIELD

> 来源：[VASP Wiki · EFIELD](https://vasp.at/wiki/EFIELD)

**说明**：controls the magnitude of the applied electric force field.

| 字段 | 值 |
| --- | --- |
| 标签 | `EFIELD` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

EFIELD controls the magnitude of the applied electric force field.

---

It is possible to apply an external electrostatic field in slab, or molecular calculations. Presently only a single value can be supplied and the field is applied in the direction selected by [IDIPOL](https://vasp.at/wiki/IDIPOL)=1-3. The electric force field is supplied in units of eV/Å. Dipole corrections to the potential ([LDIPOL](https://vasp.at/wiki/LDIPOL)=.TRUE.) can and should be turned on to avoid interactions between the periodically repeated images.

> **Mind**: The electric field is defined opposite to the common definition. So electrons will move along the direction of the electric field.

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[NELECT](https://vasp.at/wiki/NELECT),
[EPSILON](https://vasp.at/wiki/EPSILON),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[DIPOL](https://vasp.at/wiki/DIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[LDIPOL](https://vasp.at/wiki/LDIPOL)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22EFIELD%22_incategory:%22Howto%22)

---

---

分类：Electrostatics、INCAR tag、Molecules
