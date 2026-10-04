# NBANDS

> 来源：[VASP Wiki · NBANDS](https://vasp.at/wiki/NBANDS)

**说明**：specifies the total number of KS or QP orbitals in the calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBANDS` |
| 类型 | [integer] |
| 默认值 | \max \left( \frac{1}{2}\operatorname{nint} \left(N_{\mathrm{elect}} + 2\right) + \max\left(\frac{1}{2}N_{\mathrm{ions}}, 3\right), \operatorname{int}\left(\frac{3}{5} N_{\mathrm{elect}}\right) \right) N_{\mathrm{elect}} is NELECT and N_{\mathrm{ions}} is the number of ions ( NIONS in OUTCAR ). |

## 官方文档

NBANDS specifies the total number of KS or QP orbitals in the calculation.

---

The right choice of NBANDS strongly depends on the type of the performed calculation and the system. As a minimum, VASP requires all occupied states + one empty band, otherwise, a warning is given.

- [1 Electronic minimization](https://vasp.at/wiki/#Electronic_minimization)

- [2 Many-body perturbation theory calculations](https://vasp.at/wiki/#Many-body_perturbation_theory_calculations)

- [3 Parallelization](https://vasp.at/wiki/#Parallelization)

- [4 Spin-polarized calculation](https://vasp.at/wiki/#Spin-polarized_calculation)

- [5 Noncollinear calculation](https://vasp.at/wiki/#Noncollinear_calculation)

- [6 Related tags and article](https://vasp.at/wiki/#Related_tags_and_article)

##### Electronic minimization

In the electronic minimization calculations, empty states do not contribute to the total energy, however, empty states are required to achieve a better convergence.
In iterative matrix-diagonalization algorithms (see [ALGO](https://vasp.at/wiki/ALGO)) eigenvectors close to the top of the calculated number of states converge much slower than the lowest eigenstates, thus it is important to choose a sufficiently large NBANDS.  Therefore, we recommend using the default settings for NBANDS, i.e.,  *NELECT/2 + NIONS/2*, which is a safe choice in most cases. In some cases, it is also possible to decrease it to *NELECT/2+NIONS/4*, however, in some transition metals with open *f* shells a much larger number of empty bands might be required (up to *NELECT/2+2*NIONS*).  To check this parameter perform several calculations for a fixed potential ([ICHARG](https://vasp.at/wiki/ICHARG)=12) with an increasing number of bands (e.g. starting from *NELECT/2 + NIONS/2*). An accuracy of ${  10^{-6} }$ should be obtained in 10-15 iterations.

> **Tip**: Note that the RMM-DIIS scheme (ALGO=Fast) is more sensitive to the number of bands than the default Davidson algorithm (ALGO=Normal) and can require more bands for fast convergence.

##### Many-body perturbation theory calculations

In the Many-Body Perturbation Theory calculations ([*GW*](https://vasp.at/wiki/Practical_guide_to_GW_calculations),[RPA](https://vasp.at/wiki/RPA/ACFDT:_Correlation_energy_in_the_Random_Phase_Approximation), and [BSE](https://vasp.at/wiki/BSE_calculations)), a large number of empty orbitals is usually required, which can be much higher than the number of occupied states.  The convergence of the calculations with a large number of empty states can be very slow. In such cases, we recommend performing an exact diagonalization ([ALGO](https://vasp.at/wiki/ALGO)=Exact) of the Hamiltonian with empty bands starting from a converged charge density.

##### Parallelization

When executed on multiple CPUs, VASP automatically increases the number of bands, so that NBANDS is divisible by the number of CPU cores.  If [NCORE](https://vasp.at/wiki/NCORE) > 1, NBANDS is increased until it is divisible by the number of cores in a group ([NCORE](https://vasp.at/wiki/NCORE)).  If [KPAR](https://vasp.at/wiki/KPAR) > 1, NBANDS is increased until it is divisible by the number of cores in a group.

##### Spin-polarized calculation

In the case of spin-polarized calculations, the default value for NBANDS is increased to account for the initial magnetic moments.

##### Noncollinear calculation

In noncollinear calculations, the default NBANDS value is doubled to account for the spinors components.

### Related tags and article

[NCORE](https://vasp.at/wiki/NCORE), NBANDS, [NBANDSGW](https://vasp.at/wiki/NBANDSGW), [NBANDSV](https://vasp.at/wiki/NBANDSV), [NBANDSO](https://vasp.at/wiki/NBANDSO), [NPAR](https://vasp.at/wiki/NPAR),[KPAR](https://vasp.at/wiki/KPAR)

---

---

分类：Dielectric properties、Electronic minimization、INCAR tag、Parallelization
