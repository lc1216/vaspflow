# ELPH NBANDS SUM

> 来源：[VASP Wiki · ELPH NBANDS SUM](https://vasp.at/wiki/ELPH_NBANDS_SUM)

**说明**：Number of intermediate states to include in the computation of the phonon-induced electron self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH NBANDS SUM` |
| 类型 | [integer array] |
| 默认值 | ELPH_NBANDS |

## INCAR 用法示例

```text
/results/electron_phonon/electrons/self_energy_1
/results/electron_phonon/electrons/self_energy_2
/results/electron_phonon/electrons/self_energy_3
...
```

## 官方文档

Number of intermediate states to include in the computation of the phonon-induced electron self-energy.

> **Mind**: Available as of VASP 6.5.0

---

The computation of the self-energy is achieved via a sum over intermediate states ${ |\Psi_{m \mathbf{k} + \mathbf{q}}\rangle }$.
ELPH_NBANDS_SUM specifies the maximum number of bands, ${ N_{\text{b}} }$, such that ${ m }$ runs from ${ 1 \ldots N_{\text{b}} }$.

Multiple values can be specified for ELPH_NBANDS_SUM, in which case the self-energy is computed once for each value.
The results are reported in separate groups inside the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file:

```
/results/electron_phonon/electrons/self_energy_1
/results/electron_phonon/electrons/self_energy_2
/results/electron_phonon/electrons/self_energy_3
...
```

This tag is useful for studying the convergence of the self-energy with respect to the number of intermediate states.
At a certain point, including more bands in the summation over states should no longer change the result.


### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

---

分类：Electron-phonon_interactions、INCAR tag
