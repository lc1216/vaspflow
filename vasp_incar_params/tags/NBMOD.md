# NBMOD

> 来源：[VASP Wiki · NBMOD](https://vasp.at/wiki/NBMOD)

**说明**：controls how bands are selected when computing partial charge densities.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBMOD` |
| 类型 | -3 -2 -1 0 [positive integer] |
| 默认值 | n if IBAND is set and contains n values = -2 if EINT is set and IBAND is not set = -1 if neither EINT nor IBAND are set |
| 默认值条件 | if is set and contains n values → -2；if is set and is not set → -1 |

## 官方文档

NBMOD controls how bands are selected when computing [partial charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities).

---

NBMOD is used with other tags to define the mode of band selection for partial charge densities in [PARCHG](https://vasp.at/wiki/PARCHG), [vaspout.h5](https://vasp.at/wiki/Vaspout.h5), or [CHGCAR](https://vasp.at/wiki/CHGCAR) files. There are several ways to set this tag.


If a positive integer is passed, NBMOD represents the number of values in the array [IBAND](https://vasp.at/wiki/IBAND). If [IBAND](https://vasp.at/wiki/IBAND) is specified, NBMOD is set automatically to the number of values passed in [IBAND](https://vasp.at/wiki/IBAND).

> **Tip**: There is no good reason to set NBMOD to a positive integer since it will be overwritten regardless if IBAND is set or not. Use the IBAND tag alone to enter this mode.

- NBMOD = 0: Use all bands

All bands, even unoccupied ones, are contributing to calculating the partial charge density. E.g. the resulting partial charge density in the [PARCHG](https://vasp.at/wiki/PARCHG) file will sum up to twice the value of the number of total bands [NBANDS](https://vasp.at/wiki/NBANDS).

- NBMOD = -1: Use all occupied bands

This mode writes the charge density of all occupied states to the [CHGCAR](https://vasp.at/wiki/CHGCAR) file, and no [PARCHG](https://vasp.at/wiki/PARCHG) file is produced. In contrast to producing a [CHGCAR](https://vasp.at/wiki/CHGCAR) file from the [WAVECAR](https://vasp.at/wiki/WAVECAR) input without the partial charges methodology (e.g. by setting [LPARD](https://vasp.at/wiki/LPARD) = .FALSE., [ALGO](https://vasp.at/wiki/ALGO) = None, and [NELM](https://vasp.at/wiki/NELM) = 1), the [augmentation occupancies](https://vasp.at/wiki/Projector-augmented-wave_formalism#The_compensation_or_augmentation_density) is not included in the produced [CHGCAR](https://vasp.at/wiki/CHGCAR) file for NBMOD = -1. However, the fine FFT grid's valence charge density is equivalent.

- NBMOD = -2: Use an absolute energy interval to select contributing bands

The partial charge density is calculated for electrons in the energy interval specified by [EINT](https://vasp.at/wiki/EINT).

- NBMOD = -3: Use an energy interval to select contributing bands and add the Fermi energy ${ \epsilon_f }$ to the passed values

The partial charge density is calculated for electrons in the energy interval specified by [EINT](https://vasp.at/wiki/EINT). In this mode, the values in [EINT](https://vasp.at/wiki/EINT) are interpreted as relative to the Fermi energy ${ \epsilon_f }$. E.g. if [EINT](https://vasp.at/wiki/EINT) = -0.1 0.5 and ${ \epsilon_f }$ = 2.43, the chosen energy interval will range from 2.33 to 2.93 eV.

### Related tags and articles

[LPARD](https://vasp.at/wiki/LPARD),
[IBAND](https://vasp.at/wiki/IBAND),
[EINT](https://vasp.at/wiki/EINT),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NBMOD%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
