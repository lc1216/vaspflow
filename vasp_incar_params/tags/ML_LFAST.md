# ML LFAST

> 来源：[VASP Wiki · ML LFAST](https://vasp.at/wiki/ML_LFAST)

**说明**：This tag switches on the descriptors for refitting in the fast execution mode within machine learning force fields. This tag is usually switched on by and doesn't need to be set explicitely.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML LFAST` |
| 类型 | [logical] |
| 默认值 | .TRUE. for ML_MODE = refit = .FALSE. else |
| 默认值条件 | for → .FALSE. |

## 官方文档

This tag switches on the descriptors for refitting in the fast execution mode within machine learning force fields. This tag is usually switched on by `ML_MODE = refit` and doesn't need to be set explicitely.

> **Mind**: This tag is only available as of VASP.6.4.0

---


The speedup of the fast method compared to the regular method is increasing with increasing number of local reference configurations.

It should be noted that in the fast version no Bayesian error estimation is available.

Since the calculation time of the fast version is of the same order of magnitude as the timing for the output of the molecular-dynamics results, we advise decreasing the output frequency for molecular dynamics by the tag [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK). Additionally, the calculation and output of the pair-correlation function can be suppressed by `ML_OUTPUT_MODE = 0` as default.

> **Deprecated**: If `ML_LFAST = .TRUE.` is explicitely used without the ML_MODE tag then it can only be used with `ML_ISTART = 4` and `ML_IALGO_LINREG > 1`.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_IERR](https://vasp.at/wiki/ML_IERR), [ML_OUTBLOCK](https://vasp.at/wiki/ML_OUTBLOCK), [ML_OUTPUT_MODE](https://vasp.at/wiki/ML_OUTPUT_MODE), [ML_FFN](https://vasp.at/wiki/ML_FFN)

---

---

分类：INCAR tag、Machine-learned force fields
