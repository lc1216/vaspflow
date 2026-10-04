# ENCUTLR

> 来源：[VASP Wiki · ENCUTLR](https://vasp.at/wiki/ENCUTLR)

**说明**：Reciprocal space cutoff for the treatment of the long-range contribution.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENCUTLR` |
| 类型 | [real] |
| 默认值 | 50 eV |

## 官方文档

Reciprocal space cutoff for the treatment of the long-range contribution.

> **Mind**: Available as of VASP 6.5.0

---

Similar to the [treatment of the long-range part of the force-constants](https://vasp.at/wiki/Phonons:_Theory#Long-range_interatomic_force_constants_(LO-TO_splitting)), the potential and the PAW strengths also require a special treatment[[1]](https://vasp.at/wiki/#cite_note-engel:prb:2022-1) in polar materials.
The correction scheme involves an Ewald summation over reciprocal lattice vectors that converges rapidly in reciprocal space.
ENCUTLR controls the number of G-vectors included in the Ewald sum in the same way as [ENCUT](https://vasp.at/wiki/ENCUT) controls the number of G-vectors (plane-wave components) of the electronic Kohn-Sham orbitals.

### Related tags and articles

- [IFC_LR](https://vasp.at/wiki/IFC_LR)

- [ELPH_LR](https://vasp.at/wiki/ELPH_LR)

- [PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

### References

- [↑](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-0) [M. Engel, H. Miranda, L. Chaput, A. Togo, C. Verdi, M. Marsman, and G. Kresse, *Zero-point renormalization of the band gap of semiconductors and insulators using the projector augmented wave method*, Phys. Rev. B **106**, 094316 (2022).](https://link.aps.org/doi/10.1103/PhysRevB.106.094316)

---

分类：Electron-phonon_interactions、INCAR tag
