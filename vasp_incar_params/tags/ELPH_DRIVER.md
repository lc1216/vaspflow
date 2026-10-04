# ELPH DRIVER

> 来源：[VASP Wiki · ELPH DRIVER](https://vasp.at/wiki/ELPH_DRIVER)

**说明**：Chooses which driver to use for electron-phonon calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH DRIVER` |
| 类型 | el mels |
| 默认值 | el |

## 官方文档

Chooses which driver to use for electron-phonon calculations.

> **Mind**: Available as of VASP 6.5.0

> **Warning**: There was a known issue 54 for electron-phonon calculations using `ISPIN = 2` for VASP 6.5.0 and 6.5.1 that was fixed in VASP 6.6.0.

---

This is a high-level tag that chooses what to compute during an electron-phonon calculation.
Currently, the following drivers are supported:


Computes the phonon-induced electron self-energy. This can be used to compute the [renormalization of the electronic band structure](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling) and [electronic transport properties](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).

`ELPH_DRIVER = mels`

Computes the electron-phonon matrix elements and writes them to the [vaspelph.h5](https://vasp.at/wiki/Vaspelph.h5) file. For performance reasons, it is usually not recommended to write the matrix elements and process them externally. However, this mode is still useful for analyzing or plotting the matrix elements directly.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_DECOMPOSE](https://vasp.at/wiki/ELPH_DECOMPOSE)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

---

分类：Electron-phonon_interactions、INCAR tag
