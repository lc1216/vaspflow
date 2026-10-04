# ML IAFILT2

> 来源：[VASP Wiki · ML IAFILT2](https://vasp.at/wiki/ML_IAFILT2)

**说明**：This tag specifies the type of angular filtering used in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML IAFILT2` |
| 类型 | [integer] |
| 默认值 | 2 |

## 官方文档

This tag specifies the type of angular filtering used in the machine learning force field method.

---

[*](https://vasp.at/wiki/File:Angular_filtering_MLFF_cropped.png)Fig. 1: Square of filtering function.

This tag is only used if [ML_LAFILT2](https://vasp.at/wiki/ML_LAFILT2)=.TRUE.* is set.

Following cases are possible for the angular filtering function ${ \eta }$ (see also [here](https://vasp.at/wiki/On-the-fly_machine_learning_force_field_generation_using_Bayesian_linear_regression#Basis_set_expansion)):


- ML_IAFILT2=2: The angular filtering function[[1]](https://vasp.at/wiki/#cite_note-boyd:book:2000-1) is described as ${ \eta_{l,a_{\mathrm{FILT}}}=\frac{1}{1+a_{\mathrm{FILT}} [l (l+1)]^{2}}  }$. Using this function the parameter ${ a_{\mathrm{FILT}} }$ has to be defined too. It is set in the [INCAR](https://vasp.at/wiki/INCAR) file by setting [ML_AFILT2](https://vasp.at/wiki/ML_AFILT2). This option is the default.

In the case of the angular descriptor two radial basis functions are multiplied by each other (see [here](https://vasp.at/wiki/On-the-fly_machine_learning_force_field_generation_using_Bayesian_linear_regression#Basis_set_expansion)). Both basis functions use the same filtering function and hence the filtering is done by the square of the filtering function. This is plotted in Fig. 1 for the two different functions used for ML_IAFILT2=1 and 2 (labeled as TYPE1 and TYPE2, respectively). In the case of ML_IAFILT2=2 it can be seen that for the filtering parameter [ML_AFILT2](https://vasp.at/wiki/ML_AFILT2)=0.002 and ${ l }$=5 the function has only a contribution of 0.15. Using this filtering parameter the maximum cut-off for the angular quantum number can be reduced to [ML_LMAX2](https://vasp.at/wiki/ML_LMAX2)=4.

### References

- [↑](https://vasp.at/wiki/#cite_ref-boyd:book:2000_1-0) [J. P. Boyd, Chebyshev and Fourier Spectral Methods (Dover Publications, New York, 2000).](https://link.springer.com/gp/book/9783540514879)

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LAFILT2](https://vasp.at/wiki/ML_LAFILT2), [ML_AFILT2](https://vasp.at/wiki/ML_AFILT2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_IAFILT2%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
