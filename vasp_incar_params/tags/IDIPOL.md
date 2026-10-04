# IDIPOL

> 来源：[VASP Wiki · IDIPOL](https://vasp.at/wiki/IDIPOL)

**说明**：switches on monopole/dipole and quadrupole corrections to the total energy in a specific direction (1-3) or all directions (4). If the system is charged, monopole corrections are also calculated.

| 字段 | 值 |
| --- | --- |
| 标签 | `IDIPOL` |
| 类型 | 1 2 3 4 |
| 默认值 | IDIPOL |

## 官方文档

IDIPOL switches on monopole/dipole and quadrupole corrections to the total energy in a specific direction (1-3) or all directions (4). If the system is charged, monopole corrections are also calculated.

---


The dipole moment will be calculated only parallel to the direction of the first, second, or third lattice vector, respectively. The corrections for the total energy are calculated as the energy difference between a monopole/dipole and a quadrupole in the current supercell and the same dipole placed in a supercell with the corresponding lattice vector approaching infinity.

> **Tip**: This flag should be used for slab calculations, with the surface normal being the direction in which the IDIPOL is set, and optionally specifying the center of mass of the slab with the DIPOL tag.

### IDIPOL = 4

For IDIPOL=4 the full dipole moment in all directions will be calculated, and the corrections to the total energy are calculated as the energy difference between a monopole/dipole/quadrupole in the current supercell and the same monopole/dipole/quadrupole placed in a vacuum.

> **Tip**: Use this flag for calculations for isolated molecules.

**Note**: strictly speaking, quadrupole corrections are not the proper wording. The relevant quantity is related to the mean of the diagonals of the quadrupole tensor:

${  \int d^3{\mathbf r} \rho(\mathbf r) \Vert \mathbf r\Vert^2. }$

> **Tip**: Do not set the tag LMONO, if you desire dipole corrections, since LMONO supresses the output of the dipole corrections.

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[NELECT](https://vasp.at/wiki/NELECT),
[EPSILON](https://vasp.at/wiki/EPSILON),
[DIPOL](https://vasp.at/wiki/DIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[EFIELD](https://vasp.at/wiki/EFIELD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22IDIPOL%22_incategory:%22Examples%22)

---

---

分类：Electronic ground-state properties、Electrostatics、INCAR tag、Molecules
