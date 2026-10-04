# MSDGW F

> 来源：[VASP Wiki · MSDGW F](https://vasp.at/wiki/MSDGW_F)

**说明**：A positive value of triggers the mixed stochastic-deterministic compression algorithm of Altman and co-workers.

| 字段 | 值 |
| --- | --- |
| 标签 | `MSDGW F` |
| 类型 | [real] |
| 默认值 | -1 |

## 官方文档

A positive value of MSDGW_F triggers the mixed stochastic-deterministic compression algorithm of Altman and co-workers.[[1]](https://vasp.at/wiki/#cite_note-altman:prl:2024-1)

---

MSDGW_F is the constant energy ratio ${ F }$ of the compression algorithm. If set to a positive value, energies beyond the protected space defined by [MSDGW_NP](https://vasp.at/wiki/MSDGW_NP) are subdivided into energy bins of width ${ \Delta E_i }$ and replaced by other energies ${ E_i }$, such that ${ F=\Delta E_i/E_i }$. The original orbitals are replaced by [MSDGW_NXI](https://vasp.at/wiki/MSDGW_NXI) randomly linear combined orbitals. Larger values of MSDGW_F increase the compression level at the expense of accuracy. The same holds true for smaller values of [MSDGW_NXI](https://vasp.at/wiki/MSDGW_NXI).

This compression algorithm has been developed to reduce the large number of unoccupied states required for the calculation of the screened interaction in [GW calculations](https://vasp.at/wiki/Practical_guide_to_GW_calculations). It has been demonstrated that one can reduce the unoccupied manifold by more than 50 per cent and speed up the GW step by a factor of 2 or more with a resulting error of only 50 meV or less on the quasi-particle band gap.[[1]](https://vasp.at/wiki/#cite_note-altman:prl:2024-1)

> **Mind**: Available as of VASP.6.6.0.

> **Warning**: Not recommended for LRPAFORCE=T.

- [1 Use cases](https://vasp.at/wiki/#Use_cases)

- [2 Caveats](https://vasp.at/wiki/#Caveats)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

### Use cases

- Recommended for [ALGO](https://vasp.at/wiki/ALGO)=EVG0W[R|RK]|CRPA[R|RK]:

The compression can be used for all type of [GW calculations](https://vasp.at/wiki/Practical_guide_to_GW_calculations) regardless if the calculation is performed in steps or in the all-in-one mode. Following lines in stdout and [OUTCAR](https://vasp.at/wiki/OUTCAR) indicate that the compression has been performed:

```
 => avg. energy ratio F (%):  1.00
 bands after compression:      240
```

To test different compression settings, it is recommended perform the GW/CRPA calculation in steps and to set MSDGW_F only in the actual GW step. This avoids repeating the expensive exact diagonalization of the Kohn-Sham Hamiltonian.

### Caveats

Care must be taken for GW/(c)RPA calculations that are performed in steps and include the long-wave limit stored in [WAVEDER](https://vasp.at/wiki/WAVEDER). After band compression, this limit must be re-calculated by setting [LOPTICS](https://vasp.at/wiki/LOPTICS) in combination with [LPEAD](https://vasp.at/wiki/LPEAD).

### Related tags and articles

[MSDGW_NXI](https://vasp.at/wiki/MSDGW_NXI),
[MSDGW_SEED](https://vasp.at/wiki/MSDGW_SEED),
[MSDGW_NP](https://vasp.at/wiki/MSDGW_NP)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-altman:prl:2024_1-0) [b](https://vasp.at/wiki/#cite_ref-altman:prl:2024_1-1) [Altman, A. R. and Kundu, S. and da Jornada, F. H., *Mixed Stochastic-Deterministic Approach for Many-Body Perturbation Theory Calculations*, Phys. Rev. Lett. **132**, 086401 (2024).](https://doi.org/10.1103/PhysRevLett.132.086401)

---

---

分类：Constrained-random-phase_approximation、GW、INCAR tag
