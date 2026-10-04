# ELPH SELFEN TEMPS

> 来源：[VASP Wiki · ELPH SELFEN TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

**说明**：List of temperatures for which to compute the electron self-energy due to electron-phonon coupling.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN TEMPS` |
| 类型 | [real array] |
| 默认值 | 0 100 200 300 400 500 |

## 官方文档

List of temperatures for which to compute the electron self-energy due to electron-phonon coupling.

> **Mind**: Available as of VASP 6.5.0

---

This list of temperatures is used to determine the chemical potential, the occupation factors entering the electron self-energy due to electron-phonon coupling as well as the transport coefficients in the context of a [transport calculation](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).

The chemical potential is determined for the list of temperatures ELPH_SELFEN_TEMPS and carrier concentrations specified by
[ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN) or [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL). You can also express a range of temperatures using [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE). Alternatively, one can specify the chemical potential and determine the carrier concentration using [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU).

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

---

分类：Electron-phonon_interactions、INCAR tag
