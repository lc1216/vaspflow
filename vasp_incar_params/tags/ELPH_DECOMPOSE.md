# ELPH DECOMPOSE

> 来源：[VASP Wiki · ELPH DECOMPOSE](https://vasp.at/wiki/ELPH_DECOMPOSE)

**说明**：Chooses which contributions to include in the computation of the electron-phonon matrix elements.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH DECOMPOSE` |
| 类型 | [string] |
| 默认值 | VDPR |

## 官方文档

Chooses which contributions to include in the computation of the electron-phonon matrix elements.

> **Mind**: Available as of VASP 6.5.0

---

The electron-phonon matrix element can be formulated in the [projector-augmented-wave (PAW) method](https://vasp.at/wiki/Projector-augmented-wave_formalism) in terms of individual contributions[[1]](https://vasp.at/wiki/#cite_note-engel:prb:2022-1).
Each contribution can be included by specifying the associated letter in ELPH_DECOMPOSE.
We suggest two different combinations to define matrix elements:


This is the de-facto standard definition of the electron-phonon matrix element expressed in the language of the PAW method. The AE matrix element can be used in the framework of many-body perturbation theory without any further restrictions. It should also be used if one is not interested in the final observables, but in the values of the matrix elements themselves, for example, to study scattering channels.

`ELPH_DECOMPOSE = VDQ` - "Pseudo" (PS) matrix element[[1]](https://vasp.at/wiki/#cite_note-engel:prb:2022-1)[[3]](https://vasp.at/wiki/#cite_note-engel:prb:2020-3)

This matrix element arises naturally from the PAW formulation of the phonon-induced band-structure renormalization in the adiabatic Rayleigh-Schrödinger perturbation theory. It is only really well-defined in this particular context. However, when using the PS matrix element instead of the AE matrix element, the electron self-energy converges much faster with respect to the number of intermediate states. Despite its definition from an adiabatic theory, we recommend to use the PS matrix element also to compute the [non-adiabatic band-structure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)[[1]](https://vasp.at/wiki/#cite_note-engel:prb:2022-1). In our experience, the PS matrix element is furthermore well suited to perform [transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering), since the difference between AE and PS matrix elements is small for scattering processes close to the Fermi edge. In any case, it is always recommended to compare observables computed with the PS matrix elements against the same observables computed with the AE matrix elements.

### Available contributions

V - Derivative of pseudopotential, ${ \tilde{v} }$

${
    g^{(\text{V})}_{m \mathbf{k}', n \mathbf{k}, a}
    \equiv
    \langle
        \tilde{\psi}_{m \mathbf{k}'} |
        \frac{\partial \tilde{v}}{\partial u_{a}} |
        \tilde{\psi}_{n \mathbf{k}}
    \rangle
 }$

This term is the pure plane-wave contribution to the total PAW matrix element. If the PAW augmentation region were vanishingly small, this would be the sole contribution.

D - Derivative of PAW strength parameters, ${ D_{a, ij} }$

${
    g^{(\text{D})}_{m \mathbf{k}', n \mathbf{k}, a}
    \equiv
    \sum_{bij}
    \langle
        \tilde{\psi}_{m \mathbf{k}'} |
        \tilde{p}_{b i}
    \rangle
    \frac{\partial D_{b, ij}}{\partial u_{a}}
    \langle
        \tilde{p}_{b j} |
        \tilde{\psi}_{n \mathbf{k}}
    \rangle
 }$

This contribution stems from the PAW treatment of the electronic Hamiltonian. It is of the same nature as ${ g^{(\text{V})} }$ but is treated in the local basis inside the augmentation region. For a detailed discussion of the PAW strength parameters, we refer to Ref. [[4]](https://vasp.at/wiki/#cite_note-kresse:prb:99-4).

P - Derivative of PAW projectors, ${ |\tilde{p}_{ai}\rangle }$

${
    \begin{split}
        g^{(\text{P})}_{m \mathbf{k}', n \mathbf{k}, a}
        & \equiv
        \sum_{ij}
        \langle
            \tilde{\psi}_{m \mathbf{k}'} |
            \frac{\partial \tilde{p}_{a i}}{\partial u_{a}}
        \rangle
        (
            D_{a, ij} - \varepsilon_{n \mathbf{k}} Q_{a, ij}
        )
        \langle
            \tilde{p}_{a j} |
            \tilde{\psi}_{n \mathbf{k}}
        \rangle
        \\ & +
        \sum_{ij}
        \langle
            \tilde{\psi}_{m \mathbf{k}'} |
            \tilde{p}_{a i}
        \rangle
        (
            D_{a, ij} - \varepsilon_{m \mathbf{k}'} Q_{a, ij}
        )
        \langle
            \frac{\partial \tilde{p}_{a j}}{\partial u_{a}} |
            \tilde{\psi}_{n \mathbf{k}}
        \rangle
    \end{split}
 }$

R - Derivative of PAW partial waves, ${ |\phi_{ai}\rangle }$ and ${ |\tilde{\phi}_{ai}\rangle }$

${
    g^{(\text{R})}_{m \mathbf{k}', n \mathbf{k}, a}
    \equiv
    (\varepsilon_{n \mathbf{k}} - \varepsilon_{m \mathbf{k}'})
    \sum_{ij}
    \langle
        \tilde{\psi}_{m \mathbf{k}'} |
        \tilde{p}_{a i}
    \rangle
    R_{a, ij}
    \langle
        \tilde{p}_{a j} |
        \tilde{\psi}_{n \mathbf{k}}
    \rangle
 }$

with ${
	R_{a, ij}
	\equiv
	\langle
        \phi_{a i} |
        \frac{\partial \phi_{a j}}{\partial u_{a}}
    \rangle -
	\langle
        \tilde{\phi}_{a i} |
        \frac{\partial \tilde{\phi}_{a j}}{\partial u_{a}}
    \rangle
 }$

Q - Derivative of PAW projectors, ${ |\tilde{p}_{ai}\rangle }$ (different eigenvalues)

${
    \begin{split}
        g^{(\text{Q})}_{m \mathbf{k}', n \mathbf{k}, a}
        & \equiv
        \sum_{ij}
        \langle
            \tilde{\psi}_{m \mathbf{k}'} |
            \frac{\partial \tilde{p}_{a i}}{\partial u_{a}}
        \rangle
        (
            D_{a, ij} - \varepsilon_{n \mathbf{k}} Q_{a, ij}
        )
        \langle
            \tilde{p}_{a j} |
            \tilde{\psi}_{n \mathbf{k}}
        \rangle
        \\ & +
        \sum_{ij}
        \langle
            \tilde{\psi}_{m \mathbf{k}'} |
            \tilde{p}_{a i}
        \rangle
        (
            D_{a, ij} - \varepsilon_{n \mathbf{k}} Q_{a, ij}
        )
        \langle
            \frac{\partial \tilde{p}_{a j}}{\partial u_{a}} |
            \tilde{\psi}_{n \mathbf{k}}
        \rangle
    \end{split}
 }$

This contribution is very similar to ${ g^{(\text{P})} }$. The only difference is in the Kohn-Sham eigenvalues. While ${ g^{(\text{P})} }$ uses the eigenvalues of both the initial and final state (so ${ \varepsilon_{n \mathbf{k}} }$ and ${ \varepsilon_{m \mathbf{k}'} }$), ${ g^{(\text{Q})} }$ only uses the eigenvalues of the initial state (${ \varepsilon_{n \mathbf{k}} }$).

### Related tags and articles

- [Projector-augmented-wave formalism](https://vasp.at/wiki/Projector-augmented-wave_formalism)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

- [ELPH_DRIVER](https://vasp.at/wiki/ELPH_DRIVER)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-0) [b](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-1) [c](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-2) [d](https://vasp.at/wiki/#cite_ref-engel:prb:2022_1-3) [M. Engel, H. Miranda, L. Chaput, A. Togo, C. Verdi, M. Marsman, and G. Kresse, *Zero-point renormalization of the band gap of semiconductors and insulators using the projector augmented wave method*, Phys. Rev. B **106**, 094316 (2022).](https://link.aps.org/doi/10.1103/PhysRevB.106.094316)

- [↑](https://vasp.at/wiki/#cite_ref-chaput:prb:2019_2-0) [L. Chaput, A. Togo, and I. Tanaka, *Finite-displacement computation of the electron-phonon interaction within the projector augmented-wave method*, Phys. Rev. B **100**, 174304 (2019).](https://doi.org/10.1103/PhysRevB.100.174304)

- [↑](https://vasp.at/wiki/#cite_ref-engel:prb:2020_3-0) [M. Engel, M. Marsman, C. Franchini, and G. Kresse, *Electron-phonon interactions using the projector augmented-wave method and Wannier functions*, Phys. Rev. B **101**, 184302 (2020).](https://doi.org/10.1103/PhysRevB.101.184302)

- [↑](https://vasp.at/wiki/#cite_ref-kresse:prb:99_4-0) [I. G. Kresse and D. Joubert, Phys. Rev. B **59**, 1758 (1999).](https://doi.org/10.1103/PhysRevB.59.1758)

---

分类：Electron-phonon_interactions、INCAR tag
