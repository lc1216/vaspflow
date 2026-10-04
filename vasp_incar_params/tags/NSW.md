# NSW

> 来源：[VASP Wiki · NSW](https://vasp.at/wiki/NSW)

**说明**：sets the maximum number of ionic steps.

| 字段 | 值 |
| --- | --- |
| 标签 | `NSW` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

NSW sets the maximum number of ionic steps.

---

[IBRION](https://vasp.at/wiki/IBRION) = 0:

NSW gives the number of steps in all [molecular dynamics](https://vasp.at/wiki/Molecular_dynamics) runs. It *has* to be supplied, otherwise VASP exits immediately after having started. We recommend splitting long MD runs containing ab-initio calculations into multiple calculations with NSW⪅20000. For [ML_MODE](https://vasp.at/wiki/ML_MODE)=run larger values of NSW should be possible, but consider setting [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK).

[IBRION](https://vasp.at/wiki/IBRION) != 0:

In all minimization algorithms (quasi-Newton, conjugate gradient, and damped molecular dynamics) NSW defines the maximum number of ionic steps.

Within each ionic step at most [NELM](https://vasp.at/wiki/NELM) electronic steps are performed. It is fewer if the convergence criterion set by [EDIFF](https://vasp.at/wiki/EDIFF) is met before. Forces and stresses are calculated according to the setting of [ISIF](https://vasp.at/wiki/ISIF) for each ionic step.

### Related tags and articles

[structure optimization](https://vasp.at/wiki/Structure_optimization), [NBLOCK](https://vasp.at/wiki/NBLOCK), [KBLOCK](https://vasp.at/wiki/KBLOCK), [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NSW%22_incategory:%22Examples%22)

---

分类：INCAR tag、Ionic minimization、Molecular dynamics
