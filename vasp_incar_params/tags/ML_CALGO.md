# ML CALGO

> 来源：[VASP Wiki · ML CALGO](https://vasp.at/wiki/ML_CALGO)

**说明**：Chooses error estimation type for on-the-fly training or reselection of local referenc configurations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML CALGO` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

Chooses error estimation type for on-the-fly training or reselection of local referenc configurations.

---

This tag chooes which algorithm is employed for the error estimation in [ML_MODE](https://vasp.at/wiki/ML_MODE)=*TRAIN* or *SELECT*. The following two choices are available:


- ML_CALGO=1: Spilling factor. Constant threhold.

In both modes an ab-initio calculation is carried out if the value of the error estimate is above a threshold specified by [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR). In both algorithms the estimators have different units, values and hence defaults for this threshold.
In contrast to the Bayesian error estimation which can be run in many different modes for the threhold update (see [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)), the spilling factor can only be used with a constant threshold ([ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=0).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR)

---

---

分类：INCAR tag、Machine-learned force fields
