# ML CDOUB

> 来源：[VASP Wiki · ML CDOUB](https://vasp.at/wiki/ML_CDOUB)

**说明**：This tag controls the criterion for "enforced" DFT calculations within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML CDOUB` |
| 类型 | [real] |
| 默认值 | 4.0 for ML_MODE = select = 2.0 else |
| 默认值条件 | for → 2.0 |

## 官方文档

This tag controls the criterion for "enforced" DFT calculations within the machine learning force field method.

---

The usage of this tag in combination with the learning algorithms is described here: [here](https://vasp.at/wiki/Machine_learning_force_field_calculations:_Basics#Sampling_of_training_data_and_local_reference_configurations).

If at any time, the estimated force errors are ML_CDOUB times larger than the Bayesian threshold (i.e. "critically" high), a first principles calculation is performed and a new force field is immediately generated (even if the counter for sampling is below the minimum amount of sampled structures [ML_NMDINT](https://vasp.at/wiki/ML_NMDINT)).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MCONF_NEW](https://vasp.at/wiki/ML_MCONF_NEW), [ML_CTIFOR](https://vasp.at/wiki/ML_CTIFOR), [ML_NMDINT](https://vasp.at/wiki/ML_NMDINT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_CDOUB%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
