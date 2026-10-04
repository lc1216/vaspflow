# LDOWNSAMPLE

> 来源：[VASP Wiki · LDOWNSAMPLE](https://vasp.at/wiki/LDOWNSAMPLE)

**说明**：selects a sub-grid of k-points defined in from

| 字段 | 值 |
| --- | --- |
| 标签 | `LDOWNSAMPLE` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LDOWNSAMPLE selects a sub-grid of k-points defined in [KPOINTS](https://vasp.at/wiki/KPOINTS) from [WAVECAR](https://vasp.at/wiki/WAVECAR)

---

If LDOWNSAMPLE is present, VASP selects a sub-grid of k-points defined in [KPOINTS](https://vasp.at/wiki/KPOINTS) and stored in the [WAVECAR](https://vasp.at/wiki/WAVECAR) file.
This option is automatically selected for [cRPA calculations](https://vasp.at/wiki/Constrained%E2%80%93random-phase%E2%80%93approximation_formalism), where it can be beneficial to perform the Wannier projection on a denser k-point grid than the actual cRPA calculation. For this purpose, the Wannier projection should be written to [WANPROJ](https://vasp.at/wiki/WANPROJ).

This tag is not restricted to cRPA jobs and can be used for any other task that start from a pre-calculated [WAVECAR](https://vasp.at/wiki/WAVECAR) and/or [WANPROJ](https://vasp.at/wiki/WANPROJ) file.

By default, the automatic search for the grid multiplier applies the same factor in all three reciprocal-lattice directions. For anisotropic k-point grids where the dense-to-coarse ratio differs per direction, set [K_MULTIPLY](https://vasp.at/wiki/K_MULTIPLY) explicitly. Setting [K_MULTIPLY](https://vasp.at/wiki/K_MULTIPLY) in the [INCAR](https://vasp.at/wiki/INCAR) automatically enables LDOWNSAMPLE.

### Related tags and articles

[K_MULTIPLY](https://vasp.at/wiki/K_MULTIPLY),
[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN),
[WANPROJ](https://vasp.at/wiki/WANPROJ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDOWNSAMPLE%22_incategory:%22Examples%22)

---

---

分类：Constrained-random-phase approximation、INCAR tag、Many-body perturbation theory、Wannier functions
