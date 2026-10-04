# ML AFILT2

> 来源：[VASP Wiki · ML AFILT2](https://vasp.at/wiki/ML_AFILT2)

**说明**：This tag sets the filtering parameter for the angular filtering for in the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML AFILT2` |
| 类型 | [real] |
| 默认值 | 0.002 |

## 官方文档

This tag sets the filtering parameter for the angular filtering for [ML_IAFILT2](https://vasp.at/wiki/ML_IAFILT2) in the machine learning force field method.

---

This tag is only used if [ML_LAFILT2](https://vasp.at/wiki/ML_LAFILT2)=*.TRUE.* and [ML_IAFILT2](https://vasp.at/wiki/ML_IAFILT2)=2 are used.

The angular filtering function[[1]](https://vasp.at/wiki/#cite_note-boyd:book:2000-1) for [ML_IAFILT2](https://vasp.at/wiki/ML_IAFILT2)=2 is described as ${ \eta_{l,a_{\mathrm{FILT}}}=\frac{1}{1+a_{\mathrm{FILT}} [l (l+1)]^{2}}  }$. The tag ML_AFILT2 sets the parameter ${ a_{\mathrm{FILT}} }$.

### References

- [↑](https://vasp.at/wiki/#cite_ref-boyd:book:2000_1-0) [J. P. Boyd, Chebyshev and Fourier Spectral Methods (Dover Publications, New York, 2000).](https://link.springer.com/gp/book/9783540514879)

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LAFILT2](https://vasp.at/wiki/ML_LAFILT2), [ML_IAFILT2](https://vasp.at/wiki/ML_IAFILT2)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_AFILT2%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
