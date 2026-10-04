# LSINGLES

> 来源：[VASP Wiki · LSINGLES](https://vasp.at/wiki/LSINGLES)

**说明**：Switch on singles contribution to correlation energy for GW algorithms.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSINGLES` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

Switch on singles contribution to correlation energy for [GW algorithms](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Low_scaling_GW_algorithms).[[1]](https://vasp.at/wiki/#cite_note-klimes:jcp:143-1)

---

LSINGLES enables the calculation of the singles contributions to the correlation energy that can be represented by the following Feynman (time-ordered) diagrams:[[2]](https://vasp.at/wiki/#cite_note-kaltak:thesis2015-2)[[1]](https://vasp.at/wiki/#cite_note-klimes:jcp:143-1)

[*](https://vasp.at/wiki/File:SinglesDiagrams.png)

LSINGLES is used in combination with the [low-scaling ACFDT/RPA](https://vasp.at/wiki/ACFDT/RPA_calculations#Low-scaling_ACFDT.2FRPA_algorithm) and [GW](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Low_scaling_GW_algorithms) algorithms.

If the [ACFDT/RPA algorithm](https://vasp.at/wiki/ACFDT/RPA_calculations#All-in-one_approach_to_calculate_ACFDT-RPA_total_energy) is selected with [ALGO](https://vasp.at/wiki/ALGO)=RPAR|ACFDTR and LSINGLES is set, the code calculates two singles contributions and writes following lines to [OUTCAR](https://vasp.at/wiki/OUTCAR)

```
HF single shot energy change        -1.23182672
renormalized HF singles             -1.23310555
```

Here, **renomalized HF singles** corresponds to the renormalized singles contribution suggested by Ren and coworkers:[[3]](https://vasp.at/wiki/#cite_note-ren:prb:88-3)

${
E^{rSE}_c = -\sum_{a\in virt, i\in occ} \frac{|\langle i| V^{HF} - V_0^{KS}|a\rangle|^2 }{\epsilon_a-\epsilon_i}
 }$

This contribution accounts for the change of the mean-field exchange energy and can be derived consistently within the AC-FDT framework as described in Sec. II D Eq. (28) of Klimeš et al.[[1]](https://vasp.at/wiki/#cite_note-klimes:jcp:143-1)

In contrast, the **HF single shot energy change** line contains the somewhat simpler contribution[[1]](https://vasp.at/wiki/#cite_note-klimes:jcp:143-1)

${
E_c^{rSE} = \mathrm{Tr}\left[ (\gamma_{HF} - \gamma_{DFT})\hat h_{HF} \right],
 }$

where ${ \gamma_{HF} }$ is the Hartree-Fock density matrix, determined for the Hartree-Fock Hamiltonian ${ \hat h_{HF} }$ and ${ \gamma_{DFT} }$ is the Kohn-Sham density matrix.
In all practical calculations, we found that both values, the single-shot HF and renormalized singles contributions, are exceedingly close to each other.

If the [GW algorithm](https://vasp.at/wiki/Practical_guide_to_GW_calculations#Low_scaling.2C_single_shot_GW_calculations:_G0W0R) is selected with [ALGO](https://vasp.at/wiki/ALGO)=G0W0R, the [OUTCAR](https://vasp.at/wiki/OUTCAR) contains also the singles contribution beyond the Hartree-Fock level

${
E_c^{GWSE} = \mathrm{Tr}\left[ (\gamma_{RPA} - \gamma_{DFT})\hat h_{HF} \right],
 }$

where ${ \gamma_{RPA} }$ is the RPA density matrix.[[1]](https://vasp.at/wiki/#cite_note-klimes:jcp:143-1)
For versions 6.4.2 writes the GWSE singles contribution to [OUTCAR](https://vasp.at/wiki/OUTCAR):

```
 GWSE singles contribution:        -1.07080625
```

> **Mind**: The singles contribution is calculated correctly only for the default NATURALO=2.

The [ACFDT total energy](https://vasp.at/wiki/ACFDT/RPA_calculations#Output_of_low-scaling_ACFDT.2FRPA) in the limit of [infinite energy cutoff](https://vasp.at/wiki/ACFDT/RPA_calculations#Basis_set_convergence) is then obtained by adding the singles contribution to the value of

`HF+E_corr(extrapolated)    =      -153.98810072 eV`

### Related tags and articles

- [NATURALO](https://vasp.at/wiki/NATURALO) natural orbital selection for RPA* and *GW* calculations

- [ALGO](https://vasp.at/wiki/ALGO) for response functions and *RPA* calculations

- for an overview on total energies using the [ACFDT/RPA formalism](https://vasp.at/wiki/ACFDT/RPA_calculations)

- for a practical guide to [GW calculations](https://vasp.at/wiki/GW_calculations)

- [Basis set convergence](https://vasp.at/wiki/ACFDT/RPA_calculations#Basis_set_convergence) of ACFDT/RPA calculations

### References

---

- ↑ [a](https://vasp.at/wiki/#cite_ref-klimes:jcp:143_1-0) [b](https://vasp.at/wiki/#cite_ref-klimes:jcp:143_1-1) [c](https://vasp.at/wiki/#cite_ref-klimes:jcp:143_1-2) [d](https://vasp.at/wiki/#cite_ref-klimes:jcp:143_1-3) [e](https://vasp.at/wiki/#cite_ref-klimes:jcp:143_1-4) [J. Klimeš, M. Kaltak, and G. Kresse, J. Chem. Phys. **143**, 102816 (2015).](https://doi.org/10.1063/1.4929346)

- [↑](https://vasp.at/wiki/#cite_ref-kaltak:thesis2015_2-0) [M. Kaltak, Thesis: Merging GW with DMFT (2015).](https://utheses.univie.ac.at/detail/33771#)

- [↑](https://vasp.at/wiki/#cite_ref-ren:prb:88_3-0) [X. Ren, P. Rinke, G. E. Scuseria, and M. Scheffler, Phys. Rev. B **88**, 035120 (2013).](http://doi.org/10.1103/PhysRevB.88.035120)

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
