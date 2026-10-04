# ML SION1

> 来源：[VASP Wiki · ML SION1](https://vasp.at/wiki/ML_SION1)

**说明**：This tag specifies the width $\sigma_\text{atom}$ of the Gaussian functions used for broadening the atomic distributions of the radial descriptor $\rho^{(2)}_i(r)$ within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML SION1` |
| 类型 | [real] |
| 默认值 | 0.5 |

## 官方文档

This tag specifies the width ${ \sigma_\text{atom} }$ of the Gaussian functions used for broadening the atomic distributions of the radial descriptor ${ \rho^{(2)}_i(r) }$ within the machine learning force field method.

---

The radial descriptor is constructed from

${
\rho_{i}^{(2)}\left(r\right) = \frac{1}{4\pi} \int \rho_{i}\left(r\hat{\mathbf{r}}\right) d\hat{\mathbf{r}}, \quad \text{where} \quad
\rho_{i}\left(\mathbf{r}\right) = \sum\limits_{j=1}^{N_{\mathrm{a}}} f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right)
 }$

and ${ g\left(\mathbf{r}\right) }$ is the following approximation of the delta function:

${
g\left(\mathbf{r}\right)=\frac{1}{\sqrt{2\sigma_{\mathrm{atom}}\pi}}\mathrm{exp}\left(-\frac{|\mathbf{r}|^{2}}{2\sigma_{\mathrm{atom}}^{2}}\right).
 }$

The tag ML_SION1 sets the width ${ \sigma_\text{atom} }$ of the above Gaussian function (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Descriptors) for more details).


The unit of ML_SION1 is ${ \AA }$.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_SION2](https://vasp.at/wiki/ML_SION2), [ML_RCUT1](https://vasp.at/wiki/ML_RCUT1), [ML_RCUT2](https://vasp.at/wiki/ML_RCUT2), [ML_MRB1](https://vasp.at/wiki/ML_MRB1), [ML_MRB2](https://vasp.at/wiki/ML_MRB2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_SION1%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
