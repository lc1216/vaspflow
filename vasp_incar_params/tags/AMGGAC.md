# AMGGAC

> 来源：[VASP Wiki · AMGGAC](https://vasp.at/wiki/AMGGAC)

**说明**：is a parameter that multiplies the meta-GGA correlation functional (available as of VASP.6.4.0).

| 字段 | 值 |
| --- | --- |
| 标签 | `AMGGAC` |
| 类型 | [real] |
| 默认值 | 1.0 if LHFCALC = .FALSE. or AEXX ≠ 1.0 = 0.0 if LHFCALC = .TRUE. and AEXX = 1.0 |
| 默认值条件 | if $=$.FALSE. or $\neq$1.0 → 0.0 |

## 官方文档

AMGGAC is a parameter that multiplies the meta-GGA correlation functional (available as of VASP.6.4.0).

---

AMGGAC can be used as the fraction of  meta-GGA correlation in a Hartree-Fock/DFT hybrid functional.

> **Mind**: Note the difference with respect to AGGAC: AMGGAC multiplies the whole meta-GGA correlation functional, while AGGAC multiplies only the gradient-correction term of a GGA correlation functional.

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22AMGGAC%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
