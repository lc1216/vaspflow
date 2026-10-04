# ML IALGO LINREG

> 来源：[VASP Wiki · ML IALGO LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)

**说明**：This tag determines the algorithm that is employed to solve the system of linear equations in the ridge regression method for machine learning.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML IALGO LINREG` |
| 类型 | [integer] |
| 默认值 | 4 if ML_MODE =refit = 1 otherwise |
| 默认值条件 | if refit → 1 |

## 官方文档

This tag determines the algorithm that is employed to solve the system of linear equations in the ridge regression method for machine learning.

---

In the ridge regression method for machine learning one needs to solve for the unknown weights ${ \mathbf{w} }$ minimizing

${
 || \mathbf{Y} - \mathbf{\Phi} \mathbf{w} || \rightarrow \mbox{min}.
 }$

For the theory of the available methods please see [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Regression).

The following options are available to solve for ${ \mathbf{w} }$:


- ML_IALGO_LINREG=2: QR factorization. Usable with [ML_MODE](https://vasp.at/wiki/ML_MODE) = *REFIT* and *REFITBAYESIAN*.

- ML_IALGO_LINREG=3: Singular value decomposition. Usable with [ML_MODE](https://vasp.at/wiki/ML_MODE) = *REFIT* and *REFITBAYESIAN*.

- ML_IALGO_LINREG=4: Singular value decomposition with Tikhonov regularization. The regularization can be controlled via [ML_SIGW0](https://vasp.at/wiki/ML_SIGW0). Usable with [ML_MODE](https://vasp.at/wiki/ML_MODE) = *REFIT* and *REFITBAYESIAN*.

For on the fly learning [ML_MODE](https://vasp.at/wiki/ML_MODE) = *TRAIN* and reselection of local reference configurations [ML_MODE](https://vasp.at/wiki/ML_MODE) = *SELECT*, it is strictly necessary to use Bayesian regression (ML_IALGO_LINREG=1), since uncertainty estimates are only available for Bayesian regression.

**Refitting**:
Although the above modes result in an [ML_FFN](https://vasp.at/wiki/ML_FFN) file that could be used for production runs, we strongly advise to refit the [ML_ABN](https://vasp.at/wiki/ML_ABN) files. For that copy the [ML_ABN](https://vasp.at/wiki/ML_ABN) file to the [ML_AB](https://vasp.at/wiki/ML_AB) file and use [ML_MODE](https://vasp.at/wiki/ML_MODE)= *REFIT* (if Bayesian error estimation is required during production runs [ML_MODE](https://vasp.at/wiki/ML_MODE)= *REFITBAYESIAN* is an option, but at the cost of significatnly slower calculation time). [ML_MODE](https://vasp.at/wiki/ML_MODE)= *REFIT* employs ML_IALGO_LINREG=4 by default.

For ML_IALGO_LINREG>1, ML_IALGO_LINREG=3 and 4 are the most tested approaches and we use ML_IALGO_LINREG=4 routinely before employing a machine learned force field. ML_IALGO_LINREG=4 gives more stable force fields and better fitting accuracy than ML_IALGO_LINREG=3, due to the regularization term employed (for details please see [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Solution_via_regularized_SVD)).

ML_IALGO_LINREG=4 dramatically improves the condition number of the fitting compared to ML_IALGO_LINREG=1 since it directly uses the design matrix. In contrast ML_IALGO_LINREG=1 requires to use the covariance matrix (square of the design matrix), which effectively doubles the condition number.
However, ML_IALGO_LINREG=4 needs significantly more memory than ML_IALGO_LINREG=1 (at least twice that much). Please always monitor the memory estimates in the [ML_LOGFILE](https://vasp.at/wiki/ML_LOGFILE)! It should be also noted that ML_IALGO_LINREG=4 is computationally somewhat more demanding than ML_IALGO_LINREG=1, but it typically requires between a few minutes and an hour. So usually the extra cost is negligible compared to the original training.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_W1](https://vasp.at/wiki/ML_W1), [ML_WTOTEN](https://vasp.at/wiki/ML_WTOTEN), [ML_WTIFOR](https://vasp.at/wiki/ML_WTIFOR), [ML_WTSIF](https://vasp.at/wiki/ML_WTSIF), [ML_SIGW0](https://vasp.at/wiki/ML_SIGW0)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_IALGO_LINREG%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
