# ML CTIFOR

> 来源：[VASP Wiki · ML CTIFOR](https://vasp.at/wiki/ML_CTIFOR)

**说明**：This flag sets the threshold for the error estimation in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML CTIFOR` |
| 类型 | — |
| 默认值 | 0.002 if ML_CALGO = 0 = 0.02 if ML_CALGO = 1 |
| 默认值条件 | if 0 → 0.02 |

## 官方文档

This flag sets the threshold for the error estimation in the machine learning force field method.

---

The use of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field_calculations:_Basics#Sampling_of_training_data_and_local_reference_configurations). Generally, first principles calculations are only performed if the error estimate of one force exceeds the threshold.

The initial threshold is set to the value provided by the tag ML_CTIFOR (units of eV/Angstrom for [ML_CALGO](https://vasp.at/wiki/ML_CALGO)=0 and unitless for [ML_CALGO](https://vasp.at/wiki/ML_CALGO)=1).

For [ML_CALGO](https://vasp.at/wiki/ML_CALGO)=0, the threshold can be updated dynamically during ML. The details of the update are controlled by [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA). Typically, after extensive training, attainable values for ML_CTIFOR are 0.02 around 300-500 K, and 0.06 around 1000-2000 K, so temperature but also system dependent. The initial default 0.002 is only sensible, if ML_CTIFOR  is automatically updated ([ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA) = 1 or 2). If  [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA) = 0 is used, it is necessary to use significantly larger values around 0.02-0.06 for ML_CTIFOR.

For [ML_CALGO](https://vasp.at/wiki/ML_CALGO)=1, only a constant threshold during the calculation is available ([ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA)=0).

The related tag [ML_SCLC_CTIFOR](https://vasp.at/wiki/ML_SCLC_CTIFOR) determines how many local reference configurations are chosen from each first principles calculations.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_ICRITERIA](https://vasp.at/wiki/ML_ICRITERIA), [ML_CALGO](https://vasp.at/wiki/ML_CALGO), [ML_SCLC_CTIFOR](https://vasp.at/wiki/ML_SCLC_CTIFOR) , [ML_MHIS](https://vasp.at/wiki/ML_MHIS), [ML_CSIG](https://vasp.at/wiki/ML_CSIG), [ML_CSLOPE](https://vasp.at/wiki/ML_CSLOPE), [ML_CDOUB](https://vasp.at/wiki/ML_CDOUB), [ML_CX](https://vasp.at/wiki/ML_CX), [ML_NMDINT](https://vasp.at/wiki/ML_NMDINT), [ML_MCONF_NEW](https://vasp.at/wiki/ML_MCONF_NEW)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_CTIFOR%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
