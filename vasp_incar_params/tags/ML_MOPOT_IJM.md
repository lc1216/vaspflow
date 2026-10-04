# ML MOPOT IJM

> 来源：[VASP Wiki · ML MOPOT IJM](https://vasp.at/wiki/ML_MOPOT_IJM)

**说明**：Specifies the list of Morse potential pairs used as auxiliary potentials in thermodynamic integration ().

| 字段 | 值 |
| --- | --- |
| 标签 | `ML MOPOT IJM` |
| 类型 | [integer array] |
| 默认值 | none |

## 官方文档

Specifies the list of Morse potential pairs used as auxiliary potentials in thermodynamic integration ([VCAIMAGES](https://vasp.at/wiki/VCAIMAGES)).

---

This parameter specifies the pairs for which the following Morse potential will be used

${
V(r) = D_e (1-e^{-\beta(r-r_{e})})^2 - 1.
 }$

The number of pairs must be equal to [ML_MOPOT_NM](https://vasp.at/wiki/ML_MOPOT_NM). Each pair is defined with the atom indices from the [POSCAR](https://vasp.at/wiki/POSCAR) file one after the other.

**Example**:

```
ML_MOPOT_NM = 3
```

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE), [ML_ICOUPLE](https://vasp.at/wiki/ML_ICOUPLE), [ML_RCOUPLE](https://vasp.at/wiki/ML_RCOUPLE), [ML_NATOM_COUPLED](https://vasp.at/wiki/ML_NATOM_COUPLED),
[ML_LEMPPOT](https://vasp.at/wiki/ML_LEMPPOT), [ML_EMPPOT_RCUT](https://vasp.at/wiki/ML_EMPPOT_RCUT), [ML_SRPOT_B0](https://vasp.at/wiki/ML_SRPOT_B0), [ML_SRPOT_N0](https://vasp.at/wiki/ML_SRPOT_N0),
[ML_SRPOT_S0](https://vasp.at/wiki/ML_SRPOT_S0), [ML_MOPOT_NM](https://vasp.at/wiki/ML_MOPOT_NM), [ML_MOPOT_DM](https://vasp.at/wiki/ML_MOPOT_DM),
[ML_MOPOT_RM](https://vasp.at/wiki/ML_MOPOT_RM), [ML_MOPOT_RKM](https://vasp.at/wiki/ML_MOPOT_RKM)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LCOUPLE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
