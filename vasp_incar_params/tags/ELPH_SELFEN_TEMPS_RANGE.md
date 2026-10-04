# ELPH SELFEN TEMPS RANGE

> 来源：[VASP Wiki · ELPH SELFEN TEMPS RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

**说明**：The range of temperatures (in K) at which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN TEMPS RANGE` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

The range of temperatures (in K) at which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.5.0

---

This list of temperatures is used to determine the chemical potential, the occupation factors entering the electron self-energy due to electron-phonon coupling as well as the transport coefficients in the context of a [transport calculation](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).


- *l* is the lower limit of the temperature range.

- *u* is the upper limit of the temperature range.

- *n* is the number of steps between the two limits.

For example, `ELPH_SELFEN_TEMPS_RANGE = 0 700 41` would create a list of **41** points from 0 K to 700 K. This is printed in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file:

```
elph_selfen_temps=
      0.000
     17.500
     35.000
  ...
    665.000
    682.500
    700.000
```

At each temperature an electron-phonon calculation is performed, rather than defining it manually using [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS).

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [NELECT](https://vasp.at/wiki/NELECT)

---

分类：Electron-phonon_interactions、INCAR tag
