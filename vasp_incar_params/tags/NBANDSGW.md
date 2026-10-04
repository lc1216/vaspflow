# NBANDSGW

> 来源：[VASP Wiki · NBANDSGW](https://vasp.at/wiki/NBANDSGW)

**说明**：The flag determines how many QP energies are calculated and updated in GW type calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBANDSGW` |
| 类型 | [integer] |
| 默认值 | twice the number of occupied states |

## 官方文档

The flag determines how many QP energies are calculated and updated in GW type calculations.

---

This value usually needs to be increased somewhat for partially or fully self-consistent calculations. Very accurate results
are only obtained when NBANDSGW approaches [NBANDS](https://vasp.at/wiki/NBANDS), although this  dramatically increases the computational requirements.

### Related tags and articles

[NBANDS](https://vasp.at/wiki/NBANDS)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NBANDSGW%22_incategory:%22Examples%22)

---

---

分类：GW、INCAR tag、Many-body perturbation theory
