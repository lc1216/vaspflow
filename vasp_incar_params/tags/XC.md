# XC

> 来源：[VASP Wiki · XC](https://vasp.at/wiki/XC)

**说明**：Specifies a combination of exchange-correlation functionals.

| 字段 | 值 |
| --- | --- |
| 标签 | `XC` |
| 类型 | Combination of functionals |
| 默认值 | GGA if the GGA tag is used = METAGGA if the METAGGA tag is used = The functional specified by LEXCH in the POTCAR file if neither GGA nor METAGGA is used |
| 默认值条件 | if the tag is used → The functional specified by in the file |

## 官方文档

Specifies a combination of exchange-correlation functionals.

---

A combination of semilocal (LDA, GGA, and METAGGA) functionals can be set with the XC tag, which provides much more flexibility in the choice of the functional compared to the [GGA](https://vasp.at/wiki/GGA) and [METAGGA](https://vasp.at/wiki/METAGGA) tags. The functionals that can be combined are the functionals implemented in VASP (listed at [GGA](https://vasp.at/wiki/GGA) and [METAGGA](https://vasp.at/wiki/METAGGA)) and the functionals implemented in Libxc[[1]](https://vasp.at/wiki/#cite_note-marques:cpc:2012-1)[[2]](https://vasp.at/wiki/#cite_note-lehtola:sx:2018-2)[[3]](https://vasp.at/wiki/#cite_note-tran:arxiv:2026-3)[[4]](https://vasp.at/wiki/#cite_note-libxc-4) (listed on the Libxc website[[5]](https://vasp.at/wiki/#cite_note-libxc_list-5)). The combination can consist of up to 100 components; for each, a multiplication factor can be set with the [XC_C](https://vasp.at/wiki/XC_C) tag.

> **Mind**: This tag is available since VASP.6.4.3.

### Examples of INCAR

- 50% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6) and 50% of PBEsol[[7]](https://vasp.at/wiki/#cite_note-perdew:prl:2008-7)

```
XC_C = 0.5 0.5
```

- SCAN exchange[[8]](https://vasp.at/wiki/#cite_note-sun:prl:15-8) combined with PBE correlation[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6)

```
XC = SCAN_X PBE_C
```

- 70% of B88[[9]](https://vasp.at/wiki/#cite_note-becke:pra:1988-9) (from Libxc) and 30% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6) for exchange and 100% of LYP (from Libxc) for correlation[[10]](https://vasp.at/wiki/#cite_note-lee:prb:1988-10)

```
XC = GGA_X_B88 PBE_X GGA_C_LYP
XC_C = 0.7 0.3 1.0
```

- 15% of HF, 63.75% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6), and 21.25% of B88[[9]](https://vasp.at/wiki/#cite_note-becke:pra:1988-9) (from Libxc) for exchange and 75% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6) and 25% of LYP[[10]](https://vasp.at/wiki/#cite_note-lee:prb:1988-10) (from Libxc) for correlation

```
LHFCALC = .TRUE.
XC      = PE GGA_X_B88 GGA_C_LYP
XC_C    = 0.75 0.25 0.25
AEXX    = 0.15
AGGAX   = 0.85
```

The PBE exchange is multiplied by ${ 0.75\times0.85=0.6375 }$ and the B88 exchange by ${ 0.25\times0.85=0.2125 }$.

- 15% of HF, 63.75% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6), and 21.25% of SCAN[[8]](https://vasp.at/wiki/#cite_note-sun:prl:15-8) for exchange and 75% of PBE[[6]](https://vasp.at/wiki/#cite_note-perdew:prl:1996-6) and 25% of SCAN[[8]](https://vasp.at/wiki/#cite_note-sun:prl:15-8) for correlation

```
LHFCALC = .TRUE.
XC      = PE SCAN
XC_C    = 0.75 0.25
AEXX    = 0.15
AGGAX   = 0.85
AMGGAX  = 0.85
```

The PBE exchange is multiplied by ${ 0.75\times0.85=0.6375 }$ and the SCAN exchange by ${ 0.25\times0.85=0.2125 }$. [AGGAX](https://vasp.at/wiki/AGGAX) and [AMGGAX](https://vasp.at/wiki/AMGGAX) multiply the exchange part of PBE and SCAN, respectively.

### Related tags and articles

[XC_C](https://vasp.at/wiki/XC_C),
[XCm_Pn](https://vasp.at/wiki/XCm_Pn),
[GGA](https://vasp.at/wiki/GGA),
[METAGGA](https://vasp.at/wiki/METAGGA)
[LIBXC1](https://vasp.at/wiki/LIBXC1),
[LIBXC2](https://vasp.at/wiki/LIBXC2),
[ALDAX](https://vasp.at/wiki/ALDAX),
[ALDAC](https://vasp.at/wiki/ALDAC),
[AGGAX](https://vasp.at/wiki/AGGAX),
[AGGAC](https://vasp.at/wiki/AGGAC),
[AMGGAX](https://vasp.at/wiki/AMGGAX),
[AMGGAC](https://vasp.at/wiki/AMGGAC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22XC%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-marques:cpc:2012_1-0) [M. A. L. Marques, M. J. T. Oliveira, and T. Burnus, Comput. Phys. Commun., **183**, 2272 (2012).](https://doi.org/10.1016/j.cpc.2012.05.007)

- [↑](https://vasp.at/wiki/#cite_ref-lehtola:sx:2018_2-0) [S. Lehtola, C. Steigemann, M. J. T. Oliveira, and M. A. L. Marques, SoftwareX, **7**, 1 (2018).](https://doi.org/10.1016/j.softx.2017.11.002)

- [↑](https://vasp.at/wiki/#cite_ref-tran:arxiv:2026_3-0) [F. Tran, S. Lehtola, S. Pittalis, and M. A. L. Marques, *Semi-Local Exchange-Correlation Approximations in Density Functional Theory*, arXiv **2602.17333** (2026).](https://doi.org/10.48550/arXiv.2602.17333)

- [↑](https://vasp.at/wiki/#cite_ref-libxc_4-0) [https://libxc.gitlab.io](https://libxc.gitlab.io)

- [↑](https://vasp.at/wiki/#cite_ref-libxc_list_5-0) [https://libxc.gitlab.io/functionals/](https://libxc.gitlab.io/functionals/)

- ↑ [a](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-0) [b](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-1) [c](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-2) [d](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-3) [e](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-4) [f](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-5) [g](https://vasp.at/wiki/#cite_ref-perdew:prl:1996_6-6) [J. P. Perdew, K. Burke, and M. Ernzerhof, Phys. Rev. Lett., **77**, 3865 (1996).](https://doi.org/10.1103/PhysRevLett.77.3865)

- [↑](https://vasp.at/wiki/#cite_ref-perdew:prl:2008_7-0) [J. P. Perdew, A. Ruzsinszky, G. I. Csonka, O. A. Vydrov, G. E. Scuseria, L. A. Constantin, X. Zhou, and K. Burke, Phys. Rev. Lett. **100**, 136406 (2008).](https://doi.org/10.1103/PhysRevLett.100.136406)

- ↑ [a](https://vasp.at/wiki/#cite_ref-sun:prl:15_8-0) [b](https://vasp.at/wiki/#cite_ref-sun:prl:15_8-1) [c](https://vasp.at/wiki/#cite_ref-sun:prl:15_8-2) [J. Sun, A. Ruzsinszky, and J. P. Perdew, Phys. Rev. Lett. **115**, 036402 (2015).](https://doi.org/10.1103/PhysRevLett.115.036402)

- ↑ [a](https://vasp.at/wiki/#cite_ref-becke:pra:1988_9-0) [b](https://vasp.at/wiki/#cite_ref-becke:pra:1988_9-1) [A. D. Becke, *Density-functional exchange-energy approximation with correct asymptotic behavior*, Phys. Rev. A **38**, 3098 (1988).](https://doi.org/10.1103/PhysRevA.38.3098)

- ↑ [a](https://vasp.at/wiki/#cite_ref-lee:prb:1988_10-0) [b](https://vasp.at/wiki/#cite_ref-lee:prb:1988_10-1) [C. Lee, W. Yang, and R. G. Parr, *Development of the Colle-Salvetti correlation-energy formula into a functional of the electron density*, Phys. Rev. B **37**, 785 (1988).](https://doi.org/10.1103/PhysRevB.37.785)

---

---

分类：Exchange-correlation functionals、INCAR tag
