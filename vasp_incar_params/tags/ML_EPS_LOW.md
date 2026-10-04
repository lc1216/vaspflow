# ML EPS LOW

> 来源：[VASP Wiki · ML EPS LOW](https://vasp.at/wiki/ML_EPS_LOW)

**说明**：Threshold for the CUR algorithm used in the sparsification of local reference configurations within the machine learning force fields.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML EPS LOW` |
| 类型 | [real] |
| 默认值 | 1E-11 for ML_MODE = SELECT, REFIT = 1E-9 else (vasp.6.3.0 default was 1E-10, see comments below) |
| 默认值条件 | for SELECT, REFIT → 1E-9 |

## 官方文档

Threshold for the CUR algorithm used in the sparsification of local reference configurations within the machine learning force fields.

---

This value sets the threshold for the eigenvalues that contribute to the leverage scoring used in the CUR algorithm for the rank compression ("sparsification") of the local configurations (for details see appendix E of reference [[1]](https://vasp.at/wiki/#cite_note-jinnouchi2:arx:2019-1)). Small eigenvalues and those columns (local configurations) that are strongly connected
with these small eigenvalues are removed by the sparsification routines. The default value is fairly well balanced, and we do not  recommend to increase the threshold to values
larger than 1E-7. Also using smaller values than 1E-9 does not improve the MLFF if Bayesian regression is used
(but it can be benficial for SVD).

The description how to choose ML_EPS_LOW for accurate force fields is given [here](https://vasp.at/wiki/Best_practices_for_machine-learned_force_fields#Accurate_force_fields).

On the theory of the sparsification of local reference configurations see
[here](https://vasp.at/wiki/Machine_learning_force_field:_Theory#Sparsification_of_local_reference_configurations).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MB](https://vasp.at/wiki/ML_MB), [ML_EPS_REG](https://vasp.at/wiki/ML_EPS_REG), [ML_IALGO_LINREG](https://vasp.at/wiki/ML_IALGO_LINREG)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_EPS_LOW%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-jinnouchi2:arx:2019_1-0) [R. Jinnouchi, F. Karsai, and G. Kresse, Phys. Rev. B **100**, 014105 (2019).](https://doi.org/10.1103/PhysRevB.100.014105)

---

---

分类：INCAR tag、Machine-learned force fields
