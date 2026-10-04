# ML IREG

> 来源：[VASP Wiki · ML IREG](https://vasp.at/wiki/ML_IREG)

**说明**：This tag specifies whether the regularization parameters are kept constant or not in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML IREG` |
| 类型 | [integer] |
| 默认值 | 2 |

## 官方文档

This tag specifies whether the regularization parameters are kept constant or not in the machine learning force field method.

---

The following cases are possible for this tag:


- ML_IREG=2: The parameters are optimized (default).

For the optimization of the noise parameter ${ \sigma_{\mathrm{v}}^{2} }$ see [this section](https://vasp.at/wiki/Machine_learning_force_fields:_Theory#Bayesian_error_estimation).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_SIGV0](https://vasp.at/wiki/ML_SIGV0), [ML_SIGW0](https://vasp.at/wiki/ML_SIGW0)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_IREG%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
