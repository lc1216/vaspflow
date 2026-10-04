# NBANDSEXACT

> 来源：[VASP Wiki · NBANDSEXACT](https://vasp.at/wiki/NBANDSEXACT)

**说明**：specifies the number of bands used in the all-in-one mode of many-body perturbation theory calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBANDSEXACT` |
| 类型 | [integer] |
| 默认值 | -1 for LALL_IN_ONE =.FALSE. = maximum number of plane waves for LALL_IN_ONE =.TRUE. |
| 默认值条件 | for.FALSE. → maximum number of plane waves |

## 官方文档

NBANDSEXACT specifies the number of bands used in the all-in-one mode of [many-body perturbation theory](https://vasp.at/wiki/Many-body_perturbation_theory) calculations.

> **Mind**: available as of VASP.6.4.0

---

In the all-in-one mode, VASP automatically performs the necessary DFT steps prior to the many-body perturbation theory (MBPT) calculation, i.e. a DFT calculation with [NBANDS](https://vasp.at/wiki/NBANDS), followed by an exact diagonalization of the Kohn-Sham Hamiltonian with NBANDSEXACT bands.
Note, NBANDSEXACT is set by default to the maximum number of plane-waves given by the chosen energy cutoff for the orbitals [ENCUT](https://vasp.at/wiki/ENCUT).
In the all-in-one mode, the actual GW/RPA calculation is also performed with NBANDSEXACT bands.
If [NBANDS_WAVE](https://vasp.at/wiki/NBANDS_WAVE) is not set, all orbitals are written to [WAVECAR](https://vasp.at/wiki/WAVECAR), which potentially becomes huge in file size.

> **Tip**: The NBANDS_WAVE tag can be used to limit the number of bands written to WAVECAR if LALL_IN_ONE=.TRUE.

The all-in-one mode is automatically enabled for [ALGO](https://vasp.at/wiki/ALGO)=[EV]GW[0]R, RPA[R],ACFDT[R] if [NBANDS](https://vasp.at/wiki/NBANDS) is not set.

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[NBANDS](https://vasp.at/wiki/NBANDS)
[NBANDS_WAVE](https://vasp.at/wiki/NBANDS_WAVE)
[LALL_IN_ONE](https://vasp.at/wiki/LALL_IN_ONE)
[IALL_IN_ONE](https://vasp.at/wiki/IALL_IN_ONE)

---

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
