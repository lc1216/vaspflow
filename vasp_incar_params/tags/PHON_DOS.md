# PHON DOS

> 来源：[VASP Wiki · PHON DOS](https://vasp.at/wiki/PHON_DOS)

**说明**：Select the approach to use when computing the phonon density-of-states (DOS).

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON DOS` |
| 类型 | 0 1 2 |
| 默认值 | 0 |

## 官方文档

Select the approach to use when computing the phonon density-of-states (DOS).

---

The possible values are

| PHON_DOS | Function |
| --- | --- |
| 0 | The phonon DOS computation is not performed. |
| 1 | A gaussian broadening function with a width specified by PHON_SIGMA is used. |
| 2 | The tetrahedron method is used. |

To get a representative density of states the [QPOINTS](https://vasp.at/wiki/QPOINTS) file should specify a regular mesh.

> **Mind**: Only available as of VASP 6.4.0.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF),
[PHON_SIGMA](https://vasp.at/wiki/PHON_SIGMA),
[PHON_NEDOS](https://vasp.at/wiki/PHON_NEDOS)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPHON_DISPERSION%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
