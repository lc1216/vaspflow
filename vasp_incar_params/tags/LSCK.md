# LSCK

> 来源：[VASP Wiki · LSCK](https://vasp.at/wiki/LSCK)

**说明**：.True. switches on the squeezed Coulomb kernel. If is set to.TRUE., the squeezed Coulomb kernel is used instead of the cosine window :

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCK` |
| 类型 | [logical] |
| 默认值 | .FALSE. Important: Up to vasp.6.2, the default was LSCK = .TRUE. |

## 官方文档

If LSCK is set to .TRUE., the squeezed Coulomb kernel is used instead of the [cosine window](https://vasp.at/wiki/ENCUTGWSOFT) [[1]](https://vasp.at/wiki/#cite_note-riemelmoser:jcp:2020-1):

${ v_{G} = 4 \pi e^2 \frac{
(G_{max}-G_{min})(G_{max}-G)
}{
(G_{min}^2 - G(2G_{min}-G_{max}))^2
}
\qquad \mbox{for} \quad  \mathrm{ENCUTGWSOFT}=\frac{\hbar^2G_{min}^2}{2m_e}<\frac{\hbar^2 G^2}{2m_e}<\frac{\hbar^2G_{max}^2}{2m_e}=\mathrm{ENCUTGW} }$

This kernel 'squeezes' the contributions from large wave vectors ${ G>G_{max} }$ into the window given by [ENCUTGWSOFT](https://vasp.at/wiki/ENCUTGWSOFT). Effectively, this extrapolates the random-phase-approximation–correlation energy to the [ENCUTGW](https://vasp.at/wiki/ENCUTGW) ${ \to \infty }$ limit, assuming that the basis-set-incompleteness error falls off as ${ 1/ }$[ENCUTGW](https://vasp.at/wiki/ENCUTGW)${ ^{3/2} }$.

### Related tags and articles

[ENCUTGW](https://vasp.at/wiki/ENCUTGW),
[GW calculations](https://vasp.at/wiki/GW_calculations)
[ACFDT/RPA calculations](https://vasp.at/wiki/ACFDT/RPA_calculations)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSCK%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-riemelmoser:jcp:2020_1-0) [S. Riemelmoser, M. Kaltak, and G. Kresse, J. Chem. Phys. **152(13)**, 134103 (2020).](https://doi.org/10.1063/5.0002246)

---

分类：ACFDT、GW、INCAR tag、Many-body perturbation theory
