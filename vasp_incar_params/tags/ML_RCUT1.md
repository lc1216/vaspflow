# ML RCUT1

> 来源：[VASP Wiki · ML RCUT1](https://vasp.at/wiki/ML_RCUT1)

**说明**：Sets the cutoff radius $R_\text{cut}$ for the radial descriptor $\rho^{(2)}_i(r)$ in $\AA$.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML RCUT1` |
| 类型 | [real] |
| 默认值 | 8.0 |

## 官方文档

Sets the cutoff radius ${ R_\text{cut} }$ for the radial descriptor ${ \rho^{(2)}_i(r) }$ in ${ \AA }$.

---

The radial descriptor for machine-learned force fields is constructed from

${
\rho_{i}^{(2)}\left(r\right) = \frac{1}{4\pi} \int \rho_{i}\left(r\hat{\mathbf{r}}\right) d\hat{\mathbf{r}}, \quad \text{where} \quad
\rho_{i}\left(\mathbf{r}\right) = \sum\limits_{j=1}^{N_{\mathrm{a}}} f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right)
 }$

and ${ g\left(\mathbf{r}\right) }$ is an approximation of the delta function. A basis set expansion of ${ \rho^{(2)}_i(r) }$ yields the expansion coefficients ${ c_{n00}^{i} }$, which are used in practice to describe the atomic environment; refer to the [theory of machine-learned force fields](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Descriptors) for details. The tag ML_RCUT1 sets the cutoff radius ${ R_\text{cut} }$ at which the cutoff function ${ f_{\mathrm{cut}}\left(r_{ij}\right) }$ decays to zero.

> **Mind**: The cutoff radius determines how many neighbor atoms ${ N_\mathrm{a} }$ are considered to describe each central atom's environment. Hence, important features may be missed if the cutoff radius is too small. On the other hand, a large cutoff radius increases the computational cost of the descriptor as the cutoff sphere contains more neighbor atoms. A good compromise is always system-dependent. Therefore, different values should be tested to achieve satisfying accuracy and speed.

The unit of the cut-off radius is ${ \AA }$.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_RCUT2](https://vasp.at/wiki/ML_RCUT2), [ML_W1](https://vasp.at/wiki/ML_W1), [ML_SION1](https://vasp.at/wiki/ML_SION1), [ML_SION2](https://vasp.at/wiki/ML_SION2), [ML_MRB1](https://vasp.at/wiki/ML_MRB1), [ML_MRB2](https://vasp.at/wiki/ML_MRB2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_RCUT1%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
