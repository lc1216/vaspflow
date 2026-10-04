# LMODELHF

> 来源：[VASP Wiki · LMODELHF](https://vasp.at/wiki/LMODELHF)

**说明**：selects dielectric-dependent range-separated hybrid functionals with and for the exact Hartree-Fock exchange at long- and short-range, respectively.

| 字段 | 值 |
| --- | --- |
| 标签 | `LMODELHF` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LMODELHF selects dielectric-dependent range-separated hybrid functionals with [AEXX](https://vasp.at/wiki/AEXX) and [BEXX](https://vasp.at/wiki/BEXX) for the exact Hartree-Fock exchange at long- and short-range, respectively.

---


${ E_{\mathrm{xc}}^{\mathrm{hybrid}}=a_{\mathrm{SR}} E_{\mathrm{x,SR}}^{\mathrm{HF}}(\mu) + a_{\mathrm{LR}} E_{\mathrm{x,LR}}^{\mathrm{HF}}(\mu) + (1-a_{\mathrm{SR}})E_{\mathrm{x,SR}}^{\mathrm{SL}}(\mu) + (1-a_{\mathrm{LR}})E_{\mathrm{x,LR}}^{\mathrm{SL}}(\mu) + E_{\mathrm{c}}^{\mathrm{SL}} }$

where

- ${ a_{\mathrm{SR}} }$ ([BEXX](https://vasp.at/wiki/BEXX)) and ${ a_{\mathrm{LR}} }$ ([AEXX](https://vasp.at/wiki/AEXX)) are the **mixing parameters (fraction of HF exchange) at short and long range**, respectively.

- ${ \mu }$ ([HFSCREEN](https://vasp.at/wiki/HFSCREEN)) is the **screening parameter** that determines the separation between short range (SR) and long range (LR).

Examples of such functionals are those proposed in Refs. [[1]](https://vasp.at/wiki/#cite_note-skone:prb:2016-1)[[2]](https://vasp.at/wiki/#cite_note-chen2018nonempirical-2)[[3]](https://vasp.at/wiki/#cite_note-cui2018doubly-3). These hybrid functionals are based on a common model for the dielectric function, but differ in the way how the range-separation parameters are obtained from first-principles calculations. Their connection and performance have been discussed for instance in Ref. [[4]](https://vasp.at/wiki/#cite_note-liu2019assessing-4). In principle,
they can be considered to be a smartly constructed approximation to COH-SEX (local Coulomb hole plus screened exchange),
albeit fulfilling many important constraints that the exact exchange correlation functional must observe.

The corresponding functional has been available in VASP since VASP.5.2 released in 2009 (before the two publications), although the gradient contribution had been erroneously implemented in all VASP.5 releases and is only correct in VASP.6. The related bug fix has been made available by the authors of Ref. [[3]](https://vasp.at/wiki/#cite_note-cui2018doubly-3). The nonlocal exchange part of the functional has also been used and documented in Ref. [[5]](https://vasp.at/wiki/#cite_note-bokdam:scr:2016-5) and is covered in [Improving the dielectric function](https://vasp.at/wiki/Improving_the_dielectric_function).

An example of tags to specify in the [INCAR](https://vasp.at/wiki/INCAR) file is given for the DD-RSH-CAM functional:[[2]](https://vasp.at/wiki/#cite_note-chen2018nonempirical-2)[[3]](https://vasp.at/wiki/#cite_note-cui2018doubly-3)

```
LHFCALC = .TRUE.
LMODELHF = .TRUE.
AEXX = $ \varepsilon_{\infty}^{-1} $
BEXX = 1.0   #The default value. Available since VASP.6.6.0.
HFSCREEN = $ \mu $
GGA = PE
```

where ${ \varepsilon_{\infty}^{-1} }$ is the inverse dielectric constant and ${ \mu }$ is the screening parameter.
[AEXX](https://vasp.at/wiki/AEXX) and [BEXX](https://vasp.at/wiki/BEXX) specify the amount of exact exchange in the long and short range, respectively, that is for short (${  \mathbf{G} \to 0  }$) and large (${  \mathbf{G} \to \infty  }$) wave vectors, respectively. The screening parameter [HFSCREEN](https://vasp.at/wiki/HFSCREEN) determines how quickly the nonlocal exchange changes from [AEXX](https://vasp.at/wiki/AEXX) to [BEXX](https://vasp.at/wiki/BEXX).

Other examples of dielectric-dependent range-separated functionals proposed in the literature[[1]](https://vasp.at/wiki/#cite_note-skone:prb:2016-1)[[2]](https://vasp.at/wiki/#cite_note-chen2018nonempirical-2)[[3]](https://vasp.at/wiki/#cite_note-cui2018doubly-3) can be found [here](https://vasp.at/wiki/Hybrid_functionals:_formalism#HF_exchange_at_short_range_and_long_range_(error-function_screening)_with_different_mixings) and their corresponding INCAR files at [list of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals).

> **Mind**: • If LMODELHF=.TRUE., then LHFCALC=.TRUE. is automatically set. • The BEXX tag is available only since VASP.6.6.0. BEXX was hard-coded to 1 in versions prior to VASP.6.6.0.

Specifically, in VASP, the  Coulomb kernel ${  4 \pi e^2 / (\mathbf{q}+\mathbf{G})^2 }$ in the exact exchange is multiplied by a model for the dielectric function ${  \epsilon^{-1} (\mathbf{q}+\mathbf{G}) }$:

${  \epsilon^{-1} (\mathbf{q}+\mathbf{G})=1-(1-{{\varepsilon}_{\infty}^{-1}})\text{exp}\left(-\frac{|\mathbf{q+G}|^2}{4{\mu}^2}\right) }$.

where ${  \mu   }$ corresponds to [HFSCREEN](https://vasp.at/wiki/HFSCREEN), and  ${  {{\varepsilon}_{\infty}^{-1}}  }$ is specified by [AEXX](https://vasp.at/wiki/AEXX). In real space this correspond to a Coulomb kernel

${  V(r) =\left[1-\left(1-{{\varepsilon}_{\infty}^{-1}}\right)\text{erf}( {\mu} r)\right] \frac{e^2}{r}  }$.

The remaining part of the exchange is handled by an appropriate semi-local exchange correlation functional. For further detail we refer to the literature listed below.

Typical values for [HFSCREEN](https://vasp.at/wiki/HFSCREEN) are listed in the table below

```
AlP  1.24
AlAs 1.18
AlSb 1.13
BN   1.7
CdO  1.34
CdS  1.19
CdSe 1.18
CdTe 1.07
C    1.70
GaN  1.39
GaP  1.24
GaAs 1.18
GaSb 1.12
Ge   1.18
InP  1.14
InAs 1.09
InSb 1.05
LiF  1.47
MgO  1.39
SiC  1.47
Si   1.26
ZnO  1.34
ZnS  1.27
ZnSe 1.20
ZnTe 1.12
```

These values have been obtained from fits of the dielectric function using the Nanoquanta kernel and partially self-consistent GW calculations as used in Ref. [[6]](https://vasp.at/wiki/#cite_note-grueneis2014ionization-6). The values can be also estimated from simple dimensional scaling relations of the valence electron density. Furthermore band gap predictions are not very sensitive to the choice of [HFSCREEN](https://vasp.at/wiki/HFSCREEN).

### Related tags and articles

[LHFCALC](https://vasp.at/wiki/LHFCALC),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[AEXX](https://vasp.at/wiki/AEXX),
[BEXX](https://vasp.at/wiki/BEXX),
[LTHOMAS](https://vasp.at/wiki/LTHOMAS),
[LRHFCALC](https://vasp.at/wiki/LRHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism),

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-skone:prb:2016_1-0) [b](https://vasp.at/wiki/#cite_ref-skone:prb:2016_1-1) [J. H. Skone, M. Govoni, and G. Galli, *Nonempirical range-separated hybrid functionals for solids and molecules*, Phys. Rev. B **93**, 235106 (2016).](http://doi.org/10.1103/PhysRevB.93.235106)

- ↑ [a](https://vasp.at/wiki/#cite_ref-chen2018nonempirical_2-0) [b](https://vasp.at/wiki/#cite_ref-chen2018nonempirical_2-1) [c](https://vasp.at/wiki/#cite_ref-chen2018nonempirical_2-2) [W. Chen, G. Miceli, G.M. Rignanese, and A. Pasquarello, *Nonempirical dielectric-dependent hybrid functional with range separation for semiconductors and insulators*, Phys. Rev. Mater. **2**, 073803 (2018).](https://doi.org/10.1103/PhysRevMaterials.2.073803)

- ↑ [a](https://vasp.at/wiki/#cite_ref-cui2018doubly_3-0) [b](https://vasp.at/wiki/#cite_ref-cui2018doubly_3-1) [c](https://vasp.at/wiki/#cite_ref-cui2018doubly_3-2) [d](https://vasp.at/wiki/#cite_ref-cui2018doubly_3-3) [Z.H. Cui, Y.C. Wang, M.Y. Zhang, X. Xu, and H. Jiang, *Doubly Screened Hybrid Functional: An Accurate First-Principles Approach for Both Narrow- and Wide-Gap Semiconductors* J. Phys. Chem. Lett., **9**, 2338-2345  (2018).](https://doi.org/10.1021/acs.jpclett.8b00919)

- [↑](https://vasp.at/wiki/#cite_ref-liu2019assessing_4-0) [P. Liu, C. Franchini, M. Marsman, and G. Kresse, *Assessing model-dielectric-dependent hybrid functionals on the antiferromagnetic transition-metal monoxides MnO, FeO, CoO, and NiO*, J. Phys.: Condens. Matter **32**, 015502 (2020).](https://doi.org/10.1088/1361-648x/ab4150)

- [↑](https://vasp.at/wiki/#cite_ref-bokdam:scr:2016_5-0) [M. Bokdam, T. Sander, A. Stroppa, S. Picozzi, D. D. Sarma, C. Franchini, and G. Kresse, Sci. Rep. **6**, 28618 (2016).](https://doi.org/10.1038/srep28618)

- [↑](https://vasp.at/wiki/#cite_ref-grueneis2014ionization_6-0) [A. Grüneis, G. Kresse, Y. Hinuma, and F. Oba, Phys. Rev. Lett. **112**, 096401 (2014).](https://doi.org/10.1103/PhysRevLett.112.096401)

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
