# HILLS W

> 来源：[VASP Wiki · HILLS W](https://vasp.at/wiki/HILLS_W)

**说明**：specifies the width of the Gaussian hill (in units of the corresponding collective variable) used in metadynamics (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `HILLS W` |
| 类型 | [Real] |
| 默认值 | 10^{-3} |

## 官方文档

HILLS_W specifies the width of the Gaussian hill (in units of the corresponding collective variable) used in metadynamics (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

In [metadynamics](https://vasp.at/wiki/Metadynamics) ([MDALGO](https://vasp.at/wiki/MDALGO)=11 | 21), the bias potential is given as

${
\tilde{V}(t,\xi) = h \sum_{i=1}^{\lfloor t/t_G \rfloor} \exp{\left\{ -\frac{|\xi^{(t)}-\xi^{(i \cdot t_G)}|^2}{2
w^2} \right\}}.
 }$

Thre parameters ([HILLS_H](https://vasp.at/wiki/HILLS_H), HILLS_W, and [HILLS_BIN](https://vasp.at/wiki/HILLS_BIN)) must be provided by the user.

The width of the Gaussian hills  ${ w }$ (in units of the corresponding collective variable) is set by HILLS_W.

### Related tags and articles

[Metadynamics](https://vasp.at/wiki/Category:Metadynamics),
[HILLS_H](https://vasp.at/wiki/HILLS_H),
[HILLS_BIN](https://vasp.at/wiki/HILLS_BIN),
[HILLSPOT](https://vasp.at/wiki/HILLSPOT),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HILLS_W%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
