# ELPH POT LATTICE

> 来源：[VASP Wiki · ELPH POT LATTICE](https://vasp.at/wiki/ELPH_POT_LATTICE)

**说明**：Allows specifying an alternative primitive cell for the mapping of the electron-phonon potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH POT LATTICE` |
| 类型 | [3x3 real] |
| 默认值 | — |

## 官方文档

Allows specifying an alternative primitive cell for the mapping of the electron-phonon potential.

> **Mind**: Available as of VASP 6.5.0

---

Once the electron-phonon potential [has been computed in the supercell](https://vasp.at/wiki/Electron-phonon_potential_from_supercells), it needs to be mapped to the primitive cell.
This is done via `ELPH_POT_GENERATE = True`.
By default, VASP performs the mapping for the primitive cell that is found by the symmetry routines and that is reported in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.
In cases where the primitive cell needs to be specified manually, ELPH_POT_LATTICE can be used.

These lattice vectors are then used to construct the primitive-cell information in the [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5) file.

> **Mind**: The supplied lattice vectors must span a valid primitive cell of the supercell or the code will exit with an error.

> **Tip**: The primitive cell used for mapping is also written to the CONTCAR_ELPH file, which can conveniently be used as the POSCAR input for the subsequent electron-phonon calculation. This ensures that the primitive-cell calculation is consistent with the information in the phelel_params.hdf5 file.

### Related tags and articles

- [ELPH_POT_GENERATE](https://vasp.at/wiki/ELPH_POT_GENERATE)

- [ELPH_POT_FFT_MESH](https://vasp.at/wiki/ELPH_POT_FFT_MESH)

- [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5)

- [CONTCAR_ELPH](https://vasp.at/wiki/CONTCAR_ELPH)

- [Electron-phonon potential from supercells](https://vasp.at/wiki/Electron-phonon_potential_from_supercells)

---

分类：Electron-phonon_interactions、INCAR tag
