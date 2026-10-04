# NLSPLINE

> 来源：[VASP Wiki · NLSPLINE](https://vasp.at/wiki/NLSPLINE)

**说明**：construct the PAW projectors in reciprocal space using spline interpolation so that they are k-differentiable.

| 字段 | 值 |
| --- | --- |
| 标签 | `NLSPLINE` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

construct the PAW projectors in reciprocal space using spline interpolation so that they are *k*-differentiable.

---


It is advised to set NLSPLINE=.TRUE. if and only if PAW projectors are applied in reciprocal space and chemical shifts are calculated, i.e., if and only if [LREAL](https://vasp.at/wiki/LREAL)=.FALSE. and [LCHIMAG](https://vasp.at/wiki/LCHIMAG)=.TRUE. As this option also gives slightly different total energies, it is advised to use the default NLSPLINE=.FALSE. in all other calculations for reasons of compatibility.

Real-space projectors are *k* differentiable by construction, hence do not require to set NLSPLINE=.TRUE.

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG),
[DQ](https://vasp.at/wiki/DQ),
[ICHIBARE](https://vasp.at/wiki/ICHIBARE),
[LNMR_SYM_RED](https://vasp.at/wiki/LNMR_SYM_RED)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NLSPLINE%22_incategory:%22Examples%22)

---

---

分类：Crystal momentum、INCAR tag、Projector-augmented-wave method
