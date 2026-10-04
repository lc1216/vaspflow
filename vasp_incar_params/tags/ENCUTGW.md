# ENCUTGW

> 来源：[VASP Wiki · ENCUTGW](https://vasp.at/wiki/ENCUTGW)

**说明**：The tag sets the energy cutoff for the response function. It controls the basis set for the response functions in exactly the same manner as does for the orbitals.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENCUTGW` |
| 类型 | [real] |
| 默认值 | 2/3 ENCUT |

## 官方文档

The tag ENCUTGW sets the energy cutoff for the response function. It controls the basis set for the response functions
in exactly the same manner as [ENCUT](https://vasp.at/wiki/ENCUT) does for the orbitals.

- [1 FFT grid and PRECFOCK](https://vasp.at/wiki/#FFT_grid_and_PRECFOCK)

- [2 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [3 Further reading](https://vasp.at/wiki/#Further_reading)

- [4 References](https://vasp.at/wiki/#References)

---

In GW and random-phase-approximation (RPA) calculations,  storing and manipulating the response function dominates the computational work load:

${ \chi_{{\mathbf{q}}}^0 ({\mathbf{G}}, {\mathbf{G}}', \omega)=\frac{1}{\Omega} \sum_{n,n',{\mathbf{k}}}2 w_{{\mathbf{k}}}
 (f_{n'{\mathbf{k}}+{\mathbf{q}}} - f_{n{\mathbf{k}}})
\times  \frac{\langle \psi_{n{\mathbf{k}}}| e^{-i ({\mathbf{q}}+{\mathbf{G}}){\mathbf{r}}} | \psi_{n'{\mathbf{k}}+{\mathbf{q}}}\rangle
\langle \psi_{n'{\mathbf{k}}+{\mathbf{q}}}| e^{i ({\mathbf{q}}+{\mathbf{G}}'){\mathbf{r'}}} | \psi_{n{\mathbf{k}}}\rangle}
 { \epsilon_{n'{\mathbf{k}}+{\mathbf{q}}}-\epsilon_{n{\mathbf{k}}} -  \omega - i \eta }.  }$

ENCUTGW  controls how many ${ \mathbf{G} }$ vectors are included in the
the response function ${ \chi_{{\mathbf{q}}}^0 ({\mathbf{G}}, {\mathbf{G}}', \omega) }$.


> **Mind**: More details on how the infinite basis set limit is extrapolated in RPA/ACFDT can be found here.

For quasiparticle (QP) bandgaps, it is sometimes possible to set ENCUTGW to values between 150 to 200 eV, and even 100 eV can yield
gaps that are accurate to within a few tens of an eV for main group elements. Be aware, however, that the absolute values of the QP energies depend inverse proportionally on the number of plane waves. Thus, the convergence of absolute QP energies is very slow, although QP gaps might seem converged.

The recommended procedure to obtain accurate QP energies is discussed in the reference below. Specifically,  for reference type calculations we recommend the following procedure:

- Use the default for ENCUTGW, or even decrease ENCUTGW to half the value of [ENCUT](https://vasp.at/wiki/ENCUT).

- Calculate all orbitals that the plane-wave basis set allows to calculate. This number can be determined by searching for "maximum number of plane-waves" in the ground-state DFT [OUTCAR](https://vasp.at/wiki/OUTCAR) file, and setting [NBANDS](https://vasp.at/wiki/NBANDS) to this value.

- Increase [ENCUT](https://vasp.at/wiki/ENCUT) systematically and plot the QP energies versus the number of plane-wave coefficients, which equals the number of orbitals. This means ENCUTGW and [NBANDS](https://vasp.at/wiki/NBANDS) increase as [ENCUT](https://vasp.at/wiki/ENCUT) increases.

This procedure can be carried out using few k points. Other commonly applied methods can yield less accurate results and are not considered to be reliable.

### FFT grid and PRECFOCK

The [PRECFOCK](https://vasp.at/wiki/PRECFOCK) tag determines the fast Fourier transformation (FFT) grid in all GW (and Hartree-Fock) related routines. For small systems, the computational time is often dominated by FFT operations. Therefore, the [PRECFOCK](https://vasp.at/wiki/PRECFOCK) tag can have a significant impact on the compute time for QP calculations. For large systems, the FFT's usually do not dominate the computational workload, and savings are expected to be small for [PRECFOCK](https://vasp.at/wiki/PRECFOCK) = *fast*.
QP shifts are usually not very sensitive to the setting of [PRECFOCK](https://vasp.at/wiki/PRECFOCK) and therefore there is no harm in setting [PRECFOCK](https://vasp.at/wiki/PRECFOCK) = *fast*), whereas for RPA calculations we recommend to set [PRECFOCK](https://vasp.at/wiki/PRECFOCK) = *normal* to avoid numerical errors.

### Related tags and articles

[PRECFOCK](https://vasp.at/wiki/PRECFOCK),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENCUTGWSOFT](https://vasp.at/wiki/ENCUTGWSOFT),
[GW calculations](https://vasp.at/wiki/GW_calculations),
[Basis set convergence](https://vasp.at/wiki/ACFDT/RPA_calculations#Basis_set_convergence)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ENCUTGW%22_incategory:%22Examples%22)

### Further reading

- Generally, QP energies converge like one over the number of orbitals and one over the number of plane waves in the response function. For basis set converged calculations, we recommend using the strategies outlined in Ref. [[2]](https://vasp.at/wiki/#cite_note-klimes:prb:14-2), which contains a comprehensive study of the performance of the convergence of GW calculations.

### References

---

- [↑](https://vasp.at/wiki/#cite_ref-harl:prb:08_1-0) [J. Harl and G. Kresse, Phys. Rev. B **77**, 045136 (2008).](https://doi.org/10.1103/PhysRevB.77.045136)

- [↑](https://vasp.at/wiki/#cite_ref-klimes:prb:14_2-0) [J. Klimeš, M. Kaltak, and G. Kresse, Phys. Rev. B **90**, 075125 (2014).](https://doi.org/10.1103/PhysRevB.90.075125)

---

分类：GW、INCAR tag、Many-body perturbation theory
