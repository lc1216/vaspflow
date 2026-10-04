# ML SION2

> 来源：[VASP Wiki · ML SION2](https://vasp.at/wiki/ML_SION2)

**说明**：This tag specifies the width $\sigma_\text{atom}$ of the Gaussian functions used for broadening the atomic distributions of the angular descriptor $\rho^{(3)}_i(r)$ within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML SION2` |
| 类型 | [real] |
| 默认值 | ML_SION1 |

## 官方文档

This tag specifies the width ${ \sigma_\text{atom} }$ of the Gaussian functions used for broadening the atomic distributions of the angular descriptor ${ \rho^{(3)}_i(r) }$ within the machine learning force field method.

---

The angular descriptor is constructed from

${
\rho_{i}^{(3)}\left(r,s,\theta\right) = \iint d\hat{\mathbf{r}} d\hat{\mathbf{s}}  \delta\left(\hat{\mathbf{r}}\cdot\hat{\mathbf{s}} - \mathrm{cos}\theta\right) \sum\limits_{j=1}^{N_{a}} \sum\limits_{k \ne j}^{N_{a}} \rho_{ik} \left(r\hat{\mathbf{r}}\right) \rho_{ij} \left(s\hat{\mathbf{s}}\right), \quad \text{where} \quad
\rho_{ij}\left(\mathbf{r}\right) = f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right)
 }$

and ${ g\left(\mathbf{r}\right) }$ is the following approximation of the delta function:

${
g\left(\mathbf{r}\right)=\frac{1}{\sqrt{2\sigma_{\mathrm{atom}}\pi}}\mathrm{exp}\left(-\frac{|\mathbf{r}|^{2}}{2\sigma_{\mathrm{atom}}^{2}}\right).
 }$

The tag ML_SION2 sets the width ${ \sigma_\text{atom} }$ of the above Gaussian function (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Descriptors) for more details).

> **Tip**: Our test calculations indicate that ML_SION1 = ML_SION2 results in an optimal training performance. Furthermore, a value of 0.5 was found to be a good default value for both. However, the best choice is system-dependent, careful testing may improve machine learning results.

The unit of ML_SION2 is ${ \AA }$.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_SION1](https://vasp.at/wiki/ML_SION1), [ML_RCUT1](https://vasp.at/wiki/ML_RCUT1), [ML_RCUT2](https://vasp.at/wiki/ML_RCUT2), [ML_MRB1](https://vasp.at/wiki/ML_MRB1), [ML_MRB2](https://vasp.at/wiki/ML_MRB2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_SION2%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
