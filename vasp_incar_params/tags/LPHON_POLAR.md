# LPHON POLAR

> 来源：[VASP Wiki · LPHON POLAR](https://vasp.at/wiki/LPHON_POLAR)

**说明**：includes dipole-dipole corrections in the computation of the phonon dispersion. For this mode, and must also be set.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPHON POLAR` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LPHON_POLAR includes dipole-dipole corrections in the computation of the phonon dispersion. For this mode, [PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC) and [PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES) must also be set.

---

If the material is non-metallic and polar (i.e. two or more atoms in the unit cell carry nonzero Born effective charge tensors), a special treatment of the long-range dipole-dipole interaction is required to obtain a smooth phonon dispersion.
The dipole-dipole part of the interatomic force-constants is evaluated using an Ewald summation with the number of ${ \mathbf{G} }$ vectors determined by the cutoff length ([PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)).

In the case of metals, the dielectric function is infinite, for nonpolar semiconductors the Born effective charges are zero which in both cases means that the [long-range interatomic force-constants](https://vasp.at/wiki/Phonons:_Theory#Long-range_interatomic_force_constants_.28LO-TO_splitting.29) are zero and this dipole-dipole correction does not need to be applied.

> **Mind**: Only available as of VASP 6.3.2.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPHON_POLAR%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
