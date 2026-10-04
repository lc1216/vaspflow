# IALL IN ONE

> 来源：[VASP Wiki · IALL IN ONE](https://vasp.at/wiki/IALL_IN_ONE)

**说明**：>0 enables the all-in-one mode for many-body perturbation theory calculations, i.e., ACFDT[R], [[Practical_guide_to_GW_calculations|[EV]GW0[R]]], GWR.

| 字段 | 值 |
| --- | --- |
| 标签 | `IALL IN ONE` |
| 类型 | — |
| 默认值 | 1 for LALL_IN_ONE =.TRUE. or NBANDS <0 = -1 for LALL_IN_ONE =.FALSE. |
| 默认值条件 | for.TRUE. or <0 → -1 |

## 官方文档

i.e.,  [ALGO](https://vasp.at/wiki/ALGO)=[ACFDT[R]](https://vasp.at/wiki/ACFDT/RPA_calculations), [[EV]GW0[R]](https://vasp.at/wiki/Practical_guide_to_GW_calculations), [GWR](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Fully_self-consistent_GW_caluclations:_GWR).

---

In the all-in-one mode, VASP automatically performs the necessary DFT steps prior to the many-body perturbation theory (MBPT) calculation, i.e. a DFT calculation with [NBANDS](https://vasp.at/wiki/NBANDS), followed by an exact diagonalization of the Kohn-Sham Hamiltonian with [NBANDSEXACT](https://vasp.at/wiki/NBANDSEXACT) bands.
Note, [NBANDSEXACT](https://vasp.at/wiki/NBANDSEXACT) is set by default to the maximum number of plane-waves given by the chosen energy cutoff for the orbitals [ENCUT](https://vasp.at/wiki/ENCUT).
In the all-in-one mode, the actual GW/RPA calculation is also performed with [NBANDSEXACT](https://vasp.at/wiki/NBANDSEXACT) bands.
If [NBANDS_WAVE](https://vasp.at/wiki/NBANDS_WAVE) is not set, all orbitals are written to [WAVECAR](https://vasp.at/wiki/WAVECAR), which potentially becomes huge in file size.

> **Tip**: The NBANDS_WAVE tag can be used to limit the number of bands written to WAVECAR if IALL_IN_ONE>0.

The all-in-one mode is automatically enabled for [ALGO](https://vasp.at/wiki/ALGO)=[EV]GW[0]R, RPA[R],ACFDT[R] if [NBANDS](https://vasp.at/wiki/NBANDS) is not set.

> **Mind**: available as of VASP.6.4.0

### Related tags and articles

[ALGO](https://vasp.at/wiki/ALGO),
[NBANDS](https://vasp.at/wiki/NBANDS)
[NBANDSEXACT](https://vasp.at/wiki/NBANDSEXACT)
[NBANDS_WAVE](https://vasp.at/wiki/NBANDS_WAVE)
[LALL_IN_ONE](https://vasp.at/wiki/LALL_IN_ONE)

---

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
