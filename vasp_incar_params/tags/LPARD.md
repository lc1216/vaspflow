# LPARD

> 来源：[VASP Wiki · LPARD](https://vasp.at/wiki/LPARD)

**说明**：Determines whether partial (band and/or k-point-decomposed) charge densities are evaluated.

| 字段 | 值 |
| --- | --- |
| 标签 | `LPARD` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Determines whether partial (band and/or **k**-point-decomposed) charge densities are evaluated.

---

An LPARD run is a postprocessing step that requires a pre-converged calculation. It writes the partial density, or multiple partial charge densities, to one [PARCHG](https://vasp.at/wiki/PARCHG) file or several PARCHG.*.* files, depending on the setting of [LSEPB](https://vasp.at/wiki/LSEPB) and [LSEPK](https://vasp.at/wiki/LSEPK).
If [LPARDH5](https://vasp.at/wiki/LPARDH5) = .TRUE., the output is redirected from [PARCHG](https://vasp.at/wiki/PARCHG) to [vaspout.h5](https://vasp.at/wiki/Vaspout.h5).

> **Warning**: The orbitals read from the WAVECAR file must be converged in a prior VASP run.

> **Warning**: LPARD is not supported for noncollinear calculations (LNONCOLLINEAR=true).

There are various ways to divide the partial charge density. You can pick the contributing bands either by index (refer to [NBMOD](https://vasp.at/wiki/NBMOD) and [IBAND](https://vasp.at/wiki/IBAND)) or by energy range (refer to [EINT](https://vasp.at/wiki/EINT)), and select contributing **k** points through [KPUSE](https://vasp.at/wiki/KPUSE).

> **Mind**: If only the LPARD tag is set, without any other tags to specify the separation of charge, then the NBMOD tag defaults to -1. The valence charge density (without the augmentation charges) is then written to the CHGCAR file, and no other partial charge output is generated.

### Related tags and articles

[IBAND](https://vasp.at/wiki/IBAND),
[EINT](https://vasp.at/wiki/EINT),
[NBMOD](https://vasp.at/wiki/NBMOD),
[KPUSE](https://vasp.at/wiki/KPUSE),
[LSEPB](https://vasp.at/wiki/LSEPB),
[LSEPK](https://vasp.at/wiki/LSEPK),
[LPARDH5](https://vasp.at/wiki/LPARDH5),
[PARCHG](https://vasp.at/wiki/PARCHG),
[vaspout.h5](https://vasp.at/wiki/Vaspout.h5),
[Band-decomposed charge densities](https://vasp.at/wiki/Band-decomposed_charge_densities)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPARD%22_incategory:%22Examples%22)

---

---

分类：Charge density、INCAR tag
