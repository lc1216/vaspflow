# ML CX

> 来源：[VASP Wiki · ML CX](https://vasp.at/wiki/ML_CX)

**说明**：The parameter determines to which value the threshold () is updated within the machine learning force field methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML CX` |
| 类型 | [real] |
| 默认值 | 0.0 |

## 官方文档

The parameter determines to which value the threshold  ([ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR)) is updated within the machine learning force field methods.

---

The use of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field_calculations:_Basics#Threshold_for_error_of_forces).

If [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)>0, [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR) is set to the average of the errors of the forces stored in a history. Note that [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=1 and [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=2, average over different data. In the first case the average is performed over errors after updates of the force fields, and in the second case over all recent error estimates (see [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)). In both cases, if [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR) is updated, it is set to

[ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR) = (average of the stored errors in the history) *(1.0 + ML_CX).


The number of entries in the history are controlled by  [ML_MHIS](https://vasp.at/wiki/ML_MHIS) for [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=1, and it is currently fixed to 400 for [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=2 (in future releases 50 x [ML_MHIS](https://vasp.at/wiki/ML_MHIS)).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR), [ML_MHIS](https://vasp.at/wiki/ML_MHIS), [ML_CSIG](https://vasp.at/wiki/ML_CSIG), [ML_CSLOPE](https://vasp.at/wiki/ML_CSLOPE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LCRITERIA%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
