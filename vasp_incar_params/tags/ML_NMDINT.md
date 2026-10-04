# ML NMDINT

> 来源：[VASP Wiki · ML NMDINT](https://vasp.at/wiki/ML_NMDINT)

**说明**：Tag to control the minimum interval to get training samples in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML NMDINT` |
| 类型 | [integer] |
| 默认值 | 1 for ML_MODE = SELECT = 10 else |
| 默认值条件 | for SELECT → 10 |

## 官方文档

Tag to control the minimum interval to get training samples in the machine learning force field method.

---

The usage of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Sampling_of_training_data_and_local_reference_configurations)

This tag defines a lower threshold for taking new configurations from the MD, so that as long as the upper threshold for the Bayesian error (e.g. [ML_CDOUB](https://vasp.at/wiki/ML_CDOUB) times [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR)) is not exceeded,  at least ML_NMDINT MD steps are preformed using the MLFF (i.e. no first principles calculation is performed). This avoids that many nearly identical structures are added.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MCONF_NEW](https://vasp.at/wiki/ML_MCONF_NEW), [ML_CDOUB](https://vasp.at/wiki/ML_CDOUB), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR), [ML_MHIS](https://vasp.at/wiki/ML_MHIS)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_NMDINT%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
