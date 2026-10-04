# NEDOS

> 来源：[VASP Wiki · NEDOS](https://vasp.at/wiki/NEDOS)

**说明**：Number of grid points for the electronic density of states (DOS) and dielectric function.

| 字段 | 值 |
| --- | --- |
| 标签 | `NEDOS` |
| 类型 | [integer] |
| 默认值 | 301 |

## 官方文档

Number of grid points for the electronic [density of states](https://vasp.at/wiki/Density_of_states) (DOS) and [dielectric function](https://vasp.at/wiki/Dielectric_function).

---

The energy range between [EMIN](https://vasp.at/wiki/EMIN) and [EMAX](https://vasp.at/wiki/EMAX) is divided into
NEDOS intervals to obtain the grid points. The DOS for the corresponding energy is written in the [DOSCAR](https://vasp.at/wiki/DOSCAR) file.

> **Tip**: Compare the DOS to the integrated DOS (also written on DOSCAR) to check if the default NEDOS is too small to resolve narrow peaks properly. At least one peak should show up at every step of the integrated DOS.

The smallest peak widths from the dispersion of the respective bands can be estimated by having a look at the Kohn-Sham eigenvalues written in [OUTCAR](https://vasp.at/wiki/OUTCAR). NEDOS has to be chosen sufficiently large to resolve this dispersion. In addition, the
energy interval defined by [EMIN](https://vasp.at/wiki/EMIN) and [EMAX](https://vasp.at/wiki/EMAX) can be modified.

NEDOS is also used to set the total number of frequency points when calculating the [dielectric function](https://vasp.at/wiki/Dielectric_function).

### Related tags and articles

[EMIN](https://vasp.at/wiki/EMIN), [EMAX](https://vasp.at/wiki/EMAX),
[DOSCAR](https://vasp.at/wiki/DOSCAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NEDOS%22_incategory:%22Examples%22)

---

分类：Density of states、Dielectric properties、INCAR tag
