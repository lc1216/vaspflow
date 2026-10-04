# HILLS BIN

> 来源：[VASP Wiki · HILLS BIN](https://vasp.at/wiki/HILLS_BIN)

**说明**：sets the number of steps after which the bias potential is updated in a metadynamics run (in case VASP was compiled with -Dtbdyn).

| 字段 | 值 |
| --- | --- |
| 标签 | `HILLS BIN` |
| 类型 | [Integer] |
| 默认值 | NSW |

## 官方文档

HILLS_BIN sets the number of steps after which the bias potential is updated in a metadynamics run (in case VASP was compiled with [-Dtbdyn](https://vasp.at/wiki/Precompiler_flags)).

---

In [metadynamics](https://vasp.at/wiki/Metadynamics) ([MDALGO](https://vasp.at/wiki/MDALGO)=11 | 21), the bias potential is given as

${
\tilde{V}(t,\xi) = h \sum_{i=1}^{\lfloor t/t_G \rfloor} \exp{\left\{ -\frac{|\xi^{(t)}-\xi^{(i \cdot t_G)}|^2}{2
w^2} \right\}}.
 }$

Three parameters ([HILLS_H](https://vasp.at/wiki/HILLS_H), [HILLS_W](https://vasp.at/wiki/HILLS_W), and HILLS_BIN) must be provided by the user.

The number of steps after which the bias potential is updated is set by HILLS_BIN.

### Related tags and articles

[Metadynamics](https://vasp.at/wiki/Category:Metadynamics),
[HILLS_H](https://vasp.at/wiki/HILLS_H),
[HILLS_W](https://vasp.at/wiki/HILLS_W),
[HILLSPOT](https://vasp.at/wiki/HILLSPOT),
[MDALGO](https://vasp.at/wiki/MDALGO)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22HILLS_BIN%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
