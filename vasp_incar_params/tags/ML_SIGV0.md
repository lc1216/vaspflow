# ML SIGV0

> 来源：[VASP Wiki · ML SIGV0](https://vasp.at/wiki/ML_SIGV0)

**说明**：This flag sets the noise parameter $s_{\mathrm{v}}$ (see here for definition) for the fitting in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML SIGV0` |
| 类型 | [real] |
| 默认值 | 1.0 |

## 官方文档

This flag sets the noise parameter ${ s_{\mathrm{v}} }$ (see [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Bayesian_linear_regression) for definition) for the fitting in the machine learning force field method.

---

If the regularization needs to be controlled manually, like e.g. in the fitting via singular value decomposition ([ML_MODE](https://vasp.at/wiki/ML_MODE)=*REFIT* or [ML_IALGO_LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)=4), the best is to keep this parameter constant at 1 and control the regularization via the precision parameter ${ s_{\mathrm{w}} }$ (see [ML_SIGW0](https://vasp.at/wiki/ML_SIGW0)).

For the theory of this regularization parameter see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Regression).

### Related tags and sections

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_IREG](https://vasp.at/wiki/ML_IREG), [ML_SIGW0](https://vasp.at/wiki/ML_SIGW0), [ML_IALGO_LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_SIGV0%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
