# ELPH POT FFT MESH

> 来源：[VASP Wiki · ELPH POT FFT MESH](https://vasp.at/wiki/ELPH_POT_FFT_MESH)

**说明**：Specifies the FFT mesh for mapping the electron-phonon potential to the primitive cell.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH POT FFT MESH` |
| 类型 | [real real real] |
| 默认值 | — |

## 官方文档

Specifies the FFT mesh for mapping the electron-phonon potential to the primitive cell.

> **Mind**: Available as of VASP 6.5.0

---

Once the electron-phonon potential [has been computed in the supercell](https://vasp.at/wiki/Electron-phonon_potential_from_supercells), it needs to be mapped to the primitive cell.
By default, VASP chooses the primitive-cell FFT mesh to be consistent with the current [ENCUT](https://vasp.at/wiki/ENCUT).
However, sometimes it might be necessary to specify the FFT grid dimensions manually via ELPH_POT_FFT_MESH.

The chosen values must be the same as the desired [NGX](https://vasp.at/wiki/NGX), [NGY](https://vasp.at/wiki/NGY) and [NGZ](https://vasp.at/wiki/NGZ) of the electron-phonon calculation in the primitive cell.

> **Tip**: In order to find the FFT grid dimensions corresponding to the primitive cell, you can start a minimal VASP calculation in the primitive cell and extract the values for NGX, NGY and NGZ from the OUTCAR file.

### Related tags and articles

- [ELPH_POT_GENERATE](https://vasp.at/wiki/ELPH_POT_GENERATE)

- [ELPH_POT_LATTICE](https://vasp.at/wiki/ELPH_POT_LATTICE)

- [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5)

- [CONTCAR_ELPH](https://vasp.at/wiki/CONTCAR_ELPH)

- [Electron-phonon potential from supercells](https://vasp.at/wiki/Electron-phonon_potential_from_supercells)

---

分类：Electron-phonon_interactions、INCAR tag
