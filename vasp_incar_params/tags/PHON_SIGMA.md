# PHON SIGMA

> 来源：[VASP Wiki · PHON SIGMA](https://vasp.at/wiki/PHON_SIGMA)

**说明**：Set the width of the Gaussian function in eV to compute the phonon density of states.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON SIGMA` |
| 类型 | [real] |
| 默认值 | 0.0005 eV |

## 官方文档

Set the width of the Gaussian function in eV to compute the phonon density of states.

---

The density of states is computed between
${ [\omega_{\text{min}}-5\sigma,\omega_{\text{max}}+5\sigma] }$ with
${ \omega_{\text{min}} }$ and
${ \omega_{\text{max}} }$ the lowest and highest phonon frequency and
${ \sigma }$ the broadening PHON_SIGMA.
The number of energy points in this interval is set by [PHON_NEDOS](https://vasp.at/wiki/PHON_NEDOS).

> **Mind**: Only available as of VASP 6.4.0.

### Related tags and articles

[QPOINTS](https://vasp.at/wiki/QPOINTS),
[PHON_NWRITE](https://vasp.at/wiki/PHON_NWRITE),
[LPHON_POLAR](https://vasp.at/wiki/LPHON_POLAR),
[PHON_DIELECTRIC](https://vasp.at/wiki/PHON_DIELECTRIC),
[PHON_BORN_CHARGES](https://vasp.at/wiki/PHON_BORN_CHARGES),
[PHON_G_CUTOFF](https://vasp.at/wiki/PHON_G_CUTOFF)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LPHON_DISPERSION%22_incategory:%22Examples%22)

---

分类：INCAR tag、Phonons
