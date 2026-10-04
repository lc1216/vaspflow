# POMASS

> 来源：[VASP Wiki · POMASS](https://vasp.at/wiki/POMASS)

**说明**：Array of masses of the atoms in atomic units.

| 字段 | 值 |
| --- | --- |
| 标签 | `POMASS` |
| 类型 | [real array] |
| 默认值 | values read from POTCAR |

## 官方文档

Array of masses of the atoms in atomic units.

---

POMASS determines the atomic mass of each atomic species. For standard calculations this tag should be omitted since the atomic masses for each species are read from the [POTCAR](https://vasp.at/wiki/POTCAR) file (they are also called POMASS there). However if one needs to change the atomic mass of some species, e.g., the mass of Hydrogen atoms in [molecular dynamics](https://vasp.at/wiki/Molecular_dynamics) calculations, the atomic masses of all species need to be set with this tag in the order they appear on the [POTCAR](https://vasp.at/wiki/POTCAR) file. After setting POMASS to different values in the [INCAR](https://vasp.at/wiki/INCAR) file than on the [POTCAR](https://vasp.at/wiki/POTCAR) file the following message will occur on stdout when running VASP, informing the user that the mass has changed:

`WARNING: mass on POTCAR and INCAR are incompatible.`

If any incompatibilities exist, e.g. the number of entries doesn't agree with that on the [POTCAR](https://vasp.at/wiki/POTCAR), VASP will stop.

### Related tags and sections

[ZVAL](https://vasp.at/wiki/ZVAL)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22POMASS%22_incategory:%22Examples%22)

---

分类：INCAR tag、POTCAR tag、Pseudopotentials
