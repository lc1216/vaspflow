# MIXPRE

> 来源：[VASP Wiki · MIXPRE](https://vasp.at/wiki/MIXPRE)

**说明**：specifies the metric in the Broyden mixing scheme(4).

| 字段 | 值 |
| --- | --- |
| 标签 | `MIXPRE` |
| 类型 | 0 1 2 3 |
| 默认值 | 1 |

## 官方文档

MIXPRE specifies the metric in the Broyden mixing scheme([IMIX](https://vasp.at/wiki/IMIX)=4).

---


No preconditioning, metric=1

- MIXPRE=1

"Inverse Kerker" metric with automatically determined [BMIX](https://vasp.at/wiki/BMIX) (determined in such a way that the variation of the preconditioning weights covers a range of a factor 20)

- MIXPRE=2

"Inverse Kerker" metric with automatically determined [BMIX](https://vasp.at/wiki/BMIX) (determined in such a way that the variation of the preconditioning weights covers a range of a factor 200)

- MIXPRE=3 (implemented for test purposes; **not** recommended)

"Inverse Kerker" metric with [BMIX](https://vasp.at/wiki/BMIX) from [INCAR](https://vasp.at/wiki/INCAR), the weights for the metric are given by

${ P\left(G\right)=1+\frac{B^2}{G^2} }$

with ${ B }$=[BMIX](https://vasp.at/wiki/BMIX).

The preconditioning is done only on the total charge density (i.e. up+down component) and not on the magnetization charge density (i.e. up-down component). In our experience, the introduction of a metric always improves the convergence speed. The best choice is MIXPRE=1 (i.e. the default).

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[AMIN](https://vasp.at/wiki/AMIN),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22MIXPRE%22_incategory:%22Examples%22)

---

分类：Density mixing、INCAR tag
