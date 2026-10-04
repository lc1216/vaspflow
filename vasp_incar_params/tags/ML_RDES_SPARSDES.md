# ML RDES SPARSDES

> 来源：[VASP Wiki · ML RDES SPARSDES](https://vasp.at/wiki/ML_RDES_SPARSDES)

**说明**：Sets the ratio of descriptors kept during angular-descriptor sparsification.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML RDES SPARSDES` |
| 类型 | [real] |
| 默认值 | 0.5 |

## 官方文档

Sets the ratio of descriptors kept during angular-descriptor sparsification.

> **Mind**: This tag is only available as of VASP 6.4.3.

---

During [angular-descriptor sparsification](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Sparsification_of_angular_descriptors) ([ML_LSPARSDES](https://vasp.at/wiki/ML_LSPARSDES)=T), insignificant angular descriptors are removed based on a leverage scoring. The percentage of angular descriptors that are kept is determined by the value of ML_RDES_SPARSDES, which must be chosen between ${ 0 < r \leq 1 }$. In practice, we recommend scanning a range between 0.1 to 0.9. Removing angular descriptors increases the performance of a force field, but it decreases accuracy at the same time. One method of finding the optimal tradeoff between accuracy and performance is to do a Pareto front with run time on the x-axis and accuracy on the y-axis.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LSPARSDES](https://vasp.at/wiki/ML_LSPARSDES), [ML_NRANK_SPARSDES](https://vasp.at/wiki/ML_NRANK_SPARSDES), [ML_DESC_TYPE](https://vasp.at/wiki/ML_DESC_TYPE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_EPS_LOW%22_incategory:%22Examples%22)

---

分类：INCAR tag、Machine-learned force fields
