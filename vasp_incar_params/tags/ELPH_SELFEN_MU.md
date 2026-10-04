# ELPH SELFEN MU

> 来源：[VASP Wiki · ELPH SELFEN MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

**说明**：List of chemical potentials at which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN MU` |
| 类型 | [real array] |
| 默认值 | 0.0 |

## 官方文档

List of chemical potentials at which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.5.0

---

Each chemical potential specified in the list will be added to the Fermi energy determined for the **k** point grid [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH).
This Fermi energy might be different from the one determined in the self-consistent calculation if the **k** point meshes or [ELPH_ISMEAR](https://vasp.at/wiki/ELPH_ISMEAR) is different from [ISMEAR](https://vasp.at/wiki/ISMEAR).
The Fermi energy from the self-consistent and non-self-consistent calculations can be read from the [OUTCAR](https://vasp.at/wiki/OUTCAR) file. For example

```
$ grep "Fermi energy" OUTCAR
 Fermi energy:         3.5134142202
 Fermi energy:         3.5314189274 eV (dense k-point grid)
```

This can be verified Chemical potential calculation section of the [OUTCAR](https://vasp.at/wiki/OUTCAR) file.

```
                  Number of electrons per cell
                  ----------------------------
T=      0.00000000    18.00000452
T=    100.00000000    18.00000536
T=    200.00000000    18.00000792
T=    300.00000000    18.00001223
T=    400.00000000    18.00001792
T=    500.00000000    18.00002315

                  ----------------------------
                      Chemical potential
                  ----------------------------
T=      0.00000000     3.63141893
T=    100.00000000     3.63141893
T=    200.00000000     3.63141893
T=    300.00000000     3.63141893
T=    400.00000000     3.63141893
T=    500.00000000     3.63141893
                  ----------------------------
```

For each of these chemical potentials and temperatures, the number of electrons per cell is computed and reported.
These, in turn, can be converted to a carrier density by dividing by the volume of the unit cell.
If more than one value is present in ELPH_SELFEN_MU, more columns are added to the list of chemical potentials above and more instances of the electron self-energy [accumulators](https://vasp.at/wiki/Electron-phonon_accumulators) are created. Alternatively, you can specify a range of chemical potentials using [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE).
The number of rows is set by the list of temperatures in [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS).

Alternatively, one can specify the carrier density in units of ${ {m^{-3}} }$ by using the [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN) tag.

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_DEN_RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [NELECT](https://vasp.at/wiki/NELECT)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

---

分类：Electron-phonon_interactions、INCAR tag
