# AGGAX

> 来源：[VASP Wiki · AGGAX](https://vasp.at/wiki/AGGAX)

**说明**：is a parameter that multiplies the gradient correction in the GGA exchange functional.

| 字段 | 值 |
| --- | --- |
| 标签 | `AGGAX` |
| 类型 | [real] |
| 默认值 | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. |
| 默认值条件 | if.TRUE. → 1.0 |

## 官方文档

AGGAX is a parameter that multiplies the gradient correction in the GGA exchange functional.

---

AGGAX can be used as the fraction of gradient correction in the GGA exchange in a Hartree-Fock/GGA hybrid functional.


> **Mind**: • AGGAX is implemented for all functionals listed at GGA except AM05. • AGGAX is implemented for the functionals from Libxc (see LIBXC1 for details).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22AGGAX%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
