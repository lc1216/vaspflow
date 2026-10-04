# DIPOL

> 来源：[VASP Wiki · DIPOL](https://vasp.at/wiki/DIPOL)

**说明**：specifies the center of the cell in direct lattice coordinates with respect to which the total dipole-moment in the cell is calculated.

| 字段 | 值 |
| --- | --- |
| 标签 | `DIPOL` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

specifies the center of the cell in direct lattice coordinates with respect to which the total dipole-moment in the cell is calculated.

---

The center of the cell w.r.t. which the total dipole-moment in the cell is calculated is specified as

```
```

where **R**x, **R**y and **R**z are given in direct lattice coordinates.

Calculations using the dipole correction, i.e. using tags [IDIPOL](https://vasp.at/wiki/IDIPOL) or [LDIPOL](https://vasp.at/wiki/LDIPOL), require a definition of the center of the cell. Results of the computed dipole moment might differ for different positions. The reason for this difference is that the definition of the dipole 'destroys' the translational symmetry, i.e., the dipole is defined as

${
\int ({\mathbf r}-{\mathbf R}_{\rm center}) \rho_{\rm ions+valence}({\mathbf r}) d^3 {\mathbf r}.
 }$

This measure will provide consistent values only if ${ \rho_{\rm ions+valence} }$ drops to zero at some distance from ${ \mathbf R_{\rm center} }$. If this is
not the case, the values are extremely sensitive with respect to changes in ${ \mathbf R_{\rm center} }$. In such cases, it might be beneficial to increase the size of the cell along the vacuum dimension (for surfaces) or for the entire cell (for isolated molecules). For practical purposes this means that for slab calculations or surfaces the position specified by DIPOL should roughly correspond to the center of mass of the atoms in the cell, so that there is enough vacuum for the field to dissipate. See the [Electrostatic corrections](https://vasp.at/wiki/Electrostatic_corrections) page for an example.

> **Mind**: If the flag is not set, VASP determines where the charge density averaged over one plane drops to a minimum and calculates the center of the charge distribution by adding half of the lattice vector perpendicular to the plane where the charge density has a minimum (this is a rather reliable approach for orthorhombic cells)

> **Tip**: For calculations of isolated molecules and surfaces with the dipole correction, use DIPOL as the center of mass of the atoms in your cell. Additionally, note that for surfaces, only the component normal to the surface is meaningful.

### Related tags and articles

[NELECT](https://vasp.at/wiki/NELECT),
[EPSILON](https://vasp.at/wiki/EPSILON),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[EFIELD](https://vasp.at/wiki/EFIELD),
[Monopole, Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[Electrostatic corrections](https://vasp.at/wiki/Electrostatic_corrections)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22DIPOL%22_incategory:%22Examples%22)

---

---

分类：Electrostatics、INCAR tag、Molecules
