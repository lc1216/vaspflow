# ML MCONF NEW

> 来源：[VASP Wiki · ML MCONF NEW](https://vasp.at/wiki/ML_MCONF_NEW)

**说明**：This tag sets the number of configurations that are stored temporarily as candidates for the training data in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML MCONF NEW` |
| 类型 | [integer] |
| 默认值 | 5 |

## 官方文档

This tag sets the number of configurations that are stored temporarily as candidates for the training data in the machine learning force field method.

---

> **Warning**: This value is close to optimal for on-the-fly learning, and should usually not be changed.

The use of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field_calculations:_Basics#Sampling_of_training_data_and_local_reference_configurations).
If force fields are reparameterized (`ML_MODE = select`), calculations are usually more efficient if this parameter is increased to values around 10-16 and setting `ML_CDOUB = 4`. This is particularly relevant if the ML_AB file is large.

### Related tags and articles

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_MCONF_NEW%22_incategory:%22Examples%22)

---

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MCONF](https://vasp.at/wiki/ML_MCONF), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR), [ML_CDOUB](https://vasp.at/wiki/ML_CDOUB)

---

分类：INCAR tag、Machine-learned force fields
