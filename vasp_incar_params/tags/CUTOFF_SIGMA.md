# CUTOFF SIGMA

> 来源：[VASP Wiki · CUTOFF SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA)

**说明**：specifies the broadening $\sigma$ in eV for the cutoff function specified by.

| 字段 | 值 |
| --- | --- |
| 标签 | `CUTOFF SIGMA` |
| 类型 | [real] ( [real] ) |
| 默认值 | 0.1 |

## 官方文档

CUTOFF_SIGMA specifies the broadening ${ \sigma }$ in eV for the cutoff function specified by [CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE).

---

Corresponds to a broadening of the cutoff function used in the [one-shot method](https://vasp.at/wiki/Wannier_functions#One-shot_single_value_decomposition_(SVD)) to obtain Wannier functions.
The meaning of ${ \sigma }$ depends on the [CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE) tag.

For spin-polarized calculations (`ISPIN = 2`), two values can be specified for CUTOFF_SIGMA, one for each spin channel.
If only a single value is specified, it will be used for both spin channels.

### Related tags and articles

[CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE),
[CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU),
[LSCDM](https://vasp.at/wiki/LSCDM),
[LOCPROJ](https://vasp.at/wiki/LOCPROJ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CUTOFF_SIGMA%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Wannier functions
