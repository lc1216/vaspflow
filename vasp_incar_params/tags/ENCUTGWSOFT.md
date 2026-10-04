# ENCUTGWSOFT

> 来源：[VASP Wiki · ENCUTGWSOFT](https://vasp.at/wiki/ENCUTGWSOFT)

**说明**：Descprition: The flag sets the energy cutoff for the response function, such that it allows to truncate the Coulomb kernel slowly between the energy specified by and using a cosine window function.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENCUTGWSOFT` |
| 类型 | [real] |
| 默认值 | ENCUTGW \times 0.8 for ALGO = ACFDT = ENCUTGW \times 0.8 as of VASP.6.3 = ENCUTGW else Important: For vasp.6.3 and later releases ENCUTGWSOFT always defaults to ENCUTGW \times 0.8 . Descprition: The flag ENCUTGWSOFT sets the energy cutoff for the response function, such that it allows to truncate the Coulomb kernel slowly between the energy spe |
| 默认值条件 | for ACFDT → $\times 0.8$ |

## 官方文档

| Default: ENCUTGWSOFT | = ENCUTGW${ \times 0.8 }$ | for ALGO=ACFDT |
| --- | --- | --- |
|  | = ENCUTGW${ \times 0.8 }$ | as of VASP.6.3 |
|  | = ENCUTGW | else |

> **Important**: For vasp.6.3 and later releases ENCUTGWSOFT always defaults to ENCUTGW${ \times 0.8 }$.

Descprition: The flag ENCUTGWSOFT sets the energy cutoff for the response function, such that it allows to truncate the Coulomb kernel slowly between the energy
specified by ENCUTGWSOFT and [ENCUTGW](https://vasp.at/wiki/ENCUTGW) using a cosine window function.

---

RPA/ACFDT correlation energies converge very slowly with respect to ${ \mathbf{G}_{\rm max } }$.
Thus VASP automatically extrapolates to the infinite basis set limit using a linear regression to the equation: [[1]](https://vasp.at/wiki/#cite_note-harl:2008-1)[[2]](https://vasp.at/wiki/#cite_note-harl:2010-2)[[3]](https://vasp.at/wiki/#cite_note-klimes:2014-3)

${ E_{\mathrm{c}}({\mathbf{G}})=E_{\mathrm{c}}(\infty)+\frac{A}{{\mathbf{G}}^3} }$.

This  usually leads to much smoother energy-volume curves in [ACFDT calculations](https://vasp.at/wiki/ACFDT_calculations) and [MP2 calculations](https://vasp.at/wiki/MP2_calculations).
The modified Coulomb kernel is in this case:
${ v_{G} = \frac{4 \pi e^2} {G^2} \frac{1}{2} \left( 1 + \cos \left( \pi \, \frac{ \frac{\hbar^{2} G^2 }{2 m_e} - \mathrm{ ENCUTGWSOFT} }{ \mathrm{ENCUTGW} -  \mathrm{ENCUTGWSOFT}} \right) \right)
\qquad \mbox{for} \quad  \frac{\hbar^2 G^2 }{2 m_e} >  \mathrm{ENCUTGWSOFT} }$

If [LSCK](https://vasp.at/wiki/LSCK) is set to .TRUE., the squeezed Coulomb kernel is used instead of the cosine window:[[4]](https://vasp.at/wiki/#cite_note-riemelmoser:jcp:2020-4)

${ v_{G} = 4 \pi e^2 \frac{
(G_{max}-G_{min})(G_{max}-G)
}{
(G_{min}^2 - G(2G_{min}-G_{max}))^2
}
\qquad \mbox{for} \quad  \mathrm{ENCUTGWSOFT}=\frac{\hbar^2G_{min}^2}{2m_e}<\frac{\hbar^2 G^2}{2m_e}<\frac{\hbar^2G_{max}^2}{2m_e}=\mathrm{ENCUTGW} }$

This kernel *squeezes* contributions from large wave vectors ${ G>G_{max} }$ into the window given by ENCUTGWSOFT.
For GW type calculations the squeezed Coulomb kernel was the default (when ENCUTGWSOFT was set in the INCAR file) before version vasp.6.3, but
in newer releases the code always defaults to a smoothed Coulomb kernel (both for GW and RPA type calculations). If one desires to recover the behavior
of vasp.6.2 and older versions, [LSCK](https://vasp.at/wiki/LSCK)=.TRUE. must be set in the INCAR file for GW type calculations if ENCUTGWSOFT is set in the INCAR file.

> **Mind**: The infinite basis set limit extrapolation for RPA/ACFDT is described in more detail here.

### Related tags and articles

[PRECFOCK](https://vasp.at/wiki/PRECFOCK),
[ENCUT](https://vasp.at/wiki/ENCUT),
[ENCUTGW](https://vasp.at/wiki/ENCUTGW),
[GW calculations](https://vasp.at/wiki/GW_calculations),
[LSCK](https://vasp.at/wiki/LSCK),
[RPA/ACFDT basis set convergence](https://vasp.at/wiki/ACFDT/RPA_calculations#Basis_set_convergence),
[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ENCUTGWSOFT%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-harl:2008_1-0) [J. Harl and G. Kresse, Phys. Rev. B **77**, 045136 (2008).](https://doi.org/10.1103/PhysRevB.81.115126)

- [↑](https://vasp.at/wiki/#cite_ref-harl:2010_2-0) [J. Harl, L. Schimka, and G. Kresse, Phys. Rev. B **81**, 115126 (2010).](https://doi.org/10.1103/PhysRevB.81.115126)

- [↑](https://vasp.at/wiki/#cite_ref-klimes:2014_3-0) [J. Klimeš, M. Kaltak, and G. Kresse, Phys. Rev. B **90**, 075125 (2014).](https://doi.org/10.1103/PhysRevB.90.075125)

- [↑](https://vasp.at/wiki/#cite_ref-riemelmoser:jcp:2020_4-0) [S. Riemelmoser, M. Kaltak, and G. Kresse, J. Chem. Phys. **152(13)**, 134103 (2020).](https://doi.org/10.1063/5.0002246)

---

分类：GW、INCAR tag、Many-body perturbation theory
