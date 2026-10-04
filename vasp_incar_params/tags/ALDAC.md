# ALDAC

> 来源：[VASP Wiki · ALDAC](https://vasp.at/wiki/ALDAC)

**说明**：is a parameter that multiplies the LDA correlation functional or the LDA part of the GGA correlation functional.

| 字段 | 值 |
| --- | --- |
| 标签 | `ALDAC` |
| 类型 | [real] |
| 默认值 | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. and AEXX = 1.0 |
| 默认值条件 | if $=$.FALSE. or $\neq$1.0 → 0.0 |

## 官方文档

ALDAC is a parameter that multiplies the LDA correlation functional or the LDA part of the GGA correlation functional.

---

ALDAC can be used as the fraction of LDA correlation in a Hartree-Fock/DFT hybrid functional.

> **Mind**: • ALDAC is implemented for all functionals listed at GGA except AM05. • ALDAC is implemented for the functionals from Libxc (see LIBXC1 for details).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ALDAC%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
