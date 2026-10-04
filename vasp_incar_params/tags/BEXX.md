# BEXX

> 来源：[VASP Wiki · BEXX](https://vasp.at/wiki/BEXX)

**说明**：specifies the fraction of short-range exact exchange in range-separated hybrid-functionals constructed with .TRUE.

| 字段 | 值 |
| --- | --- |
| 标签 | `BEXX` |
| 类型 | [real] |
| 默认值 | 1 if LHFCALC =.TRUE. |

## 官方文档

BEXX specifies the fraction of short-range exact exchange in range-separated hybrid-functionals constructed with [LMODELHF](https://vasp.at/wiki/LMODELHF)=.TRUE.

> **Mind**: Available as of VASP 6.6.0

> **Important**: Until VASP.6.5.1, the fraction of short-range exact exchange (when LMODELHF=.TRUE.) was fixed to 1 and could not be changed.

---

The BEXX tag specifies the fraction of short-range exact exchange in range-separated hybrid-functionals. This tag can be used only when [LMODELHF](https://vasp.at/wiki/LMODELHF)=.TRUE. More details can be found in the description of this class of [hybrid functionals](https://vasp.at/wiki/Hybrid_functionals:_formalism#HF_exchange_at_short_range_and_long_range_(error-function_screening)_with_different_mixings).

### Related tags and articles

[AEXX](https://vasp.at/wiki/AEXX),
[LMODELHF](https://vasp.at/wiki/LMODELHF),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[LRHFCALC](https://vasp.at/wiki/LRHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22BEXX%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
