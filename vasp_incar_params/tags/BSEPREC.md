# BSEPREC

> 来源：[VASP Wiki · BSEPREC](https://vasp.at/wiki/BSEPREC)

**说明**：Determines the precision of the time-evolution algorithm, where it controls the timestep and the number of steps, and the precision of the Lanczos algorithms, where it sets the convergence threshold for the dielectric function.

| 字段 | 值 |
| --- | --- |
| 标签 | `BSEPREC` |
| 类型 | Low Medium High Accurate |
| 默认值 | Medium |

## 官方文档

Determines the precision of the [time-evolution algorithm](https://vasp.at/wiki/Category:Bethe-Salpeter_equations#Time_evolution), where it controls the timestep and the number of steps, and the precision of the [Lanczos algorithms](https://vasp.at/wiki/Category:Bethe-Salpeter_equations#Lanczos_algorithm), where it sets the convergence threshold for the dielectric function.

---

### Time-evolution algorithm

The timestep in the time-evolution calculation is inversely proportional to the maximum transition energy [OMEGAMAX](https://vasp.at/wiki/OMEGAMAX) and the number of steps is inversely proportional to the broadening [CSHIFT](https://vasp.at/wiki/CSHIFT). Depending on the BSEPREC  stable these parameters are scaled depending on the precision tag BSEPREC.

| BSEPREC | OMEGAMAX | CSHIFT |
| --- | --- | --- |
| Accurate (a) | ${ \times 4 }$ | ${ \times 1/10 }$ |
| High (h) | ${ \times 3 }$ | ${ \times 1/7.5 }$ |
| Medium (m) | ${ \times 2.5 }$ | ${ \times1/6.25 }$ |
| Low (l) | ${ \times 2 }$ | ${ \times1/5 }$ |


### Lanczos algorithm

> **Mind**: Replaces LANCZOSTHR as of version 6.5.1

The Lanczos algorithm stops once the imaginary part of the dielectric function computed in two consecutive iterations differs bellow a certain threshold for the root-mean-square, i.e. once after ${ n }$ iterations the value of

${
\mathrm{RMS}[\epsilon_n] = \sqrt{\frac{1}{N_\omega}\sum_{i=1}^{N_\omega}\left(\Im[\epsilon_n(\omega_i)]-\Im[\epsilon_{n-1}(\omega_i)]\right)^2}
 }$

is below a certain value defined by **BSEPREC**.

| BSEPREC | ${ \mathrm{RMS}[\epsilon_n] }$ |
| --- | --- |
| Accurate (a) | ${ 10^{-5} }$ |
| High (h) | ${ 10^{-4} }$ |
| Medium (m) | ${ 10^{-3} }$ |
| Low (l) | ${ 10^{-2} }$ |

To prevent the algorithm from being too slow, the number of frequencies during the convergence loop is set to ${ N_\omega }$ = INT(SQRT(NOMEGA)), where [NOMEGA](https://vasp.at/wiki/NOMEGA) is set in the [INCAR](https://vasp.at/wiki/INCAR).

### Related tag and articles

[IBSE](https://vasp.at/wiki/IBSE),
[NBANDSV](https://vasp.at/wiki/NBANDSV),
[NBANDSO](https://vasp.at/wiki/NBANDSO),
[CSHIFT](https://vasp.at/wiki/CSHIFT),
[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX)

[BSE calculations](https://vasp.at/wiki/BSE_calculations)

[Time-dependent density-functional theory calculations](https://vasp.at/wiki/Time-dependent_density-functional_theory_calculations)

[Bethe-Salpeter equations](https://vasp.at/wiki/Bethe-Salpeter_equations)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
