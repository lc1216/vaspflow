# OMEGATL

> 来源：[VASP Wiki · OMEGATL](https://vasp.at/wiki/OMEGATL)

**说明**：specifies the maximum frequency for the coarse part of the frequency grid.

| 字段 | 值 |
| --- | --- |
| 标签 | `OMEGATL` |
| 类型 | [real] |
| 默认值 | 10 × outermost node in dielectric function \epsilon(\omega) |

## 官方文档

OMEGATL specifies the maximum frequency for the coarse part of the frequency grid.

---

For the frequency grid along the real and imaginary axis sophisticated schemes are used, which are based on simple model functions for the macroscopic dielectric function. The grid spacing is dense up to roughly 1.3*[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX) and becomes coarser for larger frequencies.
The default has been carefully tested, and it is recommended to leave it unmodified whenever possible.

### Related tags and articles

[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX),
[OMEGAMIN](https://vasp.at/wiki/OMEGAMIN),
[CSHIFT](https://vasp.at/wiki/CSHIFT),
[NOMEGA](https://vasp.at/wiki/NOMEGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22OMEGATL%22_incategory:%22Examples%22)

---

---

分类：ACFDT、GW、INCAR tag、Many-body perturbation theory
