# PHON BORN CHARGES

> 来源：[VASP Wiki · PHON BORN CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES)

**说明**：sets the Born effective charges to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when .TRUE.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON BORN CHARGES` |
| 类型 | [3x3xNIONS real] |
| 默认值 | None |

## 官方文档

PHON_BORN_CHARGES sets the Born effective charges to be used for the dipole-dipole corrections in the computation of the phonon dispersion. This is only used when [LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR)=.TRUE.

---

If the material is non-metallic and polar (i.e. two or more atoms in the unit cell carry nonzero Born effective charge tensors), a special treatment of the long-range dipole-dipole interaction is required to obtain a smooth phonon dispersion.
This is activated by setting [LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR)=.TRUE. and supplying the static dielectric tensor ([PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC)) and the Born-effective charges (PHON_BORN_CHARGES) which can be obtained in a separate VASP calculation using the [LEPSILON](https://vasp.at/wiki/LEPSILON) or [LCALCEPS](https://vasp.at/wiki/LCALCEPS) tag.
The dipole-dipole part of the interatomic force-constants is evaluated using an Ewald summation with the number of ${ \mathbf{G} }$ vectors determined by the cutoff length ([PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)).

> **Mind**: Only available as of VASP 6.3.2.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PHON_BORN_CHARGES%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
