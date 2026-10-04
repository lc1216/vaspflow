# NBANDSO

> 来源：[VASP Wiki · NBANDSO](https://vasp.at/wiki/NBANDSO)

**说明**：determines how many occupied orbitals are included in the Casida/BSE calculations or time propagation (TIMEEV.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBANDSO` |
| 类型 | [integer] |
| 默认值 | number of occupied orbitals |

## 官方文档

NBANDSO determines how many occupied orbitals are included in the Casida/[BSE calculations](https://vasp.at/wiki/BSE_calculations) or time propagation ([ALGO](https://vasp.at/wiki/ALGO)=TIMEEV.

---

For the time-propagation algorithm increasing NBANDSO only modestly increases the compute time.
For BSE and Casida-type calculations, the compute time  grows with the third power of the number of included occupied and unoccupied bands

${  (N_{\mathrm{occ}} N_{\mathrm{virtual}} N_{\mathrm{k}})^{3}  }$

and the memory requirements increase quadratically

${  (N_{\mathrm{occ}}N_{\mathrm{virtual}} N_{\mathrm{k}})^{2}  }$

Please be aware that symmetry is not exploited in the BSE code, hence memory requirements can be excessive. To allow for calculations on large systems, the BSE code distributes the BSE matrix among all available cores and uses ScaLAPACK for the diagonalization.

VASP always uses the orbitals closest to the Fermi-level, and NBANDSO (${ N_{\mathrm{occ}} }$) and [NBANDSV](https://vasp.at/wiki/NBANDSV) (${ N_{\mathrm{virtual}} }$) determines how many occupied and unoccupied orbitals are included. The defaults are fairly "conservative" and equal the total number of electrons/2 (this usually implies that all occupied states are included). For highly accurate results, [NBANDSV](https://vasp.at/wiki/NBANDSV) often needs to be increased, whereas for large systems one is often forced to reduce both values to much smaller numbers. Sometimes qualitative results for bandlike  Wannier-Mott excitons can be obtained even with a single conduction and valence band.

### Related tags and articles

[NBANDSV](https://vasp.at/wiki/NBANDSV),
[BSE calculations](https://vasp.at/wiki/BSE_calculations),
[Timepropagation](https://vasp.at/wiki/Timepropagation)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NBANDSO%22_incategory:%22Examples%22)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
