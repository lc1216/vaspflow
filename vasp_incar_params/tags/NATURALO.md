# NATURALO

> 来源：[VASP Wiki · NATURALO](https://vasp.at/wiki/NATURALO)

**说明**：calculate RPA natural orbitals.

| 字段 | 值 |
| --- | --- |
| 标签 | `NATURALO` |
| 类型 | [integer] |
| 默认值 | 0; for low scaling GW type calculations the default is 4 |

## 官方文档

calculate RPA natural orbitals.

---

This flag should be used in combination with [ALGO](https://vasp.at/wiki/ALGO) = G0W0R or [ALGO](https://vasp.at/wiki/ALGO) = scGW0R.  The VASP code diagonalizes the RPA density
matrix and writes the final natural orbitals to the [WAVECAR](https://vasp.at/wiki/WAVECAR) file.
The one-electron occupancies on the [WAVECAR](https://vasp.at/wiki/WAVECAR) file can also be updated to the eigenvalues of the RPA density matrix. For [ALGO](https://vasp.at/wiki/ALGO) = G0W0R, the interacting Green's function is approximated as

${
G = G_0 + G_0 \Sigma G_0
 }$

whereas for  [ALGO](https://vasp.at/wiki/ALGO) = scGW0R the Dyson equation is solved

${
G = G_0 + G \Sigma G_0.
 }$

In both cases, the RPA density matrix is determined as ${  \gamma= \lim_{\tau \to 0^-} G(\tau)  }$. More details on the use of RPA natural orbitals can be found in Ref. [[1]](https://vasp.at/wiki/#cite_note-ramberger2019rpa-1).

The following settings are currently supported


- NATURALO=1 calculate the density matrix, diagonalize the matrix only in the sub-block of unoccupied states, and write the occupied Kohn Sham orbitals, as well as the natural orbitals corresponding to unoccupied states to the file [WAVECAR](https://vasp.at/wiki/WAVECAR). The unoccupied orbitals are ordered according to their occupancies in the RPA density matrix. The one-electron occupancies and KS-DFT eigenvalues are not updated from their KS values (the occupancies will remain 1 for occupied Kohn-Sham orbitals and 0 for natural orbitals representing the virtual manifold). This setting has been used in Ref. [[1]](https://vasp.at/wiki/#cite_note-ramberger2019rpa-1). See also Ref. [[2]](https://vasp.at/wiki/#cite_note-GruneisNO-2) for further information. Note that all orbitals- even those with a tiny fractional occupancy -are treated as occupied orbitals and not updated: the algorithm should hence even work for metallic systems.

- NATURALONATURALO=1 but additionally conserves ABS|NATURALO| unoccupied Kohn-Sham states. This is expedient, for subsequent GW and BSE calculations to conserve  few unoccupied orbitals to their Kohn-Sham states.

- If 10 is added (e.g. NATURALO=10, NATURALO=11) the density matrix is diagonalizes using a perturbative Loewdin algorithm that attempts to keep the orbital order strictly conserved: E.g. the natural orbital matching closest to each Kohn-Sham orbital will be determined and stored. Use this tag for metals.

- NATURALO=2 (or 12) is similar to 0, but the one-electron occupancies are not updated. In rare cases this might lead to inconsistencies, if the orbital order changes between DFT and the RPA density matrix (i.e. a previously occupied DFT orbitals posses a smaller occupation in the RPA density matrix than some unoccupied Kohn-Sham orbitals and are moved into the unoccupied block). This problem can be reduced using NATURALO=12, as described above. This flag, in combination with [ALGO](https://vasp.at/wiki/ALGO) = scGW0R, can be used to evaluate the GW-singles contribution to the correlation energy.[[3]](https://vasp.at/wiki/#cite_note-Klimessingles-3) One can deduct the HF singles and the GW singles energies from the energies after

```
    Energies after diagonalization of HF Hamiltonian (single shot)
    Hartree-Fock free energy of the ion-electron system (eV)
```

```
    Energies after update of density matrix
    Hartree-Fock free energy of the ion-electron system (eV)
```

Experience has shown that there is very little difference between the natural orbitals obtained using [ALGO](https://vasp.at/wiki/ALGO) = G0W0R and [ALGO](https://vasp.at/wiki/ALGO) = scGW0R. We strongly recommend to use the more efficient and better tested algorithm [ALGO](https://vasp.at/wiki/ALGO) = G0W0R (with the exception of GW-singles) to determine natural orbitals. Furthermore, perform careful tests for [NOMEGA](https://vasp.at/wiki/NOMEGA): the RPA total energy converges much faster then the natural orbitals. Using a too small [NOMEGA](https://vasp.at/wiki/NOMEGA) can yield natural orbitals that are non-optimal, leading to very slow convergence of correlated calculations with respect to the number of natural orbitals.
A crucial test is that the following line

```
correlated contrib. to density matrix         0.0000004037        0.0000000000
```

in the stdout and OUTCAR file shows values close to zero (for [ALGO](https://vasp.at/wiki/ALGO) = G0W0R). The above value is perfectly acceptable and the value decreases as [NOMEGA](https://vasp.at/wiki/NOMEGA) increases.

- NATURALO=4 preserves original (DFT) orbitals but updates the eigenvalues in the [WAVECAR](https://vasp.at/wiki/WAVECAR) file to the QP energies. This mode is useful if only quasi-particle energies are corrected with the GW method, for instance when selecting [ALGO](https://vasp.at/wiki/ALGO)=[EVGW0R](https://vasp.at/wiki/GW_calculations#gw0).

> **Mind**: available as of VASP.6.4:

### Related tags and articles

- [ALGO](https://vasp.at/wiki/ALGO) for response functions and *RPA* calculations

- for an overview on total energies using the [ACFDT/RPA formalism](https://vasp.at/wiki/ACFDT/RPA_calculations)

- for a practical guide to [GW calculations](https://vasp.at/wiki/GW_calculations)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-ramberger2019rpa_1-0) [b](https://vasp.at/wiki/#cite_ref-ramberger2019rpa_1-1) [B. Ramberger, Z. Sukurma, T. Schäfer, G. Kresse,  J. Chem. Phys. 151, 214106 (2019).](https://doi.org/10.1063/1.5128415)

- [↑](https://vasp.at/wiki/#cite_ref-GruneisNO_2-0)  [A. Grüneis et al. J. Chem. Theory Comput. 7, 2780 (2011).](https://doi.org/10.1021/ct200263g)

- [↑](https://vasp.at/wiki/#cite_ref-Klimessingles_3-0) [Jiří Klimeš et al., J. Chem. Phys.  143, 102816 (2015).](https://doi.org/10.1063/1.4929346)

---

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
