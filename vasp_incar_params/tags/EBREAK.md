# EBREAK

> 来源：[VASP Wiki · EBREAK](https://vasp.at/wiki/EBREAK)

**说明**：specifies an absolute stopping criterion for the optimization of an eigenvalue.

| 字段 | 值 |
| --- | --- |
| 标签 | `EBREAK` |
| 类型 | [real] |
| 默认值 | EDIFF / NBANDS /4 |

## 官方文档

EBREAK specifies an absolute stopping criterion for the optimization of an eigenvalue.

---

The tags EBREAK, [DEPER](https://vasp.at/wiki/DEPER), and [WEIMIN](https://vasp.at/wiki/WEIMIN) allow fine tuning of the iterative matrix diagonalization, and are best not changed. They are optimized for a large variety of systems, and changing one of the parameters usually decreases performance or can even screw up the iterative matrix diagonalization totally.
In general, these tags control when the optimization of a single band is stopped within the iterative matrix diagonalization schemes:

EBREAK determines whether a band is fully converged or not. Optimization of an eigenvalue/eigenvectors pair is stopped if the change in the eigenenergy is smaller than EBREAK.

### Related tags and articles

[WEIMIN](https://vasp.at/wiki/WEIMIN),
[DEPER](https://vasp.at/wiki/DEPER)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22EBREAK%22_incategory:%22Examples%22)

---

---

分类：Electronic minimization、INCAR tag
