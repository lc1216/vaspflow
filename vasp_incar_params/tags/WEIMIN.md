# WEIMIN

> 来源：[VASP Wiki · WEIMIN](https://vasp.at/wiki/WEIMIN)

**说明**：specifies the maximum weight for a band to be considered empty.

| 字段 | 值 |
| --- | --- |
| 标签 | `WEIMIN` |
| 类型 | [real] |
| 默认值 | 0.001 for IBRION ≥0 = 0 for IBRION =−1 |
| 默认值条件 | for ≥0 → 0 |

## 官方文档

WEIMIN specifies the maximum weight for a band to be considered empty.

---

The tags WEIMIN, [EBREAK](https://vasp.at/wiki/EBREAK), and [DEPER](https://vasp.at/wiki/DEPER) allow fine-tuning of the iterative matrix diagonalization and are best not changed. They are optimized for a large variety of systems, and changing one of the parameters usually decreases performance or can even screw up the iterative matrix diagonalization totally.
In general, these tags control when the optimization of a single band is stopped within the iterative matrix diagonalization schemes:

Within all implemented iterative schemes a distinction between empty and occupied bands is made to speed up calculations. Unoccupied bands are optimized only twice, whereas occupied bands are optimized up to four times till another break criterion is met. Eigenvalue/eigenvector pairs for which the partial occupancies are smaller than WEIMIN are treated as unoccupied states (and are thus only optimized twice).

### Related tags and articles

[EBREAK](https://vasp.at/wiki/EBREAK),
[DEPER](https://vasp.at/wiki/DEPER),
[IBRION](https://vasp.at/wiki/IBRION)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22WEIMIN%22_incategory:%22Examples%22)

---

分类：Electronic minimization、INCAR tag
