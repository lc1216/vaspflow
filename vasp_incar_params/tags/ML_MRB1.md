# ML MRB1

> 来源：[VASP Wiki · ML MRB1](https://vasp.at/wiki/ML_MRB1)

**说明**：This tag sets the number $N_\text{R}^0$ of radial basis functions used to expand the radial descriptor $\rho^{(2)}_i(r)$ within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML MRB1` |
| 类型 | [integer] |
| 默认值 | 12 |

## 官方文档

This tag sets the number ${ N_\text{R}^0 }$ of radial basis functions used to expand the radial descriptor ${ \rho^{(2)}_i(r) }$ within the machine learning force field method.

---

The radial descriptor is constructed from

${
\rho_{i}^{(2)}\left(r\right) = \frac{1}{4\pi} \int \rho_{i}\left(r\hat{\mathbf{r}}\right) d\hat{\mathbf{r}}, \quad \text{where} \quad
\rho_{i}\left(\mathbf{r}\right) = \sum\limits_{j=1}^{N_{\mathrm{a}}} f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right)
 }$

and ${ g\left(\mathbf{r}\right) }$ is an approximation of the delta function. In practice, the continuous function above is transformed into a discrete set of numbers by expanding it into a set of radial basis functions ${ \chi_{n0}(r) }$ (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Basis_set_expansion) for more details):

${
\rho_{i}^{(2)}\left(r\right) = \frac{1}{\sqrt{4\pi}} \sum\limits_{n=1}^{N^{0}_{\mathrm{R}}} c_{n00}^{i} \chi_{n0}\left(r\right).
 }$

The tag ML_MRB1 sets the number ${ N_\text{R}^0 }$ of radial basis functions to use in this expansion.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MRB2](https://vasp.at/wiki/ML_MRB2), [ML_W1](https://vasp.at/wiki/ML_W1), [ML_RCUT1](https://vasp.at/wiki/ML_RCUT1), [ML_SION1](https://vasp.at/wiki/ML_SION1)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_MRB1%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
