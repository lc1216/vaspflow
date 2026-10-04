# LTWO CENTRE

> 来源：[VASP Wiki · LTWO CENTRE](https://vasp.at/wiki/LTWO_CENTRE)

**说明**：calculates off-center Coulomb integrals.

| 字段 | 值 |
| --- | --- |
| 标签 | `LTWO CENTRE` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LTWO_CENTRE calculates off-center [Coulomb integrals](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism#Off-center_interactions).

---

When chosen, the system calculates two types of integrals:

- Bare integrals (stored in [VRijkl](https://vasp.at/wiki/VRijkl))

${
V_{ijkl}^{\sigma\sigma'} =  \int {\rm d}{\bf r}\int {\rm d}{\bf r}'
\frac{w_{i}^{*\sigma}({\bf r}) w_{j}^{\sigma}({\bf r}) w_{k}^{*\sigma'}({\bf r}'+{\bf R}) w_{l}^{\sigma'}({\bf r}'+{\bf R})}{|{\bf r}-{\bf r}'|}
 }$

- Effectively screened integrals (stored in [URijkl](https://vasp.at/wiki/URijkl))

${
U_{ijkl}^{\sigma\sigma'} =  \int {\rm d}{\bf r}\int {\rm d}{\bf r}'
w_{i}^{*\sigma}({\bf r}) w_{j}^{\sigma}({\bf r}) U({\bf r},{\bf r}',\omega)
w_{k}^{*\sigma'}({\bf r}'+{\bf R}) w_{l}^{\sigma'}({\bf r}'+{\bf R})
 }$

When chosen, cRPA matrix elements in [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) can be used with [py4vasp](https://vasp.at/py4vasp/latest/index.html) to analyze the spatial decay of the Coulomb interaction using the Ohno potential[[1]](https://vasp.at/wiki/#cite_note-kaltak:prb:2025-1)

${
U(R) = \frac{U(R=0)}{\sqrt{\frac{R}\delta + 1}}
 }$

```
import py4vasp as pv

calc = pv.Calculation.from_path(".")
calc.effective_coulomb.plot(selection="U V", radius=...)
```

The above plots the spatial decay of the Coulomb interaction and fits the Ohno potential to the off-center integrals. Using `radius=...` passes the radial grid directly from the VASP output.

> **Mind**: Available as of VASP 6.6.0

### Related tags and articles

[VRijkl](https://vasp.at/wiki/VRijkl),
[URijkl](https://vasp.at/wiki/URijkl),
[LDISENTANGLED](https://vasp.at/wiki/LDISENTANGLED),
[LWEIGHTED](https://vasp.at/wiki/LWEIGHTED),
[LSCRPA](https://vasp.at/wiki/LSCRPA),
[ALGO](https://vasp.at/wiki/ALGO)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LTWO_CENTRE%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-kaltak:prb:2025_1-0) [M. Kaltak, A. Hampel, M. Schlipf, I. R. Reddy, B. Kim and G. Kresse, Phys. Rev. B **112**, 245102 (2025).](https://doi.org/10.1103/m3gh-g6r6)

---

分类：Constrained-random-phase approximation、INCAR_tag
