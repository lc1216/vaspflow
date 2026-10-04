# LIBXC1 Pn

> 来源：[VASP Wiki · LIBXC1 Pn](https://vasp.at/wiki/LIBXC1_Pn)

**说明**：, where $n=1, 2, \ldots$ allows to specify the values of the parameters of the functional implemented in Libxc that is called with.

| 字段 | 值 |
| --- | --- |
| 标签 | `LIBXC1 Pn` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

---

For many of the functionals implemented in the library of exchange-correlation functionals Libxc[[1]](https://vasp.at/wiki/#cite_note-marques:cpc:2012-1)[[2]](https://vasp.at/wiki/#cite_note-lehtola:sx:2018-2)[[3]](https://vasp.at/wiki/#cite_note-tran:arxiv:2026-3)[[4]](https://vasp.at/wiki/#cite_note-libxc-4) it is possible to modify the parameters if one does not want to use the default values. If a functional from Libxc has parameters that can be modified, then they are listed in [OUTCAR](https://vasp.at/wiki/OUTCAR) below "Parameters of Libxc functionals:" as P${ n }$ (${ n=1, 2, \ldots }$). LIBXC1_Pn and [LIBXC2_Pn](https://vasp.at/wiki/LIBXC2_Pn) are for the functionals called with [LIBXC1](https://vasp.at/wiki/LIBXC1) and [LIBXC2](https://vasp.at/wiki/LIBXC2), respectively.

An example is given below for the GGA PBE functional[[5]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-5) where the default parameters ${ \mu=0.21951 }$ in exchange and ${ \beta=0.066725 }$ in correlation are changed to ${ \mu=10/81\approx0.12345679 }$ and ${ \beta=0.046 }$ to get the PBEsol functional[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:2008-6) (of course, the simpler way to use PBEsol from Libxc would be to call it directly with [LIBXC1](https://vasp.at/wiki/LIBXC1)=GGA_X_PBE_SOL and [LIBXC2](https://vasp.at/wiki/LIBXC2)=GGA_C_PBE_SOL).

```
GGA = LIBXC
LIBXC1 = GGA_X_PBE # or 101
LIBXC2 = GGA_C_PBE # or 130
LIBXC1_P2 = 0.12345679
LIBXC2_P1 = 0.046
```

> **Mind**: The ALDAX, ALDAC, AGGAX, AGGAC, AMGGAX, and AMGGAC tags are ignored if the Libxc functional is an exchange-correlation functional (those with a tag that contains XC)

For Libxc functionals that are the semilocal component of a hybrid functional, i.e. those with a tag that starts with HYB ([LHFCALC](https://vasp.at/wiki/LHFCALC)=.TRUE. will be set automatically if such a functional is selected), the following explains how it works for the mixing and screening parameters:

- Mixing parameter:

- It is usually one of the parameters LIBXC1_Pn, and can therefore be modified.

- For HYB_GGA_XC_PBEH, HYB_GGA_XC_B1WC, HYB_GGA_XC_HSE03, HYB_GGA_XC_HSE06, HYB_GGA_XC_HSE12, and HYB_GGA_XC_HSE12S, the value of [AEXX](https://vasp.at/wiki/AEXX) (even if not specified explicitly in [INCAR](https://vasp.at/wiki/INCAR)) will be used and automatically passed to the corresponding parameter in Libxc. On the other hand, if this corresponding parameter (LIBXC1_Pn) is specified in [INCAR](https://vasp.at/wiki/INCAR), then it will be used (instead of [AEXX](https://vasp.at/wiki/AEXX)), however note that it will be only for the semilocal component of the hybrid functional and not for the exact exchange that will still use [AEXX](https://vasp.at/wiki/AEXX).

- For all hybrid functionals except those listed just above, [AEXX](https://vasp.at/wiki/AEXX) will not be considered for the semilocal component of the hybrid functional, but only for the exact exchange component. Therefore, a particular choice for the mixing parameter has to be done by specifying both [AEXX](https://vasp.at/wiki/AEXX) (for the exact exchange) and the appropriate LIBXC1_Pn (for the semilocal component).

- The [ALDAX](https://vasp.at/wiki/ALDAX), [ALDAC](https://vasp.at/wiki/ALDAC), [AGGAX](https://vasp.at/wiki/AGGAX), [AGGAC](https://vasp.at/wiki/AGGAC), [AMGGAX](https://vasp.at/wiki/AMGGAX), and [AMGGAC](https://vasp.at/wiki/AMGGAC) tags are ignored if the Libxc functional is an hybrid functional (those with a tag that starts with HYB).

- Screening parameter:

- It is usually one of the parameters LIBXC1_Pn if it is a screened functional, and can therefore be modified.

- For HYB_GGA_XC_HSE03, HYB_GGA_XC_HSE06, HYB_GGA_XC_HSE12, and HYB_GGA_XC_HSE12S, the value of [HFSCREEN](https://vasp.at/wiki/HFSCREEN) (even if not specified explicitly in [INCAR](https://vasp.at/wiki/INCAR)) will be used and automatically passed to the corresponding parameter in Libxc. On the other hand, if this corresponding parameter (LIBXC1_Pn) is specified in [INCAR](https://vasp.at/wiki/INCAR), then it will be used (instead of [HFSCREEN](https://vasp.at/wiki/HFSCREEN)), however note that it will be only for the semilocal component of the hybrid functional and not for the exact exchange that will still use [HFSCREEN](https://vasp.at/wiki/HFSCREEN).

- For all hybrid functionals except those listed just above, [HFSCREEN](https://vasp.at/wiki/HFSCREEN) will not be considered for the semilocal component of the hybrid functional, but only for the exact exchange component. Therefore, a particular choice for the screening parameter has to be done by specifying both [HFSCREEN](https://vasp.at/wiki/HFSCREEN) (for the exact exchange) and the appropriate LIBXC1_Pn (for the semilocal component).

### Related tags and articles

[LIBXC1](https://vasp.at/wiki/LIBXC1),
[LIBXC2](https://vasp.at/wiki/LIBXC2),
[LIBXC2_Pn](https://vasp.at/wiki/LIBXC2_Pn),
[LTBOUNDLIBXC](https://vasp.at/wiki/LTBOUNDLIBXC),
[XC](https://vasp.at/wiki/XC),
[XCm_Pn](https://vasp.at/wiki/XCm_Pn),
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

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LIBXC1_Pn%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-marques:cpc:2012_1-0) [M. A. L. Marques, M. J. T. Oliveira, and T. Burnus, Comput. Phys. Commun., **183**, 2272 (2012).](https://doi.org/10.1016/j.cpc.2012.05.007)

- [↑](https://vasp.at/wiki/#cite_ref-lehtola:sx:2018_2-0) [S. Lehtola, C. Steigemann, M. J. T. Oliveira, and M. A. L. Marques, SoftwareX, **7**, 1 (2018).](https://doi.org/10.1016/j.softx.2017.11.002)

- [↑](https://vasp.at/wiki/#cite_ref-tran:arxiv:2026_3-0) [F. Tran, S. Lehtola, S. Pittalis, and M. A. L. Marques, *Semi-Local Exchange-Correlation Approximations in Density Functional Theory*, arXiv **2602.17333** (2026).](https://doi.org/10.48550/arXiv.2602.17333)

- [↑](https://vasp.at/wiki/#cite_ref-libxc_4-0) [https://libxc.gitlab.io](https://libxc.gitlab.io)

- [↑](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_5-0) [J. P. Perdew, K. Burke, and M. Ernzerhof, Phys. Rev. Lett., **77**, 3865 (1996).](https://doi.org/10.1103/PhysRevLett.77.3865)

- [↑](https://vasp.at/wiki/#cite_ref-perdew:prl:2008_6-0) [J. P. Perdew, A. Ruzsinszky, G. I. Csonka, O. A. Vydrov, G. E. Scuseria, L. A. Constantin, X. Zhou, and K. Burke, Phys. Rev. Lett. **100**, 136406 (2008).](https://doi.org/10.1103/PhysRevLett.100.136406)

---

---

分类：Exchange-correlation functionals、Hybrid_functionals、INCAR tag
