# LRHFCALC

> 来源：[VASP Wiki · LRHFCALC](https://vasp.at/wiki/LRHFCALC)

**说明**：Switch on the decomposition of the exchange for the hybrid functionals using full Hartree-Fock exchange at long range.

| 字段 | 值 |
| --- | --- |
| 标签 | `LRHFCALC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

Switch on the decomposition of the exchange for the hybrid functionals using full Hartree-Fock exchange at long range.

---


${ E_{\mathrm{xc}}^{\mathrm{hybrid}}=a_{\mathrm{LR}} E_{\mathrm{x,LR}}^{\mathrm{HF}}(\mu) + E_{\mathrm{x,SR}}^{\mathrm{SL}}(\mu) + (1-a_{\mathrm{LR}})E_{\mathrm{x,LR}}^{\mathrm{SL}}(\mu) + E_{\mathrm{c}}^{\mathrm{SL}} }$

The mixing ${ a_{\mathrm{LR}} }$ and screening ${ \mu }$ are controlled by the [AEXX](https://vasp.at/wiki/AEXX) and [HFSCREEN](https://vasp.at/wiki/HFSCREEN) tags, respectively. The RSHXLDA or RSHXPBE functionals[[1]](https://vasp.at/wiki/#cite_note-iikura:jcp:2001-1)[[2]](https://vasp.at/wiki/#cite_note-gerber:cpl:2005-2)[[3]](https://vasp.at/wiki/#cite_note-gerber:jcp:2007-3) are examples of such functionals and
their settings are shown on the [page listing the hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals).

> **Mind**: • If LRHFCALC=.TRUE., then LHFCALC=.TRUE. is automatically set. • If LRHFCALC=.TRUE., then AEXX=1 is automatically set, but AEXX can be set to another value.

> **Important**: When AEXX=1 (the default for LRHFCALC=.TRUE.), the correlation ${ E_{\mathrm{c}}^{\mathrm{SL}} }$ is not included. However, it can be included by setting ALDAC=1.0 and AGGAC=1.0.

### Related tags and articles

[LHFCALC](https://vasp.at/wiki/LHFCALC),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[AEXX](https://vasp.at/wiki/AEXX),
[LMODELHF](https://vasp.at/wiki/LMODELHF),
[LTHOMAS](https://vasp.at/wiki/LTHOMAS),
[list of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LRHFCALC%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-iikura:jcp:2001_1-0) [H. Iikura, T. Tsuneda, T. Yanai, and K. Hirao, *A long-range correction scheme for generalized-gradient-approximation exchange functionals*, J. Chem. Phys. **115**, 3540 (2001).](http://doi.org/10.1063/1.1383587)

- [↑](https://vasp.at/wiki/#cite_ref-gerber:cpl:2005_2-0) [I. C. Gerber and J. G. Ángyán, *Hybrid functional with separated range*, Chem. Phys. Lett. **415**, 100 (2005).](http://doi.org/10.1016/j.cplett.2005.08.060)

- [↑](https://vasp.at/wiki/#cite_ref-gerber:jcp:2007_3-0) [I. C. Gerber, J. G. Ángyán, M. Marsman, and G. Kresse, *Range separated hybrid density functional with long-range Hartree-Fock exchange applied to solids*, J. Chem. Phys. **127**, 054101 (2007).](http://doi.org/10.1063/1.2759209)

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
