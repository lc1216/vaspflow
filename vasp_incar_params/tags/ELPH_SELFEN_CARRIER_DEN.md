# ELPH SELFEN CARRIER DEN

> 来源：[VASP Wiki · ELPH SELFEN CARRIER DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

**说明**：List of additional carrier densities in units of $cm^{-3}$ at which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN CARRIER DEN` |
| 类型 | [real array] |
| 默认值 | 0.0 |

## 官方文档

List of additional carrier densities in units of ${ cm^{-3} }$ at which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.5.0

---

From each carrier density specified in the array, a positive (electron doping) or negative (hole doping) number of electrons is added to the value of [NELECT](https://vasp.at/wiki/NELECT) and the chemical potential computed for the list of temperatures specified by [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS).

> **Important**: The ELPH_SELFEN_CARRIER_DEN adds electrons when positive, i.e., n-doping; when negative, ELPH_SELFEN_CARRIER_DEN removes electrons from the system, i.e., p-doping.


```
                  Number of electrons per cell
                  ----------------------------
T=      0.00000000    18.00000048    18.00000477    18.00004770
T=    100.00000000    18.00000048    18.00000477    18.00004770
T=    200.00000000    18.00000048    18.00000477    18.00004770
T=    300.00000000    18.00000048    18.00000477    18.00004770
T=    400.00000000    18.00000048    18.00000477    18.00004770
T=    500.00000000    18.00000048    18.00000477    18.00004770
                  ----------------------------
                      Chemical potential
                  ----------------------------
T=      0.00000000     3.59844447     3.63257112     3.70609450
T=    100.00000000     3.59030071     3.62874001     3.70431410
T=    200.00000000     3.56867975     3.61741491     3.69897926
T=    300.00000000     3.56382644     3.60063388     3.69013925
T=    400.00000000     3.57552043     3.59226062     3.67812706
T=    500.00000000     3.58994519     3.59815865     3.66491104
                  ----------------------------
```

In the above tables, the number of elements in ELPH_SELFEN_CARRIER_DEN determines the number of columns, while the number of elements in [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS) determines the number of rows.
Specifying more than one carrier density in ELPH_SELFEN_CARRIER_DEN creates additional [electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators).

Instead of specifying a carrier density, it is possible to explicitly specify the additional number of electrons to be added by using the [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL) tag. Alternatively, one can specify the chemical potential directly and determine the carrier concentration using [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU).

The information related to the chemical potential calculation can be found under the Chemical potential calculation section in the [OUTCAR](https://vasp.at/wiki/OUTCAR).

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

- [NELECT](https://vasp.at/wiki/NELECT)

---

分类：Electron-phonon_interactions、INCAR tag
