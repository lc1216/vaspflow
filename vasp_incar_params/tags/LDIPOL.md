# LDIPOL

> 来源：[VASP Wiki · LDIPOL](https://vasp.at/wiki/LDIPOL)

**说明**：switches on corrections to the potential and forces. Can be applied for charged molecules and slabs or any system possessing a net dipole moment.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDIPOL` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LDIPOL switches on corrections to the potential and forces. Can be applied for charged molecules and slabs or any system possessing a net dipole moment.

---

The presence of a dipole in combination with periodic boundary conditions leads to a slow convergence of the total energy with the size of the supercell.
Furthermore, finite-size errors affect the potential and the forces.
For LDIPOL=.TRUE., a linear correction, and for charged cells, a quadratic electrostatic potential is added to the local potential in order to correct the errors introduced by the periodic boundary conditions. When activating this tag, the tag [IDIPOL](https://vasp.at/wiki/IDIPOL) has to be specified, and optionally the tag [DIPOL](https://vasp.at/wiki/DIPOL) as well.

> **Mind**: This is in the spirit of Neugebauer et al. [1], though more general. Note that the total energy is correctly implemented, whereas Ref. [1] contains an erroneous factor 2 in the total energy.

The decisive advantage of this mode is that leading errors in the forces are corrected and that the work function can be evaluated for asymmetric slabs. The disadvantage is that the convergence to the electronic ground state might slow down considerably, i.e., more electronic iterations might be required to obtain the required precision.

> **Important**: Dipole corrections can lead to slow convergence, since charge often needs to be moved from one side of a slab to the other. The convergence rate often improves by setting AMIN to a smaller value, for instance `AMIN = 0.01`, since this dampens charge sloshing (charge moving back and forth from one to the other side of the slab in consecutive steps). Sometimes, it might also be necessary to increase the number of electronic steps using NELM and to tighten the energy convergence `EDIFF = 1E-6`. An unconverged dipole correction can lead to erroneous forces [[1]].

> **Warning**: For charged systems, the potential correction is currently only implemented for cubic supercells. VASP will stop if the supercell is not cubic and LDIPOL is used.

### Related tags and articles

[Monopole Dipole and Quadrupole corrections](https://vasp.at/wiki/Monopole_Dipole_and_Quadrupole_corrections),
[NELECT](https://vasp.at/wiki/NELECT),
[EPSILON](https://vasp.at/wiki/EPSILON),
[IDIPOL](https://vasp.at/wiki/IDIPOL),
[DIPOL](https://vasp.at/wiki/DIPOL),
[LMONO](https://vasp.at/wiki/LMONO),
[EFIELD](https://vasp.at/wiki/EFIELD)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDIPOL%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-neugebauer:prb:1992_1-0) [b](https://vasp.at/wiki/#cite_ref-neugebauer:prb:1992_1-1) [J. Neugebauer and M. Scheffler, Phys. Rev. B **46**, 16067 (1992).](https://doi.org/10.1103/PhysRevB.46.16067)

---

分类：Electrostatics、Forces、INCAR tag、Ionic minimization
