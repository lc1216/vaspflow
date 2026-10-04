# FBIAS R0

> 来源：[VASP Wiki · FBIAS R0](https://vasp.at/wiki/FBIAS_R0)

**说明**：Defines the half-step position for the bias potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `FBIAS R0` |
| 类型 | [real (array)] |
| 默认值 | — |

## 官方文档

Defines the half-step position for the bias potential.

---

FBIAS_R0 defines the half-step position (${ \xi_{0\mu} }$) for the Fermi-like step-shaped bias potential of the following form:

${
\tilde{V}(\xi_1,\dots,\xi_{M_4}) = \sum_{\mu=1}^{M_4}\frac{A_{\mu}}{1+\text{exp}\left [-D_{\mu}(\frac{\xi(q)}{\xi_{0\mu}} -1) \right ]}, \;
 }$

where the sum runs over all (${ M_4 }$) coordinates the potential acts upon, which are defined in the [ICONST](https://vasp.at/wiki/ICONST) file by setting the `status` to 4.
The units of ${ \xi_{0\mu} }$ correspond to units of the coordinate the potential acts upon (e.g., ${ {\AA} }$ for coordinates with `flag` R, ${ rad. }$ for coordinates with `flag` A, dimensionless for coordinates with `flag` W, etc...).
The number of items defined via FBIAS_R0 must be equal to ${ M_4 }$. Otherwise, the calculation terminates with an error message.

### Related tags and articles

[FBIAS_A](https://vasp.at/wiki/FBIAS_A),
[FBIAS_D](https://vasp.at/wiki/FBIAS_D),
[ICONST](https://vasp.at/wiki/ICONST)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
