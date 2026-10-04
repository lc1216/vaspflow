# ELPH LR

> 来源：[VASP Wiki · ELPH LR](https://vasp.at/wiki/ELPH_LR)

**说明**：Controls the treatment of the long-range part of the electron-phonon potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH LR` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

Controls the treatment of the long-range part of the electron-phonon potential.

> **Mind**: Available as of VASP 6.5.0

---

This tag controls the treatment of the long-range electrostatic contributions to the electron-phonon coupling arising in polar dielectric materials.

> **Mind**: In this case, the required Born effective charges and dielectric tensor are read from the phelel_params.hdf5 file.

### Modes

`ELPH_LR ≤ 0`

No long-range correction scheme is applied to the electron-phonon coupling. This is most likely very inaccurate for semiconductors and insulators with non-vanishing Born effective charge.


Dipole corrections are applied to the electron-phonon coupling[[1]](https://vasp.at/wiki/#cite_note-engel:prb:2022-1).

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [IFC_LR](https://vasp.at/wiki/IFC_LR)

### References

- [↑](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-0) [M. Engel, H. Miranda, L. Chaput, A. Togo, C. Verdi, M. Marsman, and G. Kresse, *Zero-point renormalization of the band gap of semiconductors and insulators using the projector augmented wave method*, Phys. Rev. B **106**, 094316 (2022).](https://link.aps.org/doi/10.1103/PhysRevB.106.094316)

---

分类：Electron-phonon_interactions、INCAR tag
