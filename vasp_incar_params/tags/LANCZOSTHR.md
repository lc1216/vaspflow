# LANCZOSTHR

> 来源：[VASP Wiki · LANCZOSTHR](https://vasp.at/wiki/LANCZOSTHR)

**说明**：is used by the BSE Lanczos algorithm to stop the iterative procedure, once the dielectric function has reached numerical convergence.

| 字段 | 值 |
| --- | --- |
| 标签 | `LANCZOSTHR` |
| 类型 | [real] |
| 默认值 | 10^{-3} |

## 官方文档

LANCZOSTHR is used by the BSE Lanczos algorithm to stop the iterative procedure, once the dielectric function has reached numerical convergence.

---

The difference between the dielectric function at two consecutive iterations, ${ i }$ and ${ i+1 }$, is computed as root-mean-square over the frequency grid

${
\mathrm{RMS}[\epsilon] = \sqrt{\sum_{j=1}^N\frac{1}{N}\left[\epsilon_{i}(\omega_j)-\epsilon_{i+1}(\omega_j)\right]^2}
 }$

and once ${ \mathrm{RMS}[\epsilon]<= }$LANCZOSTHR the iterative algorithm stops.

### Related tag and articles

[BSE](https://vasp.at/wiki/BSE),
[BSE calculations](https://vasp.at/wiki/BSE_calculations),
[Bethe-Salpeter equations](https://vasp.at/wiki/Bethe-Salpeter_equations)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
