# PHON G CUTOFF

> 来源：[VASP Wiki · PHON G CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

**说明**：sets the cutoff radius in reciprocal space used to determine the number of $\mathbf{G}$ vectors involved in the Ewald sum in polar phonon calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON G CUTOFF` |
| 类型 | [real] |
| 默认值 | 8.0 |

## 官方文档

PHON_G_CUTOFF sets the cutoff radius in reciprocal space used to determine the number of ${ \mathbf{G} }$ vectors involved in the Ewald sum in polar phonon calculations.

---

The Ewald sum that accounts for the long-range electrostatic interactions in phonon calculations runs over all G-vectors inside a cutoff sphere.
The radius of this sphere is given by PHON_G_CUTOFF as a multiple of the longest reciprocal lattice vector of the primitive cell (as detected by VASP).
Specifying the cutoff this way (as opposed to an absolute length or energy) ensures a default value that is relatively system-independent.

The default value of PHON_G_CUTOFF is a safe choice in most cases.
Lowering PHON_G_CUTOFF can result in faster phonon calculations.
However, ensure that the phonon spectrum is properly converged.
If you run into convergence problems, try raising the value until the phonon dispersion converges.

For more information on polar phonon calculations, see [LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR).

> **Mind**: Only available as of VASP 6.3.2.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[LPHON_DISPERSION](https://vasp.at/wiki/LPHON_DISPERSION),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PHON_G_CUTOFF%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
