# ML WTIFOR

> 来源：[VASP Wiki · ML WTIFOR](https://vasp.at/wiki/ML_WTIFOR)

**说明**：This tag sets the weight for the scaling of the forces in the training data within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML WTIFOR` |
| 类型 | [real] |
| 默认值 | 0.05 if ML_IWEIGHT =1 = 1.0 otherwise |
| 默认值条件 | if 1 → 1.0 |

## 官方文档

This tag sets the weight for the scaling of the forces in the training data within the machine learning force field method.

---

[ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), [ML_WTOTEN](https://vasp.at/wiki/ML_WTOTEN), ML_WTIFOR, [ML_WTSIF](https://vasp.at/wiki/ML_WTSIF) form a group of tags which set the normalization and weighting of ab initio training data, i.e.  energies, forces and stresses of the training structures. The main control tag is [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), please also have a look at its detailed description. If [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT)=1 the weight has unit eV/Angstrom and is used to divide the data by it. For [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT)=2 and 3 the weights are unitless and multiplicative.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), [ML_WTOTEN](https://vasp.at/wiki/ML_WTOTEN), [ML_WTSIF](https://vasp.at/wiki/ML_WTSIF), [ML_IALGO_LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_WTIFOR%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
