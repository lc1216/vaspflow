# XC C

> 来源：[VASP Wiki · XC C](https://vasp.at/wiki/XC_C)

**说明**：Multiplication factors for the components of the functional given by the tag.

| 字段 | 值 |
| --- | --- |
| 标签 | `XC C` |
| 类型 | [real array] |
| 默认值 | 1.0*NXC |

## 官方文档

Multiplication factors for the components of the functional given by the [XC](https://vasp.at/wiki/XC) tag.

---

XC_C sets the factors that multiply each component of the functional specified with the [XC](https://vasp.at/wiki/XC) tag. The number of values specified with XC_C has to be equal to the number of functional components set with [XC](https://vasp.at/wiki/XC) (NXC). Examples of how to use XC_C are provided at [XC](https://vasp.at/wiki/XC).

> **Mind**: • XC_C is available since VASP.6.4.3. • The XC_C tag can be used together with the ALDAX, ALDAC, AGGAX, AGGAC, AMGGAX, and AMGGAC tags that can be used when LHFCALC=.TRUE.. Such examples are provided at XC.

### Related tags and articles

[XC](https://vasp.at/wiki/XC),
[XCm_Pn](https://vasp.at/wiki/XCm_Pn),
[GGA](https://vasp.at/wiki/GGA),
[METAGGA](https://vasp.at/wiki/METAGGA),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22XC_C%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
