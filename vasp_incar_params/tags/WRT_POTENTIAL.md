# WRT POTENTIAL

> 来源：[VASP Wiki · WRT POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL)

**说明**：Select which component of the local potential to be written as a post-processing step.

| 字段 | 值 |
| --- | --- |
| 标签 | `WRT POTENTIAL` |
| 类型 | string |
| 默认值 | None |

## 官方文档

Select which component of the local potential to be written as a post-processing step.

---

WRT_POTENTIAL can select one or multiple local potentials on the real-space grid in the unit cell to be written, e.g.,

```
```

or

```
 WRT_POTENTIAL = hartree ionic
```

The output is written to [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) and can be accessed either by [py4vasp](https://vasp.at/py4vasp/latest/index.html) or HDF5 command-line tools (h5ls, h5dump).

```
  import py4vasp as pv
  calc = pv.Calculation.from_path(".")
  pot_dict = calc.potential.read("total")
```

The above allows the creation of a Python dictionary with the potential data.

```
 h5ls -r vaspout.h5
```

The above shows the table of contents of [vaspout.h5](https://vasp.at/wiki/Vaspout.h5). Depending on the keywords specified with WRT_POTENTIAL and the system it yields

```
 /results/potential       Group
 /results/potential/grid  Dataset {3}
 /results/potential/hartree Dataset {1, 24, 24, 24}
 /results/potential/ionic Dataset {1, 24, 24, 24}
 /results/potential/total Dataset {4, 24, 24, 24}
 /results/potential/xc    Dataset {4, 24, 24, 24}
```

The grid density can be increased by choosing a higher value for [ENCUT](https://vasp.at/wiki/ENCUT) or explicitly by [NGXF](https://vasp.at/wiki/NGXF), [NGYF](https://vasp.at/wiki/NGYF), [NGZF](https://vasp.at/wiki/NGZF).

The first dimension of the datasets in /results/potential is 1 for nonmagnetic calculation, 2 for spin-polarized calculation, and 4 for noncollinear calculations. In case the potential is scalar, i.e., has no B-field-like contribution that couples to the magnetization, only the 1st component exists. Hence, for *hartree* and *ionic*, the first dimension is 1. The components for the magnetic calculations correspond to the spinor representation with the scalar potential in the first component and the B-field in the second ([ISPIN](https://vasp.at/wiki/ISPIN)=2) or ${ B_1 }$, ${ B_2 }$ and ${ B_3 }$ in the 2nd, 3rd and 4th component ([LNONCOLLINEAR](https://vasp.at/wiki/LNONCOLLINEAR)=T) in the basis of Pauli matrices ${ \{\sigma_1 }$, ${ \sigma_2 }$, ${ \mathbf{\sigma}_3\} }$ given by [SAXIS](https://vasp.at/wiki/SAXIS).

> **Mind**: As a convention, the ${ \mathbf{G}{{=}}0 }$ component in reciprocal-space representations of both, the Hartree and ionic, potentials are set to zero. This implies that considering the sum of the Hartree and ionic potentials is more meaningful to visualize than either potential individually.

WRT_POTENTIAL can be run as a post-processing step by restarting from a converged [CHGCAR](https://vasp.at/wiki/CHGCAR) and setting [ALGO](https://vasp.at/wiki/ALGO)=None. It is available for VASP >= 6.4.3.

- [1 Options to select](https://vasp.at/wiki/#Options_to_select)

- [1.1 total](https://vasp.at/wiki/#total)

- [1.2 hartree](https://vasp.at/wiki/#hartree)

- [1.3 ionic](https://vasp.at/wiki/#ionic)

- [1.4 xc](https://vasp.at/wiki/#xc)

- [1.5 xcmu](https://vasp.at/wiki/#xcmu)

- [2 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

### Options to select

#### total

${
V_{\text{total}}(\mathbf{r}) + B_{\text{total}}(\mathbf{r}) =
V_{\text{ionic}}(\mathbf{r}) + V_{\text{hartree}}(\mathbf{r})+
V_{\text{xc}}(\mathbf{r}) + B_{\text{xc}}(\mathbf{r})
 }$

The output is written to `/results/potential/total`, as well as [LOCPOT](https://vasp.at/wiki/LOCPOT).

#### hartree

${
V_{\text{hartree}}(\mathbf{r}) = \int \frac{n(\mathbf{r'})}{|\mathbf{r}-\mathbf{r'}|}d\mathbf{r'}
 }$

The output is written to `/results/potential/hartree`.

#### ionic

${ V_{\text{ionic}}(\mathbf{r}) }$ as mimicked by the pseudopotentials of the [PAW method](https://vasp.at/wiki/Projector-augmented-wave_formalism). The output is written to `/results/potential/ionic`.

#### xc

${
V_{\text{xc}}(\mathbf{r}) + B_{\text{xc}}(\mathbf{r})
 }$ as defined by the selected [exchange-correlation functional](https://vasp.at/wiki/Exchange-correlation_functional). The output is written to `/results/potential/xc`.

> **Mind**: This only corresponds to the (semi-)local functionals, i.e., LDA, GGA, non-local vdW-DF functionals, and does not account for either the potential ${ \mu }$ associated with the kinetic energy density in METAGGA or the nonlocal Fock exchange considered in hybrid functionals.

#### xcmu

${
\mu_{\text{xc}}(\mathbf{r}) + \mathbf{\mu}_{m,\text{xc}}(\mathbf{r})
 }$ is the scalar and magnetic contribution of the [metaGGA](https://vasp.at/wiki/METAGGA) potential associated to the kinetic-energy density as defined by the selected [exchange-correlation functional](https://vasp.at/wiki/Exchange-correlation_functional). The output is written to `/results/potential/xcmu`.

This option requires a ${ \tau }$-dependent functional. If the selected [exchange-correlation functional](https://vasp.at/wiki/Exchange-correlation_functional) does not depend on the kinetic-energy density, VASP issues a warning and no `xcmu` dataset is written.

`xcmu` is the potential as it enters the Hamiltonian, in units of eV ${ \AA^2 }$, and not the dimensionless functional derivative ${ \partial e_{\text{xc}}/\partial\tau }$. The two differ by the factor ${ \hbar^2/2m_e = 3.8100199 }$ eV ${ \AA^2 }$ that turns the functional derivative into the coefficient multiplying ${ \nabla }$ in ${ \nabla\cdot(\mu\nabla) }$.

### Related tags and articles

[LVACPOTAV](https://vasp.at/wiki/LVACPOTAV),
[LVTOT](https://vasp.at/wiki/LVTOT),
[LVHAR](https://vasp.at/wiki/LVHAR),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[ENCUT](https://vasp.at/wiki/ENCUT), [NGXF](https://vasp.at/wiki/NGXF), [NGYF](https://vasp.at/wiki/NGYF), [NGZF](https://vasp.at/wiki/NGZF),
[WRT_DENSITY](https://vasp.at/wiki/WRT_DENSITY)

---

分类：Electronic ground-state properties、Electrostatics、INCAR tag、Potential
