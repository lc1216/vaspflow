# OFIELD A

> 来源：[VASP Wiki · OFIELD A](https://vasp.at/wiki/OFIELD_A)

**说明**：The tag sets the desired order parameter $Q_6$ in the Interface pinning method.

| 字段 | 值 |
| --- | --- |
| 标签 | `OFIELD A` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

The tag OFIELD_A sets the desired order parameter ${ Q_6 }$ in the [Interface pinning](https://vasp.at/wiki/Category:Interface_pinning) method.

---

The bias potential in the [Interface pinning](https://vasp.at/wiki/Category:Interface_pinning) method is written as

${ U_\text{bias}(\mathbf{R}) = \frac\kappa2 \left(Q_6(\mathbf{R}) - A\right)^2  }$.

The tag OFIELD_A sets the desired value of the order parameter ${ A }$.

### Related tags and articles

[Interface pinning](https://vasp.at/wiki/Category:Interface_pinning), [OFIELD_Q6_NEAR](https://vasp.at/wiki/OFIELD_Q6_NEAR), [OFIELD_Q6_FAR](https://vasp.at/wiki/OFIELD_Q6_FAR), [OFIELD_KAPPA](https://vasp.at/wiki/OFIELD_KAPPA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22OFIELD_A%22_incategory:%22Examples%22)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag
