# FBIAS D

> 来源：[VASP Wiki · FBIAS D](https://vasp.at/wiki/FBIAS_D)

**说明**：Sets the slope of the bias potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `FBIAS D` |
| 类型 | [real (array)] |
| 默认值 | — |

## 官方文档

Sets the slope of the bias potential.

---

FBIAS_D defines the parameter ${ D_{\mu} }$, which controls the slope of the central part of the Fermi-like step-shaped bias potential of the following form:

${
\tilde{V}(\xi_1,\dots,\xi_{M_4}) = \sum_{\mu=1}^{M_4}\frac{A_{\mu}}{1+\text{exp}\left [-D_{\mu}(\frac{\xi(q)}{\xi_{0\mu}} -1) \right ]}, \;
 }$

where the sum runs over all (${ M_4 }$) coordinates the potential acts upon, which are defined in the [ICONST](https://vasp.at/wiki/ICONST)-file by setting the `status` to 4.
The parameters ${ D_{\mu} }$ are dimensionless.
The number of items defined via FBIAS_D must equal to ${ M_4 }$, otherwise the calculation terminates with an error message.

### Related tags and articles

[FBIAS_R0](https://vasp.at/wiki/FBIAS_R0),
[FBIAS_A](https://vasp.at/wiki/FBIAS_A),
[ICONST](https://vasp.at/wiki/ICONST),
[Biased molecular dynamics](https://vasp.at/wiki/Biased_molecular_dynamics)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
