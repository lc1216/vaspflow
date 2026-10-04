# ML LMAX2

> 来源：[VASP Wiki · ML LMAX2](https://vasp.at/wiki/ML_LMAX2)

**说明**：This tag specifies the maximum angular momentum quantum number $L_\max$ of spherical harmonics used to expand atomic distributions within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML LMAX2` |
| 类型 | [integer] |
| 默认值 | 3 for ML_LAFILT2 = .TRUE. = 6 else |
| 默认值条件 | for.TRUE. → 6 |

## 官方文档

This tag specifies the maximum angular momentum quantum number ${ L_\max }$ of spherical harmonics used to expand atomic distributions within the machine learning force field method.

---

To construct an atomic environment descriptor the atomic probability density

${
\rho_{i}\left(\mathbf{r}\right) = \sum\limits_{j=1}^{N_{\mathrm{a}}} f_{\mathrm{cut}}\left(r_{ij}\right) g\left(\mathbf{r}-\mathbf{r}_{ij}\right),
 }$

where ${ g\left(\mathbf{r}\right) }$ is an approximation of the delta function, is expanded in terms of radial basis functions ${ \chi_{nl}(r) }$ and spherical harmonics ${ Y_{lm}\left(\hat{\mathbf{r}}\right) }$ (see [this section](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Basis_set_expansion) for more details):

${
\rho_{i} \left( \mathbf{r} \right) = \sum\limits_{l=1}^{L_{\mathrm{max}}} \sum\limits_{m=-l}^{l} \sum\limits_{n=1}^{N^{l}_{ \mathrm{R}}} c_{nlm}^{i}\chi_{nl} \left( r \right) Y_{lm} \left( \hat{\mathbf{r}} \right),
 }$

The tag ML_LMAX2 specifies the maximum angular momentum quantum number ${ L_\max }$ of spherical harmonics used in this expansion.

> **Mind**: This tag is only relevant for the angular descriptor ${ \rho^{(3)}_i(r) }$. The corresponding number of expansion coefficients ${ p_{n\nu l}^{i} }$ scales linearly with ${ L_\max }$ (however the calculation of the spherical harmonics scales quadratically) and is also depending on ML_MRB2 and the number of elements present.


### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MRB1](https://vasp.at/wiki/ML_MRB1), [ML_MRB2](https://vasp.at/wiki/ML_MRB2), [ML_LAFILT2](https://vasp.at/wiki/ML_LAFILT2), [ML_IAFILT2](https://vasp.at/wiki/ML_IAFILT2), [ML_AFILT2](https://vasp.at/wiki/ML_AFILT2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LMAX2%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
