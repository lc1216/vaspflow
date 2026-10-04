# ELPH ISMEAR

> 来源：[VASP Wiki · ELPH ISMEAR](https://vasp.at/wiki/ELPH_ISMEAR)

**说明**：Chooses the smearing method to determine the fermi level and chemical potential before an electron-phonon calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH ISMEAR` |
| 类型 | -15 -14 -5 -4 -1 0 [integer]>0 |
| 默认值 | 0 |

## 官方文档

Chooses the smearing method to determine the fermi level and chemical potential before an electron-phonon calculation.

> **Mind**: Available as of VASP 6.5.0

---

ELPH_ISMEAR is very similar to [ISMEAR](https://vasp.at/wiki/ISMEAR).
The difference is that ELPH_ISMEAR is used to determine the chemical potential in the context of electron-phonon calculation.
The Kohn-Sham states for which to calculate the chemical potential correspond to the **k**-point grid specified via the [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH) file.

The chemical potential is determined for the list of temperatures [ELPH_SELFEN_TEMPS](https://vasp.at/wiki/ELPH_SELFEN_TEMPS) and carrier concentrations specified by
[ELPH_SELFEN_CARRIER_DEN](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_DEN) or [ELPH_SELFEN_CARRIER_PER_CELL](https://vasp.at/wiki/ELPH_SELFEN_CARRIER_PER_CELL). Alternatively, one can specify the chemical potential and determine the carrier concentration using [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU).

### Tag options

`ELPH_ISMEAR > 1`

Method of Methfessel-Paxton of order ELPH_ISMEAR (for details see [ISMEAR](https://vasp.at/wiki/ISMEAR))


Gaussian smearing (for details see [ISMEAR](https://vasp.at/wiki/ISMEAR))

`ELPH_ISMEAR = -1`

Fermi-Dirac smearing (for details see [ISMEAR](https://vasp.at/wiki/ISMEAR))

`ELPH_ISMEAR = -4`

Tetrahedron method (zero temperature) (for details see [ISMEAR](https://vasp.at/wiki/ISMEAR))

`ELPH_ISMEAR = -5`

Tetrahedron method (zero temperature) with Blöchl corrections (for details see [ISMEAR](https://vasp.at/wiki/ISMEAR))

`ELPH_ISMEAR = -14`

Tetrahedron method (finite temperature)

`ELPH_ISMEAR = -15`

Tetrahedron method (finite temperature) with Blöchl corrections

`ELPH_ISMEAR = -24`

Tetrahedron method (finite temperature) - same as -14 but using a faster and memory saving algorithm

### Related tags and articles

- [ISMEAR](https://vasp.at/wiki/ISMEAR)

- [ELPH_SELFEN_MU](https://vasp.at/wiki/ELPH_SELFEN_MU)

- [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH)

---

分类：Electron-phonon_interactions、INCAR tag
