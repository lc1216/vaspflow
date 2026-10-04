# LTHOMAS

> 来源：[VASP Wiki · LTHOMAS](https://vasp.at/wiki/LTHOMAS)

**说明**：selects a decomposition of the exchange functional based on Thomas-Fermi exponential screening.

| 字段 | 值 |
| --- | --- |
| 标签 | `LTHOMAS` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LTHOMAS selects a decomposition of the exchange functional based on Thomas-Fermi exponential screening.

---


${ E_{\mathrm{xc}}^{\mathrm{hybrid}}=a_{\mathrm{SR}} E_{\mathrm{x,SR}}^{\mathrm{HF}}(\mu) + (1-a_{\mathrm{SR}})E_{\mathrm{x,SR}}^{\mathrm{SL}}(\mu) + E_{\mathrm{x,LR}}^{\mathrm{SL}}(\mu) + E_{\mathrm{c}}^{\mathrm{SL}} }$

The mixing ${ a_{\mathrm{SR}} }$ and screening ${ \mu=k_{\rm TF} }$ are controlled by the [AEXX](https://vasp.at/wiki/AEXX) and [HFSCREEN](https://vasp.at/wiki/HFSCREEN) tags, respectively.

For typical semiconductors, a Thomas-Fermi screening length ${ k_{\rm TF} }$ of about 1.8 Å-1 yields reasonable band gaps. In principle, however, the Thomas-Fermi screening length depends on the valence-electron density. VASP determines ${ k_{\rm TF} }$ from the number of valence electrons (read from the [POTCAR](https://vasp.at/wiki/POTCAR) file) and the volume (leading to an average density ${ \bar{n} }$) and writes the corresponding value of ${ k_{\rm TF}=\sqrt{4\bar{k}_{\rm F}/\pi} }$, where ${ \bar{k}_{\rm F}=(3\pi^2\bar{n})^{1/3} }$ to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file (**note that this value is only printed for information and is not used during the calculation**):

```
 Thomas-Fermi vector in A             =   2.00000
```

The setting of the sX-LDA functional is shown on the [page listing the hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals).

> **Mind**: • If LTHOMAS=.TRUE., then LHFCALC=.TRUE. is automatically set. • If LTHOMAS=.TRUE., then AEXX=1 is automatically set, but AEXX can be set to another value.

> **Important**: • When AEXX=1 (the default for LTHOMAS=.TRUE.), the correlation ${ E_{\mathrm{c}}^{\mathrm{SL}} }$ is not included. However, it can be included by setting ALDAC=1.0 and AGGAC=1.0. • This functional should be used only with LDA (GGA=CA).

Since VASP counts the semi-core states and *d*-states as valence electrons, although these states do not contribute to the screening, the values reported by VASP are often not recommended.

Another important detail concerns the implementation of the local LDA part in VASP. Literature [see Eqs. (3.10), (3.14), and (3.15) in Ref. [[1]](https://vasp.at/wiki/#cite_note-seidl:prb:96-1)] suggests to use in the enhancement factor ${ F(z) }$ a position-independent variable ${ z=k_{\rm TF}/\bar{k}_{\rm F} }$ where ${ \bar{k}_{\rm F} }$ is as defined above but using the average density ${ \bar{n} }$ in the unit cell.
However, implemented in VASP is a position-dependent variable ${ z({\bf r})=k_{\rm TF}/k_{\rm F}({\bf r}) }$, where ${ k_{\rm F}({\bf r})=(3\pi^2 n({\bf r}))^{1/3} }$ is the Fermi wave vector calculated with the local density ${ n({\bf r}) }$, while the constant ${ k_{\rm TF} }$ is set by [HFSCREEN](https://vasp.at/wiki/HFSCREEN).

### Related tags and articles

[LHFCALC](https://vasp.at/wiki/LHFCALC),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[AEXX](https://vasp.at/wiki/AEXX),
[LMODELHF](https://vasp.at/wiki/LMODELHF),
[LRHFCALC](https://vasp.at/wiki/LRHFCALC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals),
[Hybrid functionals: formalism](https://vasp.at/wiki/Hybrid_functionals:_formalism)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LTHOMAS%22_incategory:%22Examples%22)

---

- [↑](https://vasp.at/wiki/#cite_ref-seidl:prb:96_1-0) [A. Seidl, A. Görling, P. Vogl, J.A. Majewski, and M. Levy, Phys. Rev. B **53**, 3764 (1996).](https://doi.org/10.1103/PhysRevB.53.3764)

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
