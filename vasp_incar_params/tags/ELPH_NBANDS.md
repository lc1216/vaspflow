# ELPH NBANDS

> 来源：[VASP Wiki · ELPH NBANDS](https://vasp.at/wiki/ELPH_NBANDS)

**说明**：Number of bands to compute on the dense k point grid for the electron-phonon driver

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH NBANDS` |
| 类型 | [integer] |
| 默认值 | NBANDS |

## 官方文档

Number of bands to compute on the dense **k** point grid for the electron-phonon driver

> **Mind**: Available as of VASP 6.5.0

---

For [transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering), this value should be as little as possible while including all the states potentially participating in the transport calculation.

In this case, the final result converges slowly with the number of bands in the calculation, similar to [RPA](https://vasp.at/wiki/RPA/ACFDT:_Correlation_energy_in_the_Random_Phase_Approximation), and [BSE](https://vasp.at/wiki/BSE_calculations) calculations.

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_NBANDS_SUM](https://vasp.at/wiki/ELPH_NBANDS_SUM)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

---

分类：Electron-phonon_interactions、INCAR tag
