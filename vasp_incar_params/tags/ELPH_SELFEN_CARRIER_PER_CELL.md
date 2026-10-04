# ELPH SELFEN CARRIER PER CELL

> 来源：[VASP Wiki · ELPH SELFEN CARRIER PER CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

**说明**：List of additional number of carriers for which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN CARRIER PER CELL` |
| 类型 | [real array] |
| 默认值 | 0.0 |

## 官方文档

List of additional number of carriers for which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.5.0

---

Each number of carriers specified in the array is added to the value of [NELECT](https://vasp.at/wiki/NELECT) and the chemical potential computed for the list of temperatures specified by [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS).
A positive number adds electrons (electron doping), while a negative one removes (hole doping).


```
                  Number of electrons per cell
                  ----------------------------
T=      0.00000000    18.00100000    18.01000000    18.10000000
T=    100.00000000    18.00100000    18.01000000    18.10000000
T=    200.00000000    18.00100000    18.01000000    18.10000000
T=    300.00000000    18.00100000    18.01000000    18.10000000
T=    400.00000000    18.00100000    18.01000000    18.10000000
T=    500.00000000    18.00100000    18.01000000    18.10000000
                  ----------------------------
                      Chemical potential
                  ----------------------------
T=      0.00000000     3.94721622     4.38382135     4.91829386
T=    100.00000000     3.94656996     4.38304274     4.91799255
T=    200.00000000     3.94463398     4.38100398     4.91688588
T=    300.00000000     3.94140548     4.37778815     4.91488514
T=    400.00000000     3.93688727     4.37341919     4.91204101
T=    500.00000000     3.93108216     4.36792102     4.90841405
                  ----------------------------
```

The number of elements in ELPH_SELFEN_CARRIER_PER_CELL determines the number of columns in the tables above, while [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS) determines the number of rows.
Specifying more than one carrier density in ELPH_SELFEN_CARRIER_PER_CELL creates additional [electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators).

Instead of specifying the number of carriers, it is possible to specify an additional carrier density in units of ${ {m^{-3}} }$ via the [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN) tag. Alternatively, one can specify the chemical potential and determine the carrier concentration using [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU).

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [NELECT](https://vasp.at/wiki/NELECT)

---

分类：Electron-phonon_interactions、INCAR tag
