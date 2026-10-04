# PHON NWRITE

> 来源：[VASP Wiki · PHON NWRITE](https://vasp.at/wiki/PHON_NWRITE)

**说明**：determines how much output is written to the file when computing the phonon dispersion .TRUE.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON NWRITE` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

PHON_NWRITE
determines how much output is written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file when computing the phonon dispersion [LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION)=.TRUE.

---

Positive numbers mean human-readable output, and negative numbers mean one-line format. The available options are:

| PHON_NWRITE | Description |
| --- | --- |
| 2 | For each q point, write the same as 1 and then the phonon modes with the displacement of each atom in the three cartesian directions per line. |
| 1 | For each q point, q-point coordinates are written in one line and the phonon frequencies are written one branch per line in different units. |
| 0 | No phonon output is written to OUTCAR. |
| -1 | For each q point, only a single line is written containing q-point coordinates and frequencies. |
| -2 | For each q point, q-point coordinates and frequencies are written in separate blocks and frequencies are reported in different units. |
| -3 | Like -2, but in addition, the phonon eigenvectors are written for each q point. |

> **Mind**: Only available as of VASP 6.3.2.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPHON_DISPERSION%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
