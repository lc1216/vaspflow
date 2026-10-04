# AMGGAX

> 来源：[VASP Wiki · AMGGAX](https://vasp.at/wiki/AMGGAX)

**说明**：is a parameter that multiplies the meta-GGA exchange functional (available as of VASP.6.4.0).

| 字段 | 值 |
| --- | --- |
| 标签 | `AMGGAX` |
| 类型 | [real] |
| 默认值 | 1.0- AEXX if LHFCALC =.TRUE. = 1.0 if LHFCALC =.FALSE. |
| 默认值条件 | if.TRUE. → 1.0 |

## 官方文档

AMGGAX is a parameter that multiplies the meta-GGA exchange functional (available as of VASP.6.4.0).

---

AMGGAX can be used as the fraction of meta-GGA exchange in a Hartree-Fock/DFT hybrid functional (possible since VASP.6.4.0).


> **Mind**: • Note the difference with respect to AGGAX: AMGGAX multiplies the whole meta-GGA exchange functional, while AGGAX multiplies only the gradient-correction term of a GGA exchange functional. • AMGGAX is implemented for the functionals from Libxc (see LIBXC1 for details).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22AMGGAX%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
