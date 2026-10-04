# PHON NEDOS

> 来源：[VASP Wiki · PHON NEDOS](https://vasp.at/wiki/PHON_NEDOS)

**说明**：Sets the number of frequency points to compute the phonon density of states.

| 字段 | 值 |
| --- | --- |
| 标签 | `PHON NEDOS` |
| 类型 | [integer] |
| 默认值 | 2000 |

## 官方文档

Sets the number of frequency points to compute the phonon density of states.

---

The density of states is computed between
${ [\omega_{\text{min}}-5\sigma,\omega_{\text{max}}+5\sigma] }$ with
${ \omega_{\text{min}} }$ and
${ \omega_{\text{max}} }$ the lowest and highest phonon frequency and
${ \sigma }$ the broadening [PHON_SIGMA](https://vasp.at/wiki/PHON_SIGMA).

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
