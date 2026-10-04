# ISMEAR

> 来源：[VASP Wiki · ISMEAR](https://vasp.at/wiki/ISMEAR)

**说明**：determines how the partial occupancies f_{nk} are set for each orbital. determines the width of the smearing in eV.

| 字段 | 值 |
| --- | --- |
| 标签 | `ISMEAR` |
| 类型 | -15 -14 -5 -4 -3 -2 -1 0 [integer]>0 |
| 默认值 | 1 |

## 官方文档

ISMEAR determines how the partial occupancies *f*n**k** are set for each orbital. [SIGMA](https://vasp.at/wiki/SIGMA) determines the width of the smearing in eV.

---

Please consider how-to guide to choose the optimal [smearing technique](https://vasp.at/wiki/Smearing_technique).

### Tag options

- `ISMEAR > 0`: method of Methfessel-Paxton order ISMEAR with width [SIGMA](https://vasp.at/wiki/SIGMA).

> **Mind**: Methfessel-Paxton can yield erroneous results for insulators because the partial occupancies can be unphysical.


- `ISMEAR = -1`: Fermi smearing with width [SIGMA](https://vasp.at/wiki/SIGMA).

- `ISMEAR = -2`: Partial occupancies are read in from the [WAVECAR](https://vasp.at/wiki/WAVECAR) and kept fixed throughout run. Alternatively, you can also choose occupancies in the [INCAR](https://vasp.at/wiki/INCAR) file with the tag [FERWE](https://vasp.at/wiki/FERWE) (and [FERDO](https://vasp.at/wiki/FERDO) for `ISPIN = 2` calculations).

- `ISMEAR = -3`: perform a loop over [SMEARINGS](https://vasp.at/wiki/SMEARINGS) parameters supplied in the [INCAR](https://vasp.at/wiki/INCAR) file.

- `ISMEAR = -4`: Tetrahedron method without smearing.

- `ISMEAR = -5`: Tetrahedron method with Blöchl corrections[[1]](https://vasp.at/wiki/#cite_note-bloechl:prb:1994-1) without smearing.

- `ISMEAR = -14`: Tetrahedron method with Fermi-Dirac smearing [SIGMA](https://vasp.at/wiki/SIGMA).

- `ISMEAR = -15`: Tetrahedron method with Blöchl corrections[[1]](https://vasp.at/wiki/#cite_note-bloechl:prb:1994-1) with Fermi-Dirac smearing [SIGMA](https://vasp.at/wiki/SIGMA).

> **Mind**: Use a Γ-centered k-mesh for the tetrahedron methods.

### Related tags and articles

[SIGMA](https://vasp.at/wiki/SIGMA),
[EFERMI](https://vasp.at/wiki/EFERMI),
[FERWE](https://vasp.at/wiki/FERWE),
[FERDO](https://vasp.at/wiki/FERDO),
[SMEARINGS](https://vasp.at/wiki/SMEARINGS),
[Smearing technique](https://vasp.at/wiki/Smearing_technique),
[K-point integration](https://vasp.at/wiki/K-point_integration)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ISMEAR%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-bloechl:prb:1994_1-0) [b](https://vasp.at/wiki/#cite_ref-bloechl:prb:1994_1-1) [P.E. Blöchl, O. Jepsen, and O.K. Andersen, Phys. Rev. B **49**, 16223 (1994).](https://doi.org/10.1103/PhysRevB.49.16223)

---

分类：Density of states、Electronic minimization、Electronic occupancy、INCAR tag
