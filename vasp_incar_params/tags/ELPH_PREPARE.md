# ELPH PREPARE

> 来源：[VASP Wiki · ELPH PREPARE](https://vasp.at/wiki/ELPH_PREPARE)

**说明**：Writes the potential, the force-constants and other information related to electron-phonon interactions to the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH PREPARE` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Writes the potential, the force-constants and other information related to electron-phonon interactions to the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file.

> **Mind**: Available as of VASP 6.5.0

---

In order to calculate electron-phonon interactions, one must first [perform finite-difference calculations in the supercell](https://vasp.at/wiki/Electron-phonon_potential_from_supercells) and generate the [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5) file.
To do this using [phelel](https://github.com/phonopy/phelel), it is necessary to provide additional supercell information to phelel.
Afterwards, phelel can be used to calculate the required derivatives and produce the [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5) file.
For further information on this workflow, please consult the online documentation of [phelel](https://github.com/phonopy/phelel).

### Related tags and articles

- [Electron-phonon potential from supercells](https://vasp.at/wiki/Electron-phonon_potential_from_supercells)

- [phelel_params.hdf5](https://vasp.at/wiki/Phelel_params.hdf5)

---

分类：Electron-phonon_interactions、INCAR tag
