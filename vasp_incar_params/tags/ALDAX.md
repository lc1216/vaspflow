# ALDAX

> 来源：[VASP Wiki · ALDAX](https://vasp.at/wiki/ALDAX)

**说明**：is a parameter that multiplies the LDA exchange functional or the LDA part of the GGA exchange functional.

| 字段 | 值 |
| --- | --- |
| 标签 | `ALDAX` |
| 类型 | [real] |
| 默认值 | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. |
| 默认值条件 | if.TRUE. → 1.0 |

## 官方文档

ALDAX is a parameter that multiplies the LDA exchange functional or the LDA part of the GGA exchange functional.

---

ALDAX can be used as the fraction of LDA exchange in a Hartree-Fock/DFT hybrid functional.


> **Mind**: • For versions of VASP prior to 6.4.0, ALDAX was constrained to be equal to 1.0-AEXX. This constraint is lifted since VASP.6.4.0. • ALDAX is implemented for all functionals listed at GGA except AM05. • ALDAX is implemented for the functionals from Libxc (see LIBXC1 for details).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ALDAX%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
