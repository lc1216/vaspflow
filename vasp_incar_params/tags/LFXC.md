# LFXC

> 来源：[VASP Wiki · LFXC](https://vasp.at/wiki/LFXC)

**说明**：enables the (semi-)local exchange-correlation kernel in Casida and time-evolution TDDFT calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `LFXC` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LFXC enables the (semi-)local exchange-correlation kernel in [Casida](https://vasp.at/wiki/Time-dependent_density-functional_theory_calculations) and [time-evolution](https://vasp.at/wiki/Time-evolution_algorithm) TDDFT calculations.

---

In linear-response TDDFT, the density-density response function ${ \chi }$ obeys the Dyson equation

${
\chi(\mathbf r, \mathbf r'; \omega) = \chi_\mathrm{KS}(\mathbf r, \mathbf r'; \omega) + \int \mathrm d\mathbf r_1 \mathrm d\mathbf r_2 \, \chi_\mathrm{KS}(\mathbf r, \mathbf r_1; \omega) \left[ v(\mathbf r_1, \mathbf r_2) + f_\mathrm{xc}(\mathbf r_1, \mathbf r_2; \omega) \right] \chi(\mathbf r_2, \mathbf r'; \omega),
 }$

where ${ \chi_\mathrm{KS} }$ is the non-interacting Kohn-Sham response function, ${ v }$ is the bare Coulomb interaction, and ${ f_\mathrm{xc} }$ is the exchange-correlation kernel. VASP uses the adiabatic approximation, ${ f_\mathrm{xc}(\mathbf r, \mathbf r'; \omega) \approx f_\mathrm{xc}(\mathbf r, \mathbf r') }$.


- [1 (Semi-)local exchange-correlation kernel](https://vasp.at/wiki/#(Semi-)local_exchange-correlation_kernel)

- [1.1 Casida TDDFT](https://vasp.at/wiki/#Casida_TDDFT)

- [1.2 Time-evolution TDDFT (Real-time TDDFT)](https://vasp.at/wiki/#Time-evolution_TDDFT_(Real-time_TDDFT))

- [2 Hybrid functionals](https://vasp.at/wiki/#Hybrid_functionals)

- [3 Compare Casida and time-evolution TDDFT results](https://vasp.at/wiki/#Compare_Casida_and_time-evolution_TDDFT_results)

- [4 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [5 References](https://vasp.at/wiki/#References)

### (Semi-)local exchange-correlation kernel

The exchange-correlation kernel is computed very differently in the Casida and time-evolution TDDFT approaches. It is defined as the second functional derivative of the exchange-correlation energy density with respect to the charge density,

${
f_\mathrm{xc}(\mathbf r, \mathbf r') = \frac{\partial^2 \varepsilon_\mathrm{xc}}{\partial n(\mathbf r) \, \partial n(\mathbf r')}\delta(\mathbf r - \mathbf r').
 }$

The Casida approach requires the derivative to be evaluated explicitly and therefore implemented for each functional. The time-evolution TDDFT does not require an explicit kernel: its contribution is included implicitly through the propagation of the charge density and the exchange-correlation potential.

#### Casida TDDFT

For an [LDA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) functional,

${
f_\mathrm{xc}^\mathrm{LDA}(\mathbf r, \mathbf r') = \frac{\partial^2 \varepsilon_\mathrm{xc}}{\partial n^2} \, \delta(\mathbf r - \mathbf r').
 }$

For a [GGA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) functional, gradient terms appear,

${
f_\mathrm{xc}^\mathrm{GGA}(\mathbf r, \mathbf r') = \frac{\partial^2 \varepsilon_\mathrm{xc}}{\partial n^2}(\mathbf r) \, \delta(\mathbf r - \mathbf r') - \left[\nabla \frac{\partial^2 \varepsilon_\mathrm{xc}}{\partial n \, \partial \nabla n}(\mathbf r)\right] \delta(\mathbf r - \mathbf r') - \nabla_i \frac{\partial^2 \varepsilon_\mathrm{xc}}{\partial \nabla_i n \, \partial \nabla_j n}(\mathbf r) \, \nabla_j \delta(\mathbf r - \mathbf r'),
 }$

where ${ i, j }$ are summed Cartesian indices. In the Casida approach these gradient terms are dropped and only the density derivatives are kept. [Meta-GGA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) kernels are not supported.

#### Time-evolution TDDFT (Real-time TDDFT)

The real-time propagation applies ${ f_\mathrm{xc} }$ directly to the time-dependent density, so [LDA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) and [GGA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) kernels are used in full, including the gradient terms.

For [meta-GGA](https://vasp.at/wiki/Category:Exchange-correlation_functionals) functionals, the dependence of ${ \varepsilon_\mathrm{xc} }$ on the kinetic-energy density ${ \tau(\mathbf r) }$ makes ${ \delta v_\mathrm{xc}/\delta n }$ non-local through the orbital dependence of ${ \tau }$[[1]](https://vasp.at/wiki/#cite_note-nazarov:vignale:2011-1). These non-local contributions are not implemented in VASP, so the ${ 1/q^2 }$ long-range component of ${ f_\mathrm{xc} }$ responsible for excitonic effects is missing.

### Hybrid functionals

For a [hybrid functional](https://vasp.at/wiki/Category:Exchange-correlation_functionals), a fraction ${ c_\mathrm{x} }$ of the (semi-)local exchange is replaced by exact (Fock) exchange in both solvers[[2]](https://vasp.at/wiki/#cite_note-sander:prb:15-2),

${
f_\mathrm{xc}(\mathbf r, \mathbf r') = \left(1-c_\mathrm{x}\right) \frac{\partial^2 \varepsilon_\mathrm{x}}{\partial n(\mathbf r) \, \partial n(\mathbf r')} + \frac{\partial^2 \varepsilon_\mathrm{c}}{\partial n(\mathbf r) \, \partial n(\mathbf r')} + c_\mathrm{x} \frac{\partial^2 \varepsilon_\mathrm{x}^\mathrm{Exact}}{\partial^2 n(\mathbf r, \mathbf r')},
 }$

where ${ c_\mathrm{x} }$ is set by [AEXX](https://vasp.at/wiki/AEXX) and ${ n(\mathbf r, \mathbf r') }$ is the one-particle density matrix. LFXC=.TRUE. enables the first two terms only; the Fock contribution is enabled separately by [LADDER](https://vasp.at/wiki/LADDER)=.TRUE..

### Compare Casida and time-evolution TDDFT results

The Casida and time-evolution approaches produce very similar results for LDA exchange-correlation. Small differences typically remain because one-center terms in the PAW method are treated differently in the two approaches. To bring the Casida results into closer agreement, increase [ENCUTGW](https://vasp.at/wiki/ENCUTGW) beyond its default value and set [ANTIRES](https://vasp.at/wiki/ANTIRES)=2 in the Casida TDDFT calculation.

### Related tags and articles

Tags

[LADDER](https://vasp.at/wiki/LADDER), [LHARTREE](https://vasp.at/wiki/LHARTREE), [AEXX](https://vasp.at/wiki/AEXX), [ENCUTGW](https://vasp.at/wiki/ENCUTGW)

Articles

[Time-dependent density-functional theory calculations](https://vasp.at/wiki/Time-dependent_density-functional_theory_calculations), [Time-evolution algorithm](https://vasp.at/wiki/Time-evolution_algorithm)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22LFXC%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-nazarov:vignale:2011_1-0) [V. U. Nazarov, G. Vignale, *Optics of semiconductors from meta-generalized-gradient-approximation-based time-dependent density-functional theory*, Phys. Rev. Lett. **107**, 216402 (2011).](https://doi.org/10.1103/PhysRevLett.107.216402)

- [↑](https://vasp.at/wiki/#cite_ref-sander:prb:15_2-0) [T. Sander, E. Maggio, and G. Kresse, *Beyond the Tamm-Dancoff approximation for extended systems using exact diagonalization*, Phys. Rev. B **92**, 045209 (2015).](https://doi.org/10.1103/PhysRevB.92.045209)

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
