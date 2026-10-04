# OFIELD KAPPA

> 来源：[VASP Wiki · OFIELD KAPPA](https://vasp.at/wiki/OFIELD_KAPPA)

**说明**：The tag sets the strength of the bias potential in the Interface pinning method.

| 字段 | 值 |
| --- | --- |
| 标签 | `OFIELD KAPPA` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

The tag OFIELD_KAPPA sets the strength of the bias potential in the [Interface pinning](https://vasp.at/wiki/Category:Interface_pinning) method.

---

The bias potential in the [Interface pinning](https://vasp.at/wiki/Category:Interface_pinning) method is written as

${ U_\text{bias}(\mathbf{R}) = \frac\kappa2 \left(Q_6(\mathbf{R}) - A\right)^2  }$.

The tag OFIELD_KAPPA method sets the strength of the bias potential ${ \kappa }$. The unit of ${ \kappa }$ is ${ \textrm{eV}/(\textrm{unit} \,\, \textrm{ of }\,\, Q)^2 }$.

### Related tags and articles

[Interface pinning](https://vasp.at/wiki/Category:Interface_pinning), [OFIELD_Q6_NEAR](https://vasp.at/wiki/OFIELD_Q6_NEAR), [OFIELD_Q6_FAR](https://vasp.at/wiki/OFIELD_Q6_FAR), [OFIELD_A](https://vasp.at/wiki/OFIELD_A)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22OFIELD_KAPPA%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
