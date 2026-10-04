# ELPH SELFEN MU RANGE

> 来源：[VASP Wiki · ELPH SELFEN MU RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

**说明**：List of the range of chemical potentials (in eV) at which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN MU RANGE` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

List of the range of chemical potentials (in eV) at which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.5.0

---

A set of different chemical potentials can be set using ELPH_SELFEN_MU_RANGE as a shift with respect to the Fermi level ${ E_F }$ as an alternative to [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU).

- *l* is the lower limit of the chemical potential range.

- *u* is the upper limit of the chemical potential range.

- *n* is the number of steps between the two limits.

For example, `ELPH_SELFEN_MU_RANGE = -1.0 1.0 101` would create a list of **101** points around the Fermi level between ${ E_F - 1.0 }$ and ${ E_F + 1.0 }$.

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [NELECT](https://vasp.at/wiki/NELECT)

---

分类：Electron-phonon_interactions、INCAR tag
