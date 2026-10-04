# CLNT

> 来源：[VASP Wiki · CLNT](https://vasp.at/wiki/CLNT)

**说明**：selects the type of the excited atoms in XAS calculations with >0.

| 字段 | 值 |
| --- | --- |
| 标签 | `CLNT` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

CLNT selects the type of the excited atoms in XAS calculations with [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)>0.

---

All atoms of the selected type are excited in the XAS calculation with [ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)=2. Hence, it is recommended that the  excited atom is separated into a dedicated type with a single atom. Exciting multiple atoms in the supercell core-hole approach causes the interaction between core holes in neighboring atoms and should be avoided. Exciting multiple atoms in BSE proportionately increases the number of core states included in the BSE Hamiltonian and, hence, increases the computational cost of the calculation.

See a detailed description on how to set this tag in the [SCH](https://vasp.at/wiki/Supercell_core-hole_calculations) and [BSE](https://vasp.at/wiki/Bethe-Salpeter_equation_for_core_excitations) calculations.

### Related tags and articles

[ICORELEVEL](https://vasp.at/wiki/ICORELEVEL), [CLN](https://vasp.at/wiki/CLN), [CLL](https://vasp.at/wiki/CLL), [CLZ](https://vasp.at/wiki/CLZ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CLNT%22_incategory:%22Examples%22)

---

---

分类：Dielectric properties、INCAR tag、Linear response、XAS
