# ML WTSIF

> 来源：[VASP Wiki · ML WTSIF](https://vasp.at/wiki/ML_WTSIF)

**说明**：This tag sets the weight for the scaling of the stress in the training data within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML WTSIF` |
| 类型 | [real] |
| 默认值 | 5.0 if ML_IWEIGHT =1 = 1.0 otherwise |
| 默认值条件 | if 1 → 1.0 |

## 官方文档

This tag sets the weight for the scaling of the stress in the training data within the machine learning force field method.

---

[ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), [ML_WTOTEN](https://vasp.at/wiki/ML_WTOTEN), [ML_WTIFOR](https://vasp.at/wiki/ML_WTIFOR), ML_WTSIF form a group of tags which set the normalization and weighting of ab initio training data, i.e.  energies, forces and stresses of the training structures. The main control tag is [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), please also have a look at its detailed description. If [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT)=1 the weight has unit kBar and is used to divide the data by it. For [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT)=2 and 3 the weights are unitless and multiplicative.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_IWEIGHT](https://vasp.at/wiki/ML_IWEIGHT), [ML_WTIFOR](https://vasp.at/wiki/ML_WTIFOR), [ML_WTOTEN](https://vasp.at/wiki/ML_WTOTEN), [ML_IALGO_LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_WTSIF%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
