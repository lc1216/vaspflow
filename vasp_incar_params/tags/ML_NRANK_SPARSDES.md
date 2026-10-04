# ML NRANK SPARSDES

> 来源：[VASP Wiki · ML NRANK SPARSDES](https://vasp.at/wiki/ML_NRANK_SPARSDES)

**说明**：This tag sets the number of highest eigenvalues to which the correlation is measured within the angular descriptor sparsification (within the machine learning force field method).

| 字段 | 值 |
| --- | --- |
| 标签 | `ML NRANK SPARSDES` |
| 类型 | [integer] |
| 默认值 | 5 |

## 官方文档

This tag sets the number of highest eigenvalues to which the correlation is measured within the angular descriptor sparsification (within the machine learning force field method).

> **Mind**: This tag is only available as of VASP 6.4.3.

---

This tag usually does not need to be changed by the user!

For details on the theory of angular descriptor sparsification see [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Sparsification_of_angular_descriptors).

For details on how to use the sparsification see the tag [ML_LSPARSDES](https://vasp.at/wiki/ML_LSPARSDES).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LSPARSDES](https://vasp.at/wiki/ML_LSPARSDES), [ML_RDES_SPARSDES](https://vasp.at/wiki/ML_RDES_SPARSDES), [ML_DESC_TYPE](https://vasp.at/wiki/ML_DESC_TYPE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_EPS_LOW%22_incategory:%22Examples%22)

---

分类：INCAR tag、Machine-learned force fields
