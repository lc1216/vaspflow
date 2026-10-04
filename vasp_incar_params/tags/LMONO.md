# LMONO

> 来源：[VASP Wiki · LMONO](https://vasp.at/wiki/LMONO)

**说明**：switches on monopole-monopole corrections for the total energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMONO` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LMONO switches on monopole-monopole corrections for the total energy.

---

The flag switches on monopole corrections for charged systems, and monopole corrections only. The correction is calculated only a posteriori for the total energy.  Corrections related to dipole-dipole interactions or to the potential are not calculated.

> **Tip**: If corrections related to dipoles are desired, use IDIPOL instead. Furthermore, for the potential corrections, please also set LDIPOL. When using IDIPOL, VASP determines whether the system is charged and activates the monopole corrections automatically. Do not set LMONO, if dipole corrections are required.

The primary use of this flag is for defect calculations in charged supercells, or whenever the dipole corrections cannot be reliably determined. Specifically, for supercells using periodic boundary conditions,  it is often not possible to determine the dipole at the defect site accurately,
whereas for 0D systems (i.e. atoms and molecules) and sufficiently large supercells, the dipole can usually be determined accurately.

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[NELECT](https://vasp.at/wiki/NELECT),
[EPSILON](https://vasp.at/wiki/EPSILON),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[DIPOL](https://vasp.at/wiki/DIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[EFIELD](https://vasp.at/wiki/EFIELD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LMONO%22_incategory:%22Examples%22)

---

---

分类：Electrostatics、INCAR tag、Molecules
