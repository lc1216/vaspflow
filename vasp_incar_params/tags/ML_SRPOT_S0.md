# ML SRPOT S0

> 来源：[VASP Wiki · ML SRPOT S0](https://vasp.at/wiki/ML_SRPOT_S0)

**说明**：Specifies the broadening of a soft repulsive exponential potential used as an auxiliary potential in thermodynamic integration ().

| 字段 | 值 |
| --- | --- |
| 标签 | `ML SRPOT S0` |
| 类型 | [real] |
| 默认值 | 2.0 |

## 官方文档

Specifies the broadening of a soft repulsive exponential potential used as an auxiliary potential in thermodynamic integration ([VCAIMAGES](https://vasp.at/wiki/VCAIMAGES)).

---

This parameters sets the broadening ${ \sigma }$ of the following repulsive exponential potential

${
V(r) = b e^{-(r/\sigma)^n}.
 }$

In most use cases a value between 1 and 2 is optimal.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE), [ML_ICOUPLE](https://vasp.at/wiki/ML_ICOUPLE), [ML_RCOUPLE](https://vasp.at/wiki/ML_RCOUPLE), [ML_NATOM_COUPLED](https://vasp.at/wiki/ML_NATOM_COUPLED),
[ML_LEMPPOT](https://vasp.at/wiki/ML_LEMPPOT), [ML_EMPPOT_RCUT](https://vasp.at/wiki/ML_EMPPOT_RCUT), [ML_SRPOT_B0](https://vasp.at/wiki/ML_SRPOT_B0), [ML_SRPOT_N0](https://vasp.at/wiki/ML_SRPOT_N0),
[ML_MOPOT_NM](https://vasp.at/wiki/ML_MOPOT_NM), [ML_MOPOT_DM](https://vasp.at/wiki/ML_MOPOT_DM), [ML_MOPOT_RM](https://vasp.at/wiki/ML_MOPOT_RM),
[ML_MOPOT_RKM](https://vasp.at/wiki/ML_MOPOT_RKM), [ML_MOPOT_IJM](https://vasp.at/wiki/ML_MOPOT_IJM)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LCOUPLE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
