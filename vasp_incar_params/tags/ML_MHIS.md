# ML MHIS

> 来源：[VASP Wiki · ML MHIS](https://vasp.at/wiki/ML_MHIS)

**说明**：This tag sets the number of estimated errors stored in memory to determine the threshold for error estimation in the machine learning force field method for 1. For 2, the history length is 50 x (or hard coded to 400).

| 字段 | 值 |
| --- | --- |
| 标签 | `ML MHIS` |
| 类型 | [integer] |
| 默认值 | 10 |

## 官方文档

This tag sets the number of estimated errors stored in memory to determine the threshold for error estimation in the machine learning force field method for [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=1. For [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=2, the history length is 50 x ML_MHIS (or hard coded to 400).

---

The use of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Threshold_for_error_of_forces).

[ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=1: The ML code stores ML_MHIS errors from previous training steps: immediately after a re-training of the ML-FF, the estimated errors of the forces are reevaluated for the current structure (that was also just added as training structure). The average  and the maximum error of the forces is stored in the history. After  ML_MHIS updates of the force field, the threshold   [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR) is updated the first time and is then updated after every further update of the ML-FF. We recommend to read the section [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA) for further details.

[ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=2: Averaging is performed over 50 x ML_MHIS error predictions. Every MD step is considered in the averaging (as opposed to above, where only structures after re-training are considered).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR), [ML_CX](https://vasp.at/wiki/ML_CX), [ML_CSLOPE](https://vasp.at/wiki/ML_CSLOPE), [ML_CSIG](https://vasp.at/wiki/ML_CSIG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_MHIS%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
