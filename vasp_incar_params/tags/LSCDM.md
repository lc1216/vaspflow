# LSCDM

> 来源：[VASP Wiki · LSCDM](https://vasp.at/wiki/LSCDM)

**说明**：switches on the selected columns of the density matrix (SCDM) method.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCDM` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LSCDM switches on the selected columns of the density matrix (SCDM) method.

---

The selected columns of the density matrix (SCDM) method works by fitting a unitary matrix ${ U_{mn\mathbf{k}} }$ that transforms
the basis from Bloch states ${ |\psi_{n\mathbf{k}}\rangle }$ obtained by VASP to a [Wannier basis](https://vasp.at/wiki/Wannier_functions) ${ |w_{m\mathbf{R}}\rangle }$.

${
|w_{m\mathbf{R}}\rangle =
\sum_{n\mathbf{k}}
e^{-i\mathbf{k}\cdot\mathbf{R}}
U_{mn\mathbf{k}}
|\psi_{n\mathbf{k}}\rangle.
 }$

This is done using a [one-shot method](https://vasp.at/wiki/Wannier_Functions#One-shot_single_value_decomposition_(SVD)) through a singular-value decomposition as proposed by A. Damle and L. Lin [[1]](https://vasp.at/wiki/#cite_note-damle:mms:2018-1).

In order to obtain a good Wannierization, a certain level of freedom should be given to the localized orbitals to adequately accommodate the Bloch states. This is controlled by the cutoff function specified by the [CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE) tag and related parameters
${ \mu }$ ([CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU)) and
${ \sigma }$ ([CUTOFF_SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA)).

### Related tags and articles

[CUTOFF_TYPE](https://vasp.at/wiki/CUTOFF_TYPE),
[CUTOFF_MU](https://vasp.at/wiki/CUTOFF_MU),
[CUTOFF_SIGMA](https://vasp.at/wiki/CUTOFF_SIGMA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSCDM%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-damle:mms:2018_1-0) [A. Damle and L. Lin, Multiscale Model. Simul., **16(3)**, 1392–1410 (2018).](https://doi.org/10.1137/17M1129696)

---

分类：INCAR tag、Wannier functions
