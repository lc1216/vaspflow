# LPHON READ FORCE CONSTANTS

> 来源：[VASP Wiki · LPHON READ FORCE CONSTANTS](https://vasp.at/wiki/LPHON_READ_FORCE_CONSTANTS)

**说明**：read the force constants from a vaspin.h5 file containing the force constants computed with a previous VASP run.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPHON READ FORCE CONSTANTS` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LPHON_READ_FORCE_CONSTANTS read the force constants from a vaspin.h5 file containing the force constants computed with a previous VASP run.

---

After the computation of the force constants using finite-differences ([IBRION](https://vasp.at/wiki/IBRION)=5,6) or density-functional perturbation theory ([IBRION](https://vasp.at/wiki/IBRION)=7,8) on a supercell the force constants are written to the vaspout.h5 file.
To plot the phonon dispersion on a different path the user can modify the [QPOINTS](https://vasp.at/wiki/QPOINTS) file and read the force constants computed previously (i.e. without performing the finite-differences computations on supercells again).
Note that when this is set only the phonon dispersion is performed and then VASP quits without running any additional calculation specified in the [INCAR](https://vasp.at/wiki/INCAR) file.

> **Mind**: Only available as of VASP 6.4.0.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPHON_DISPERSION%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
