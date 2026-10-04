# M CONSTR

> 来源：[VASP Wiki · M CONSTR](https://vasp.at/wiki/M_CONSTR)

**说明**：specifies the desired local magnetic moment (size and/or direction) for the constrained local moments approach.

| 字段 | 值 |
| --- | --- |
| 标签 | `M CONSTR` |
| 类型 | [real array] |
| 默认值 | 3*NIONS*0.0 |

## 官方文档

M_CONSTR specifies the desired local magnetic moment (size and/or direction) for the constrained local moments approach.

---

The M_CONSTR tag sets the desired size and/or direction of the integrated local magnetic moments in cartesian coordinates.

For each ion 3 coordinates must be specified, i.e., for a system of *N* ions

```
```

For [I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M)=1 the norm of this vector is meaningless since only the direction will be constrained. For [I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M)=2 both the norm as well as the direction of the moments specified by means of M_CONSTR are subject to constraints.

Setting

```
M_CONSTR=  ... 0 0 0 ...
```

for a certain ion is equivalent to imposing no constraints on the integrated local magnetic moment at this ionic site.

For an explanation of the constrained local moments approach see the description of the [I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M) tag.

### Related tags and articles

[I_CONSTRAINED_M](https://vasp.at/wiki/I_CONSTRAINED_M),
[LAMBDA](https://vasp.at/wiki/LAMBDA),
[RWIGS](https://vasp.at/wiki/RWIGS),
[LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22M_CONSTR%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Magnetism
