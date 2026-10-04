# ML RCUT2

> 来源：[VASP Wiki · ML RCUT2](https://vasp.at/wiki/ML_RCUT2)

**说明**：This flag sets the cutoff radius $R_\text{cut}$ for the angular descriptor $\rho^{(3)}_i(r)$ in the machine learning force field method. The unit of the cut-off radius is $\AA$.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML RCUT2` |
| 类型 | [real] |
| 默认值 | 5.0 |

## 官方文档

This flag sets the cutoff radius ${ R_\text{cut} }$ for the angular descriptor ${ \rho^{(3)}_i(r) }$ in the machine learning force field method. The unit of the cut-off radius is ${ \AA }$.

---

The angular descriptor is constructed from

${
\rho_{i}^{(3)}\left(r,s,\theta\right) = \iint d\hat{\mathbf{r}} d\hat{\mathbf{s}}  \delta\left(\hat{\mathbf{r}}\cdot\hat{\mathbf{s}} - \mathrm{cos}\theta\right) \sum\limits_{j=1}^{N_{a}} \sum\limits_{k \ne j}^{N_{a}} \rho_{ik} \left(r\hat{\mathbf{r}}\right) \rho_{ij} \left(s\hat{\mathbf{s}}\right), \quad \text{where} \quad
\rho_{ij}\left(\mathbf{r}\right) = f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right)
 }$

and ${ g\left(\mathbf{r}\right) }$ is an approximation of the delta function. A basis set expansion of ${ \rho^{(3)}_i(r) }$ yields the expansion coefficients ${ p_{n\nu l}^{i} }$ which are used in practice to describe the atomic environment (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Descriptors) for details). The tag ML_RCUT2 sets the cutoff radius ${ R_\text{cut} }$ at which the cutoff function ${ f_{\mathrm{cut}}\left(r_{ij}\right) }$ decays to zero.

> **Mind**: The cutoff radius determines how many neighbor atoms ${ N_\mathrm{a} }$ are taken into account to describe each central atom's environment. Hence, important features may be missed if the cutoff radius is set to a too small value. On the other hand, a large cutoff radius increases the computational cost as the cutoff sphere contains more neighbor atoms. A larger cutoff can also significantly degrade the learning efficiency. A good compromise is system-dependent, therefore different values should be tested to achieve satisfactory accuracy and speed.

For materials containing only H, B, C, O, N, and F (i.e. organic molecules, polymers), the learning efficiency might increase when ML_RCUT2 is set to values around 4  ${ \AA }$ (that is, less training data are required to achieve a specific accuracy), wheres for materials with very long bonds, a larger value around 6  ${ \AA }$ can improve the accuracy,

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_RCUT1](https://vasp.at/wiki/ML_RCUT1), [ML_W1](https://vasp.at/wiki/ML_W1), [ML_SION1](https://vasp.at/wiki/ML_SION1), [ML_SION2](https://vasp.at/wiki/ML_SION2), [ML_MRB1](https://vasp.at/wiki/ML_MRB1), [ML_MRB2](https://vasp.at/wiki/ML_MRB2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_RCUT1%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
