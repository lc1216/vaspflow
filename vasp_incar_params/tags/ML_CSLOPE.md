# ML CSLOPE

> 来源：[VASP Wiki · ML CSLOPE](https://vasp.at/wiki/ML_CSLOPE)

**说明**：Parameter used in the automatic determination of threshold for error estimation in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML CSLOPE` |
| 类型 | [real] |
| 默认值 | 0.2 |

## 官方文档

Parameter used in the automatic determination of threshold for error estimation in the machine learning force field method.

---

The usage of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field_calculations:_Basics#Threshold_for_error_of_forces).

The standard error of the history of maximum estimated errors of the forces ([ML_MHIS](https://vasp.at/wiki/ML_MHIS)) and it's slope must be below [ML_CSIG](https://vasp.at/wiki/ML_CSIG) and ML_CSLOPE so that an update of the threshold for the maximum estimated error of forces [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR) can take place.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA), [ML_CSIG](https://vasp.at/wiki/ML_CSIG), [ML_MHIS](https://vasp.at/wiki/ML_MHIS), [ML_CX](https://vasp.at/wiki/ML_CX)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_CSLOPE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
