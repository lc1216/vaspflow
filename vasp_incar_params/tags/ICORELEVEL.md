# ICORELEVEL

> 来源：[VASP Wiki · ICORELEVEL](https://vasp.at/wiki/ICORELEVEL)

**说明**：controls whether the core energies are explicitly calculated or not and how they are calculated.

| 字段 | 值 |
| --- | --- |
| 标签 | `ICORELEVEL` |
| 类型 | 0 1 2 |
| 默认值 | 0 |

## 官方文档

ICORELEVEL controls whether the core energies are explicitly calculated or not and how they are calculated.

---

The binding energy of core electrons ${ E_{CL} }$ is given as

${ E_{CL} = E(n_{c}-1) - E(n_{c}) }$.

Here, ${ E(n_{c}) }$ is the energy from a standard density-functional calculation in which the number of core electrons corresponds to the unexcited ground state. ${ E(n_{c}-1) }$ is the energy of a calculation where one electron is removed from the core of one particular atom and added to the valence or conduction band.

The core-level binding energies can be calculated either in the initial-state approximation or the final-state approximation. In the initial-state approximation, a core electron is removed from the core states and added to the valence/conduction bands but no change of the potential (by e.g. relaxation of the valence electrons) is allowed. The core-level binding energy can then be directly calculated by the Kohn-Sham eigenvalues[[1]](https://vasp.at/wiki/#cite_note-koehler:prb:04-1)[[2]](https://vasp.at/wiki/#cite_note-lizzit:prb:2001-2) of the core level ${ \epsilon_{c} }$ and the Fermi energy ${ \epsilon_{F} }$

${ E_{CL}^{\mathrm{i}}=\epsilon_{c} - \epsilon_{F} }$.

In the final-state approximation, the electrons (valence electrons in the frozen-core approximation) are allowed to relax, so that the local hole is screened. In other words, a fully self-consistent electronic calculation is carried out with a core hole and an additional electron in the valence/conduction bands.

The following options are available in VASP:


- ICORELEVEL=1: The initial-state approximation is used. This just involves recalculating the KS eigenvalues of the core states

after a self-consistent calculation of the valence charge density. ICORELEVEL=1 is a little bit more involved than the calculations using
[LVTOT](https://vasp.at/wiki/LVTOT)=*.TRUE.*, since the Kohn-Sham energy of each core state is recalculated. This adds very little extra cost to the calculations. Usually,
the shifts correspond very closely to the change of the electrostatic potential at the lattice sites (calculated using [LVTOT](https://vasp.at/wiki/LVTOT)=*.TRUE.*).

- ICORELEVEL=2: The final-state approximation is used. Electrons are removed from the core and placed into the valence (effectively increasing [NELECT](https://vasp.at/wiki/NELECT)). The VASP implementation excites all selected core electrons for

all atoms of one species. The species, as well as the selected electrons, are specified using

```
CLNT = species
CLN =  main quantum number of excited core electron
CLL =  l quantum number of excited core electron
CLZ =  electron count
```

The electron count [CLZ](https://vasp.at/wiki/CLZ) specifies how many electrons are excited
from the core. Usually, 1 or 0.5 (Slater's transition state) are sensible choices.
[CLNT](https://vasp.at/wiki/CLNT) selects for which species in the [POTCAR](https://vasp.at/wiki/POTCAR) file the electrons
are excited. Usually one would like to excite the electrons for
only one atom, this requires changing the [POSCAR](https://vasp.at/wiki/POSCAR) and [POTCAR](https://vasp.at/wiki/POTCAR) file,
such that the selected atom corresponds to one species in the [POTCAR](https://vasp.at/wiki/POTCAR) file.
i.e. if the calculation invokes a supercell with 64 atoms of one type,
the selected atom needs to be singled out, and the [POSCAR](https://vasp.at/wiki/POSCAR) file will
then contain 63 "standard"  atoms as well as one special  species,
at which the excited core hole will be placed
(the [POTCAR](https://vasp.at/wiki/POTCAR) file will hold two identical PAW datasets in this case).

Several caveats apply to this mode.
First, the excited electron is always spherical and multipole splittings
are not available. Second, the other core electrons are not allowed
to relax, which might cause a slight error in the calculated
energies.
Third, absolute energies are not meaningful, since VASP usually
reports valence energies only. Only relative
shifts of the core electron binding energies are relevant
(in some cases, the VASP total energies might become even positive).

- [1 Super-cell core-hole method](https://vasp.at/wiki/#Super-cell_core-hole_method)

- [2 Bethe-Salpeter equation for XAS](https://vasp.at/wiki/#Bethe-Salpeter_equation_for_XAS)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

### Super-cell core-hole method

ICORELEVEL=2 and its related tags are necessary for the calculation of [X-ray absorption spectra](https://vasp.at/wiki/XAS_theory) (XAS) using the super-cell core-hole method.

A description of how to set up super-cell core-hole calculations is given in this [article](https://vasp.at/wiki/SCH_calculations).

A tutorial for the calculation of XAS is given in this [article](https://vasp.at/wiki/XAS_-_Tutorial).

### Bethe-Salpeter equation for XAS

ICORELEVEL=2 is required for the calculation of [XAS](https://vasp.at/wiki/XAS) using the Bethe-Salpeter equation.

A description of how to set up a BSE calculation for XAS is given in this [article](https://vasp.at/wiki/Bethe-Salpeter_equation_for_core_excitations). There is also an accompanying [theory page](https://vasp.at/wiki/Supercell_core-hole_theory).

### Related tags and articles

[CLNT](https://vasp.at/wiki/CLNT), [CLN](https://vasp.at/wiki/CLN), [CLL](https://vasp.at/wiki/CLL), [CLZ](https://vasp.at/wiki/CLZ), [CH_LSPEC](https://vasp.at/wiki/CH_LSPEC), [CH_SIGMA](https://vasp.at/wiki/CH_SIGMA), [CH_NEDOS](https://vasp.at/wiki/CH_NEDOS),
[ALGO](https://vasp.at/wiki/ALGO),
[LADDER](https://vasp.at/wiki/LADDER),
[LHARTREE](https://vasp.at/wiki/LHARTREE),
[NBANDSV](https://vasp.at/wiki/NBANDSV),
[NBANDSO](https://vasp.at/wiki/NBANDSO),
[OMEGAMAX](https://vasp.at/wiki/OMEGAMAX),
[ANTIRES](https://vasp.at/wiki/ANTIRES)

[Bethe-Salpeter equation for core excitations](https://vasp.at/wiki/Bethe-Salpeter_equation_for_core_excitations)
[Supercell core-hole calculations](https://vasp.at/wiki/Supercell_core-hole_calculations)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ICORELEVEL%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-koehler:prb:04_1-0) [L. Köhler and G. Kresse, Phys. Rev. B **70**, 165405 (2004).](https://doi.org/10.1103/PhysRevB.70.165405)

- [↑](https://vasp.at/wiki/#cite_ref-lizzit:prb:2001_2-0) [S. Lizzit, A. Baraldi, A. Groso, K. Reuter, M. V. Ganduglia-Pirovano, C. Stampfl, M. Scheffler, M. Stichler, C. Keller, W. Wurth, and D. Menzel, Phys. Rev. B **63**, 205419 (2001).](https://doi.org/10.1103/PhysRevB.63.205419)

---

---

分类：Dielectric properties、INCAR tag、Linear response、XAS
