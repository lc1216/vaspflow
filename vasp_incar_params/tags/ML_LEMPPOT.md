# ML LEMPPOT

> 来源：[VASP Wiki · ML LEMPPOT](https://vasp.at/wiki/ML_LEMPPOT)

**说明**：Enables the use of auxiliary empirical potentials for thermodynamic integration using.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML LEMPPOT` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Enables the use of auxiliary empirical potentials for thermodynamic integration using [VCAIMAGES](https://vasp.at/wiki/VCAIMAGES).

---


- [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE)=.TRUE.

- [ML_RCOUPLE](https://vasp.at/wiki/ML_RCOUPLE)=0.0

ML_LEMPPOT=.TRUE. requires [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE)=.TRUE., so no other values for [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE) are permitted.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE), [ML_ICOUPLE](https://vasp.at/wiki/ML_ICOUPLE), [ML_RCOUPLE](https://vasp.at/wiki/ML_RCOUPLE), [ML_NATOM_COUPLED](https://vasp.at/wiki/ML_NATOM_COUPLED),
[ML_EMPPOT_RCUT](https://vasp.at/wiki/ML_EMPPOT_RCUT), [ML_SRPOT_B0](https://vasp.at/wiki/ML_SRPOT_B0), [ML_SRPOT_N0](https://vasp.at/wiki/ML_SRPOT_N0), [ML_SRPOT_S0](https://vasp.at/wiki/ML_SRPOT_S0),
[ML_MOPOT_NM](https://vasp.at/wiki/ML_MOPOT_NM), [ML_MOPOT_DM](https://vasp.at/wiki/ML_MOPOT_DM), [ML_MOPOT_RM](https://vasp.at/wiki/ML_MOPOT_RM),
[ML_MOPOT_RKM](https://vasp.at/wiki/ML_MOPOT_RKM), [ML_MOPOT_IJM](https://vasp.at/wiki/ML_MOPOT_IJM)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LCOUPLE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
