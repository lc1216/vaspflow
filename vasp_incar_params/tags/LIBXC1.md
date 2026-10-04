# LIBXC1

> 来源：[VASP Wiki · LIBXC1](https://vasp.at/wiki/LIBXC1)

**说明**：specifies the exchange or exchange-correlation functional from the library of exchange-correlation functionals Libxc.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBXC1` |
| 类型 | [string] or [integer] |
| 默认值 | — |

## 官方文档

LIBXC1 specifies the exchange or exchange-correlation functional from the library of exchange-correlation functionals Libxc[[1]](https://vasp.at/wiki/#cite_note-marques:cpc:2012-1)[[2]](https://vasp.at/wiki/#cite_note-lehtola:sx:2018-2)[[3]](https://vasp.at/wiki/#cite_note-tran:arxiv:2026-3)[[4]](https://vasp.at/wiki/#cite_note-libxc-4).

---

> **Important**: This feature is available from VASP.6.3.0 onwards that needs to be compiled with -DUSELIBXC.

LIBXC1 and [LIBXC2](https://vasp.at/wiki/LIBXC2) can be set to a label (string) or number (integer) associated with a functional listed on the Libxc website[[5]](https://vasp.at/wiki/#cite_note-libxc_list-5), e.g., `GGA_X_PBE` and `101` for PBE exchange. The label indicates if this is an exchange (X), correlation (C), or exchange-correlation (XC) functional, and which family it belongs to, namely LDA (LDA or HYB_LDA), GGA (GGA or HYB_GGA) or meta-GGA (MGGA or HYB_MGGA). If LIBXC1 corresponds to an exchange functional, then it can be used in combination with [LIBXC2](https://vasp.at/wiki/LIBXC2) for the correlation functional.

Libxc is a separate library package that has to be downloaded[[4]](https://vasp.at/wiki/#cite_note-libxc-4) and compiled before VASP is compiled with the corresponding [precompiler options](https://vasp.at/wiki/Precompiler_options#-DUSELIBXC) and [links to the libraries](https://vasp.at/wiki/Makefile.include#Libxc_.28optional.29).

Calculations with Laplacian-dependent meta-GGA functionals and meta-GGA-based hybrid functionals are possible since VASP.6.4.0.

> **Important**: To get correct results with meta-GGA functionals (see discussion at LTBOUNDLIBXC), it is necessary to use Libxc from version 5.2.0 onwards (or the master version for the latest implemented functionals) and to compile it with the option `--disable-fhc`.

- [1 How to](https://vasp.at/wiki/#How_to)

- [2 Examples of INCAR](https://vasp.at/wiki/#Examples_of_INCAR)

- [3 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

- [4 References](https://vasp.at/wiki/#References)

### How to

The allowed possibilities for LIBXC1 and [LIBXC2](https://vasp.at/wiki/LIBXC2) are the following:

- Both LIBXC1  and [LIBXC2](https://vasp.at/wiki/LIBXC2) are specified and correspond to exchange and correlation functionals, respectively.

- Only LIBXC1  is specified and corresponds to an exchange or exchange-correlation functional.

> **Warning**: If LIBXC1 is an exchange-correlation functional, then LIBXC2 can not be used.

- LIBXC1  and [LIBXC2](https://vasp.at/wiki/LIBXC2) can correspond to functionals of different families, e.g., a meta-GGA and a GGA, respectively.

Regarding other tags in [INCAR](https://vasp.at/wiki/INCAR) related to Libxc:

- One also has to specify [GGA](https://vasp.at/wiki/GGA) = LIBXC for LDA, GGA and GGA-based hybrid functionals or [METAGGA](https://vasp.at/wiki/METAGGA) = LIBXC for meta-GGA functionals and meta-GGA-based hybrid functionals. Note that if one of the tags (LIBXC1  or [LIBXC2](https://vasp.at/wiki/LIBXC2) ) corresponds to a meta-GGA, while the other corresponds to a GGA or LDA, then [METAGGA](https://vasp.at/wiki/METAGGA) = LIBXC (and not [GGA](https://vasp.at/wiki/GGA) = LIBXC) has to be specified.

- Many of the functionals implemented in Libxc have parameters that can be modified. This can be done via the tags [LIBXC1_Pn](https://vasp.at/wiki/LIBXC1_Pn) and [LIBXC2_Pn](https://vasp.at/wiki/LIBXC2_Pn), where ${ n=1, 2, \ldots }$.

- The tag [LTBOUNDLIBXC](https://vasp.at/wiki/LTBOUNDLIBXC), which is .FALSE. by default, allows to enforce the lower bound on the kinetic-energy density (${ \tau_{\sigma}^{\mathrm{W}}<\tau_{\sigma} }$) with ${ \tau_{\sigma}=\max(\tau_{\sigma},\tau_{\sigma}^{\mathrm{W}}) }$ before ${ \tau_{\sigma} }$ is used in a meta-GGA functional from Libxc.

For calculations with hybrid functionals ([LHFCALC](https://vasp.at/wiki/LHFCALC)=True), the following provides some explanations:

- The Libxc functionals whose tag starts with HYB already include the mixing parameter. Therefore, for them, the [ALDAX](https://vasp.at/wiki/ALDAX), [ALDAC](https://vasp.at/wiki/ALDAC), [AGGAX](https://vasp.at/wiki/AGGAX), [AGGAC](https://vasp.at/wiki/AGGAC), [AMGGAX](https://vasp.at/wiki/AMGGAX), and [AMGGAC](https://vasp.at/wiki/AMGGAC) tags can not be used (more information on how to modify the mixing and screening parameters can be found at [LIBXC1_Pn](https://vasp.at/wiki/LIBXC1_Pn)). However, it is still necessary to set [AEXX](https://vasp.at/wiki/AEXX) at the proper value.

- If the semilocal component of the hybrid functional is constructed using Libxc functionals that do not contain HYB in the tag, then [ALDAX](https://vasp.at/wiki/ALDAX), [AGGAX](https://vasp.at/wiki/AGGAX), [ALDAC](https://vasp.at/wiki/ALDAC), and [AGGAC](https://vasp.at/wiki/AGGAC) will be used and multiply

${ E_{\mathrm{x}}^{\mathrm{LDA}}=\int\epsilon_{\mathrm{x}}^{\mathrm{LDA}}(n)d^{3}r }$

${ \Delta E_{\mathrm{x}}^{\mathrm{GGA}}=\int\left(\epsilon_{\mathrm{x}}^{\mathrm{GGA}}(n,\nabla n) - \epsilon_{\mathrm{x}}^{\mathrm{LDA}}(n)\right)d^{3}r }$

${ E_{\mathrm{c}}^{\mathrm{LDA}}=\int\epsilon_{\mathrm{c}}^{\mathrm{LDA}}(n)d^{3}r }$

${ \Delta E_{\mathrm{c}}^{\mathrm{GGA}}=\int\left(\epsilon_{\mathrm{c}}^{\mathrm{GGA}}(n,\nabla n) - \epsilon_{\mathrm{c}}^{\mathrm{LDA}}(n)\right)d^{3}r }$

respectively, where ${ \epsilon_{\mathrm{x}}^{\mathrm{LDA}}(n)=-\left(3/4\right)\left(3/\pi\right)^{1/3}n^{4/3} }$ and ${ \epsilon_{\mathrm{c}}^{\mathrm{LDA}}(n)=\epsilon_{\mathrm{c}}^{\mathrm{GGA}}(n,\nabla n=0) }$.

### Examples of INCAR

- PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6)

```
GGA = LIBXC
LIBXC2 = GGA_C_PBE # or 130
```

- SCAN[[7]](https://vasp.at/wiki/#cite_note-sun:prl:15-7)

```
METAGGA = LIBXC
LIBXC1 = MGGA_X_SCAN # or 263
LIBXC2 = MGGA_C_SCAN # or 267
```

- PBEh (PBE0)[[8]](https://vasp.at/wiki/#cite_note-adamo:jcp:1999-8)

```
LHFCALC = .TRUE.
AEXX = 0.25
GGA = LIBXC
LIBXC1 = HYB_GGA_XC_PBEH # or 406
```

- SCAN0

```
LHFCALC = .TRUE.
AEXX = 0.25
METAGGA = LIBXC
LIBXC1 = MGGA_X_SCAN # or 263
LIBXC2 = MGGA_C_SCAN # or 267
```

### Related tags and articles

[LIBXC2](https://vasp.at/wiki/LIBXC2),
[LIBXC1_Pn](https://vasp.at/wiki/LIBXC1_Pn),
[LIBXC2_Pn](https://vasp.at/wiki/LIBXC2_Pn),
[LTBOUNDLIBXC](https://vasp.at/wiki/LTBOUNDLIBXC),
[GGA](https://vasp.at/wiki/GGA),
[METAGGA](https://vasp.at/wiki/METAGGA),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[AEXX](https://vasp.at/wiki/AEXX),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC),
[List of hybrid functionals](https://vasp.at/wiki/List_of_hybrid_functionals)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBXC1%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-marques:cpc:2012_1-0) [M. A. L. Marques, M. J. T. Oliveira, and T. Burnus, Comput. Phys. Commun., **183**, 2272 (2012).](https://doi.org/10.1016/j.cpc.2012.05.007)

- [↑](https://vasp.at/wiki/#cite_ref-lehtola:sx:2018_2-0) [S. Lehtola, C. Steigemann, M. J. T. Oliveira, and M. A. L. Marques, SoftwareX, **7**, 1 (2018).](https://doi.org/10.1016/j.softx.2017.11.002)

- [↑](https://vasp.at/wiki/#cite_ref-tran:arxiv:2026_3-0) [F. Tran, S. Lehtola, S. Pittalis, and M. A. L. Marques, *Semi-Local Exchange-Correlation Approximations in Density Functional Theory*, arXiv **2602.17333** (2026).](https://doi.org/10.48550/arXiv.2602.17333)

- ↑ [a](https://vasp.at/wiki/#cite_ref-libxc_4-0) [b](https://vasp.at/wiki/#cite_ref-libxc_4-1) [https://libxc.gitlab.io](https://libxc.gitlab.io)

- [↑](https://vasp.at/wiki/#cite_ref-libxc_list_5-0) [https://libxc.gitlab.io/functionals/](https://libxc.gitlab.io/functionals/)

- [↑](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-0) [J. P. Perdew, K. Burke, and M. Ernzerhof, Phys. Rev. Lett., **77**, 3865 (1996).](https://doi.org/10.1103/PhysRevLett.77.3865)

- [↑](https://vasp.at/wiki/#cite_ref-sun:prl:15_7-0) [J. Sun, A. Ruzsinszky, and J. P. Perdew, Phys. Rev. Lett. **115**, 036402 (2015).](https://doi.org/10.1103/PhysRevLett.115.036402)

- [↑](https://vasp.at/wiki/#cite_ref-adamo:jcp:1999_8-0) [C. Adamo and V. Barone, Phys. Rev. Lett., **110**, 6158 (1999).](https://doi.org/10.1063/1.478522)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
