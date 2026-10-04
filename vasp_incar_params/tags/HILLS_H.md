# HILLS H

> 来源：[VASP Wiki · HILLS H](https://vasp.at/wiki/HILLS_H)

**说明**：specifies the height of the Gaussian hill (in eV) used in metadynamics (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `HILLS H` |
| 类型 | [Real] |
| 默认值 | 10^{-3} |

## 官方文档

HILLS_H specifies the height of the Gaussian hill (in eV) used in metadynamics (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

In [metadynamics](https://vasp.at/wiki/Metadynamics) ([MDALGO](https://vasp.at/wiki/MDALGO)=11 | 21), the bias potential is given as

${
\tilde{V}(t,\xi) = h \sum_{i=1}^{\lfloor t/t_G \rfloor} \exp{\left\{ -\frac{|\xi^{(t)}-\xi^{(i \cdot t_G)}|^2}{2
w^2} \right\}}.
 }$

Thre parameters (HILLS_H, [HILLS_W](https://vasp.at/wiki/HILLS_W), and [HILLS_BIN](https://vasp.at/wiki/HILLS_BIN)) must be provided by the user.

The height of the Gaussian hills ${ h }$ (in eV) is set by HILLS_H.

### Related tags and articles

[Metadynamics](https://vasp.at/wiki/Category:Metadynamics),
[HILLS_W](https://vasp.at/wiki/HILLS_W),
[HILLS_BIN](https://vasp.at/wiki/HILLS_BIN),
[HILLSPOT](https://vasp.at/wiki/HILLSPOT),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HILLS_H%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
