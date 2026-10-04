# CUTOFF TYPE

> 来源：[VASP Wiki · CUTOFF TYPE](https://vasp.at/wiki/CUTOFF_TYPE)

**说明**：chooses the type of cutoff function to be used before performing the singular-value decomposition (SVD) of the initial projections matrix.

| 字段 | 值 |
| --- | --- |
| 标签 | `CUTOFF TYPE` |
| 类型 | erfc gaussian fermi num_wann |
| 默认值 | erfc |

## 官方文档

CUTOFF_TYPE chooses the type of cutoff function to be used before performing the singular-value decomposition (SVD) of the initial projections matrix.

---

This tag governs how much weight should be given in the SVD during the [one-shot Wannierization](https://vasp.at/wiki/Wannier_functions#One-shot_single_value_decomposition_(SVD)) to a certain orbital with energy ${ \epsilon_{n\mathbf{k}} }$.
If the weight is zero the orbital is not included in the fitting while if it is one it is included with the maximum importance.
This behavior is similar to the wannier90 disentanglement window.

In order to obtain a good Wannierization, a certain level of freedom should be given to the localized orbitals to adequately accommodate the Bloch states.
Applying a smooth cutoff function from the following table can help achieve this goal by including more states beyond the relevant energy range.
This is particularly important for systems with entangled states.

| CUTOFF_TYPE | Function |
| --- | --- |
| erfc | ${ \frac{1}{2}\text{erfc}\left[(\epsilon_{n\mathbf{k}}-\mu)/\sigma\right] }$ |
| gaussian | ${ e^{-(\epsilon_{n\mathbf{k}}-\mu)^2/\sigma} }$ |
| fermi | ${ \frac{1}{e^{(\epsilon_{n\mathbf{k}}-\mu)/\sigma}+1} }$ |

with ${ \sigma }$ specified by the [CUTOFF_SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA) tag and ${ \mu }$ by [CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU).

This mode is identical to `CUTOFF_TYPE = erfc` with the exception that ${ \mu }$ is set to ${ \epsilon_{N \mathbf{k}} }$ at each individual k-point, where ${ N }$ is the number of Wannier orbitals specified via [NUM_WANN](https://vasp.at/wiki/NUM_WANN).
In this case, [CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU) is ignored.

### Related tags and articles

[CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU),
[CUTOFF_SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA),
[LSCDM](https://vasp.at/wiki/LSCDM),
[LOCPROJ](https://vasp.at/wiki/LOCPROJ)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22CUTOFF_TYPE%22_incategory:%22Examples%22)

---

分类：INCAR tag、Wannier functions
