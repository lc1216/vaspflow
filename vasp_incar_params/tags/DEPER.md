# DEPER

> 来源：[VASP Wiki · DEPER](https://vasp.at/wiki/DEPER)

**说明**：specifies a relative stopping criterion for the optimization of an eigenvalue.

| 字段 | 值 |
| --- | --- |
| 标签 | `DEPER` |
| 类型 | [real] |
| 默认值 | 0.3 |

## 官方文档

DEPER specifies a relative stopping criterion for the optimization of an eigenvalue.

---

The tags DEPER, [WEIMIN](https://vasp.at/wiki/WEIMIN), and [EBREAK](https://vasp.at/wiki/EBREAK) allow fine tuning of the iterative matrix diagonalization, and are best not changed. They are optimized for a large variety of systems, and changing one of the parameters usually decreases performance or can even screw up the iterative matrix diagonalization totally.
In general, these tags control when the optimization of a single band is stopped within the iterative matrix diagonalization schemes:

DEPER specifies a relative break-criterion: the optimization of a band is stopped after the energy change becomes smaller than DEPER multiplied with the energy change in the first iterative optimization step. The maximum number of optimization steps is always 4.

### Related tags and articles

[WEIMIN](https://vasp.at/wiki/WEIMIN),
[EBREAK](https://vasp.at/wiki/EBREAK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22DEPER%22_incategory:%22Examples%22)

---

分类：Electronic minimization、INCAR tag
