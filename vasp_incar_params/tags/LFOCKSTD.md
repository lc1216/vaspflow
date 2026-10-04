# LFOCKSTD

> 来源：[VASP Wiki · LFOCKSTD](https://vasp.at/wiki/LFOCKSTD)

**说明**：Evaluate the exact exchange in RPA and GW calculations fully consistent with the standard treatment in HF calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `LFOCKSTD` |
| 类型 | [logical] |
| 默认值 | False |

## 官方文档

Evaluate the exact exchange in RPA and GW calculations fully consistent with the standard treatment in HF calculations.

---

> **Mind**: Available as of VASP 6.6.0

This feature is available for low-scaling [ACFDT/random-phase approximation](https://vasp.at/wiki/ACFDT/RPA_calculations) (RPA) and [GW calculations](https://vasp.at/wiki/GW_calculations), i.e., [ALGO](https://vasp.at/wiki/ALGO)=ACFDTR, RPAR, EVGW0R, GWR.


VASP typically employs [shape restoration](https://vasp.at/wiki/Projector-augmented-wave_formalism#Shape_restoration) (see [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE) and [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE)) to calculate the RPA correlation energy and the exact exchange energy during RPA/GW calculations. However, this results in significant noise in the exact exchange energy and its nuclear gradients. To mitigate this issue, the LFOCKSTD option was introduced, to use the standard HF treatment for the exact exchange while continuing to use shape restoration for the correlation energy. This reduces the noise in energies and RPA forces, and it leads to an exact exchange energy that is fully compatible with the exact exchange energy in standard HF calculations.  This means that the energy `HF-free energy      FHF` in RPA calculations is identical to the `free  energy   TOTEN` when reading the [WAVECAR](https://vasp.at/wiki/WAVECAR) file and performing a single-step total energy evaluation ( [ALGO](https://vasp.at/wiki/ALGO) = Eigenval; [LHFCALC](https://vasp.at/wiki/LHFCALC) = True ; [AEXX](https://vasp.at/wiki/AEXX) = 1.0 ; [NELM](https://vasp.at/wiki/NELM) = 1), i.e., compatible with the [stepwise computation of the total energy](https://vasp.at/wiki/ACFDT/RPA_calculations#EXX-inline-ref).

> **Important**: VASP uses one-center terms to correct the exact exchange energy for the difference in shape between all-electron and pseudo-orbitals. Therefore, shape restoration is neither required nor beneficial for the exact exchange term (see NMAXFOCKAE and LMAXFOCKAE).

### Related tags and articles

[LRPAFORCE](https://vasp.at/wiki/LRPAFORCE), [LMAXFOCKAE](https://vasp.at/wiki/LMAXFOCKAE), [NMAXFOCKAE](https://vasp.at/wiki/NMAXFOCKAE), [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LFOCKSTD%22_incategory:%22Howto%22)

### References

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
