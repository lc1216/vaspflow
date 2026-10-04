# IFC LR

> 来源：[VASP Wiki · IFC LR](https://vasp.at/wiki/IFC_LR)

**说明**：Controls the treatment of the long-range part of the interatomic force constants during electron-phonon calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `IFC LR` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

Controls the treatment of the long-range part of the interatomic force constants during electron-phonon calculations.

> **Mind**: Available as of VASP 6.5.0

---

This tag controls the treatment of the [long-range electrostatic contributions to the interatomic force constants (IFC)](https://vasp.at/wiki/Phonons:_Theory#Long-range_interatomic_force_constants_.28LO-TO_splitting.29) arising in polar dielectric materials.

> **Mind**: In this case, the required Born effective charges and dielectric tensor are read from the phelel_params.hdf5 file.

### Modes

`IFC_LR ≤ 0`

No long-range correction scheme is applied to the IFC matrix. This is most likely very inaccurate for semiconductors and insulators with non-vanishing Born effective charge.

`IFC_LR = 1`

Dipole corrections are applied to the IFC matrix.

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_LR](https://vasp.at/wiki/ELPH_LR)

---

分类：Electron-phonon_interactions、INCAR tag
