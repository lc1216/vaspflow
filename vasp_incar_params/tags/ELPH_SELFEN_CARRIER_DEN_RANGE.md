# ELPH SELFEN CARRIER DEN RANGE

> 来源：[VASP Wiki · ELPH SELFEN CARRIER DEN RANGE](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN_RANGE)

**说明**：List of carrier density ranges in logarithmic scale (in $cm^{-3}$) at which to compute the phonon-mediated electron self-energy and transport coefficients.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN CARRIER DEN RANGE` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

List of carrier density ranges in logarithmic scale (in ${ cm^{-3} }$) at which to compute the phonon-mediated electron self-energy and transport coefficients.

> **Mind**: Available as of VASP 6.6.0

---


- *l* is the lower limit of the carrier density range.

- *u* is the upper limit of the carrier density range.

- *n* is the number of steps between the two limits.

The range of carrier densities is used to generate a log-scale mesh of carrier densities.

> **Important**: l or u must be both positive (n-doping) or both negative (p-doping).

You can add the range (*l* *u* *n*) N times, so you can have several different meshes of holes or electrons or both. For example, `ELPH_SELFEN_CARRIER_DEN_RANGE = -1e20 -1e16 51 1e20 1e16 51` would create a list of two meshes of carrier densities, (`-1e20 -1e16 51`) and (`1e20 1e16 51`). The first mesh has `51` carrier densities of holes between `-1e16` and `-1e20`; the second mesh has `51` carrier densities of electrons between `1e16` and `1e20`. You could also include more meshes if you want. You can check the carriers that you have chosen in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file:

```
Chemical potential calculation:
===============================

elph_ismear=-24
elph_fermi_nedos=     501
elph_selfen_carrier_den=
 -0.100E+21
 -0.832E+20
 -0.692E+20
...
 -0.145E+17
 -0.120E+17
 -0.100E+17
  0.100E+21
  0.832E+20
  0.692E+20
...
  0.145E+17
  0.120E+17
  0.100E+17
```

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Electron-phonon accumulators](https://vasp.at/wiki/Electron-phonon_accumulators)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [ELPH_SELFEN_MU_RANGE](https://vasp.at/wiki/ELPH_SELFEN_MU_RANGE)

- [ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN)

- [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL)

- [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS)

- [ELPH_SELFEN_TEMPS_RANGE](https://vasp.at/wiki/ELPH_SELFEN_TEMPS_RANGE)

- [NELECT](https://vasp.at/wiki/NELECT)

---

分类：Electron-phonon_interactions、INCAR tag
