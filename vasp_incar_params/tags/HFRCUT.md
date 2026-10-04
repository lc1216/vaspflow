# HFRCUT

> 来源：[VASP Wiki · HFRCUT](https://vasp.at/wiki/HFRCUT)

**说明**：specifies how the Coulomb kernel is approximated at G=0 when the Fock energy and the exchange potential are evaluated.

| 字段 | 值 |
| --- | --- |
| 标签 | `HFRCUT` |
| 类型 | [real] |
| 默认值 | 0 |

## 官方文档

HFRCUT specifies how the [Coulomb kernel is approximated at G=0](https://vasp.at/wiki/Coulomb_singularity) when the Fock energy and the exchange potential are evaluated.

---

In systems with periodic boundary conditions, the Coulomb energy and the Coulomb potential are usually evaluated under the assumption of a compensating background by introducing a compensation charge density. This is well-justified for the Hartree energy, where the compensation charge density stems from the ions. Yet, this assumption is not valid for the Fock exchange, which causes an error. For the Fock exchange potential and energy, one can correct the resulting error by assuming that the density matrix is local. The leading order correction is given by the difference between the electrostatic energy of a localized model charge density in a homogeneous background periodically repeated and the same model charge density in isolation. For details we refer to J. Paier *et al.,*[[1]](https://vasp.at/wiki/#cite_note-paier:jcp:05-1) Section II. D. 4.


If a regular automatic k-mesh and the standard 1/r Coulomb kernel are used, the correction is computed using Ewald summations. If the k-mesh is *not* regular (e.g., if the k-points are explicitly listed in the [KPOINTS](https://vasp.at/wiki/KPOINTS) file) or if kernels different from the bare Coulomb kernel are used (e.g., HSE functional), the method of Massida, Posternak, and Baldereschi[[2]](https://vasp.at/wiki/#cite_note-gygi:prb:86-2)[[3]](https://vasp.at/wiki/#cite_note-massidda:prb:93-3) is used. This approach assumes that the model charge density is an error-function-like charge distribution in real space in order to handle the long-range nature of the potential in reciprocal space. It requires setting a decay constant for the error function, see [HFALPHA](https://vasp.at/wiki/HFALPHA). Both methods, the Ewald summation and the method of Massida, Posternak, and Baldereschi, are strictly equivalent for regular k-mesh.

- HFRCUT = -1: Automated cutoff radius[[4]](https://vasp.at/wiki/#cite_note-spenceralavi:prb:08-4)

An alternative recipe is to replace the 1/r Coulomb kernel with a truncated Coulomb kernel that is strictly zero beyond a certain cutoff radius. If HFRCUT is set to -1, the radial cutoff is chosen to be equivalent to the radius of the sphere with a volume of the unit cell times the total number of k-points in the full Brillouin zone. For instance, for a  4x4x4 k-point grid, that yields 64 times the volume of the unit cell.

- HFRCUT = [cutoff radius]: Manually set cutoff radius in Ångström.

In the limit of many k-points, both methods (HFRCUT=-1 and HFRCUT=0) should yield identical results. In our experience, the HFRCUT=-1 converges more rapidly for systems with a gap, as well as molecules and atoms, whereas HFRCUT=0 converges faster for metallic systems. It is expedient to first converge the energies with respect to the number of k-points for both methods and then select for subsequent calculations the method that converges more rapidly. A detailed comparison of the convergence of the different methods for metallic and gapped materials was made by Sundararaman and Arias[[5]](https://vasp.at/wiki/#cite_note-sundararamanarias:prb:13-5).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[ALDAC](https://vasp.at/wiki/ALDAC),
[HFALPHA](https://vasp.at/wiki/HFALPHA),
[LTHOMAS](https://vasp.at/wiki/LTHOMAS),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism),
[Coulomb singularity](https://vasp.at/wiki/Coulomb_singularity)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HFRCUT%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-paier:jcp:05_1-0) [J. Paier, R. Hirschl, M. Marsman, and G. Kresse, J. Chem. Phys. **122**, 234102 (2005).](https://doi.org/10.1063/1.1926272)

- ↑ [a](https://vasp.at/wiki/#cite_ref-gygi:prb:86_2-0) [b](https://vasp.at/wiki/#cite_ref-gygi:prb:86_2-1) [F. Gygi and A. Baldereschi, Phys. Rev. B **34**, 4405(R) (1986).](https://doi.org/10.1103/PhysRevB.34.4405)

- ↑ [a](https://vasp.at/wiki/#cite_ref-massidda:prb:93_3-0) [b](https://vasp.at/wiki/#cite_ref-massidda:prb:93_3-1) [S. Massidda, M. Posternak, and A. Baldereschi, Phys. Rev. B **48**, 5058 (1993).](https://doi.org/10.1103/PhysRevB.48.5058)

- [↑](https://vasp.at/wiki/#cite_ref-spenceralavi:prb:08_4-0) [J. Spencer and A. Alavi, Phys. Phys. Rev. B **77**, 193110 (2008).](https://doi.org/10.1103/PhysRevB.77.193110)

- [↑](https://vasp.at/wiki/#cite_ref-sundararamanarias:prb:13_5-0) [R. Sundararaman and T. A. Arias, Phys. Rev. B **87**, 165122 (2013).](https://doi.org/10.1103/PhysRevB.87.165122)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
