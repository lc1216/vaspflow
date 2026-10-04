# LDAUTYPE

> 来源：[VASP Wiki · LDAUTYPE](https://vasp.at/wiki/LDAUTYPE)

**说明**：specifies the DFT+U variant that will be used.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDAUTYPE` |
| 类型 | 1 2 4 |
| 默认值 | 2 |

## 官方文档

LDAUTYPE specifies the DFT+U variant that will be used.

---

The following variants of the [DFT+U](https://vasp.at/wiki/Category:DFT%2BU) are available:


- LDAUTYPE=2: The simplified (rotationally invariant) approach to DFT+U, introduced by Dudarev *et al.*[[2]](https://vasp.at/wiki/#cite_note-dudarev:prb:98-2)

- LDAUTYPE=3: Linear response ansatz of Cococcioni et al. [[3]](https://vasp.at/wiki/#cite_note-cococcioni:2005-3) to compute U. See [how to calculate U](https://vasp.at/wiki/Calculate_U_for_LSDA%2BU).

> **Mind**: For LDAUTYPE=3, the LDAUU and LDAUJ tags specify the strength of the spherical potential acting on the spin-up and spin-down manifolds, respectively.

- LDAUTYPE=4: Same as LDAUTYPE=1, but without exchange splitting.

A method to estimate the parameters for DFT+U is the [constrained-random-phase approximation](https://vasp.at/wiki/Constrained-random-phase_approximation). Another method is the linear response ansatz with LDAUTYPE=3, mentioned above. On the other hand, in many applications, the DFT+U parameters are used as tuning parameters to fit experimental data.

> **Tip**: For band-structure calculations, increase LMAXMIX to 4 (${ d }$ elements) or 6 (${ f }$ elements).

This is because the [CHGCAR](https://vasp.at/wiki/CHGCAR) file contains only information up to angular momentum quantum number set by [LMAXMIX](https://vasp.at/wiki/LMAXMIX) for the [on-site PAW occupancy matrices](https://vasp.at/wiki/#occmat). When the [CHGCAR](https://vasp.at/wiki/CHGCAR) file is read and kept fixed in the course of the calculations ([ICHARG](https://vasp.at/wiki/ICHARG)=11), the results will necessarily not be identical to a self-consistent run. The deviations are often large for DFT+U calculations.

> **Warning**: The total energy will depend on the parameters ${ U }$ (LDAUU) and ${ J }$ (LDAUJ). It is, therefore, not meaningful to compare the total energies resulting from calculations with different ${ U }$ and/or ${ J }$; or ${ U-J }$ in the case of Dudarev's approach (LDAUTYPE=2).

It is possible to use LDAUTYPE=1, 2, and 3 for a non–spin-polarized calculation with [ISPIN](https://vasp.at/wiki/ISPIN)=1.

### Related tags and articles

[LDAU](https://vasp.at/wiki/LDAU),
[LDAUL](https://vasp.at/wiki/LDAUL),
[LDAUU](https://vasp.at/wiki/LDAUU),
[LDAUJ](https://vasp.at/wiki/LDAUJ),
[LDAUPRINT](https://vasp.at/wiki/LDAUPRINT),
[LMAXMIX](https://vasp.at/wiki/LMAXMIX)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDAUTYPE%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-liechtenstein:prb:95_1-0) [A. I. Liechtenstein, V. I. Anisimov, and J. Zaanen, Phys. Rev. B **52**, R5467 (1995).](https://doi.org/10.1103/PhysRevB.52.R5467)

- [↑](https://vasp.at/wiki/#cite_ref-dudarev:prb:98_2-0) [S. L. Dudarev, G. A. Botton, S. Y. Savrasov, C. J. Humphreys, and A. P. Sutton, Phys. Rev. B **57**, 1505 (1998).](https://doi.org/10.1103/PhysRevB.57.1505)

- [↑](https://vasp.at/wiki/#cite_ref-cococcioni:2005_3-0) [M. Cococcioni and S. de Gironcoli, Phys. Rev. B **71**, 035105 (2005).](https://doi.org/10.1103/PhysRevB.71.035105)

---

---

分类：DFT+U、Exchange-correlation functionals、INCAR tag、Strongly correlated electrons
