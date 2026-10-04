# MAXDIS

> 来源：[VASP Wiki · MAXDIS](https://vasp.at/wiki/MAXDIS)

**说明**：This tag sets the maximum distance that an atom is allowed to travel (in Angstrom) between two ab-initio steps before the charge density is reset to atomic an atomic charge density.

| 字段 | 值 |
| --- | --- |
| 标签 | `MAXDIS` |
| 类型 | [real] |
| 默认值 | 0.0 (switched off) |

## 官方文档

This tag sets the maximum distance that an atom is allowed to travel (in Angstrom) between two ab-initio steps before the charge density is reset to atomic an atomic charge density.

---


MAXDIS is particularly important in [on-the-fly machine learning force field](https://vasp.at/wiki/Category:Machine-learned_force_fields) ([ML_MODE](https://vasp.at/wiki/ML_MODE)=train) calculations, where many machine-learning-driven ionic steps are executed between successive ab initio evaluations. This allows atoms to travel a considerable distance between two DFT calculations, making the charge density from the previous ab initio step a poor initial guess for the next one — potentially causing slow or problematic electronic convergence.

### Related tags and articles

[IWAVPR](https://vasp.at/wiki/IWAVPR), [IBRION](https://vasp.at/wiki/IBRION), [POTIM](https://vasp.at/wiki/POTIM), [ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE)

---

分类：INCAR tag
