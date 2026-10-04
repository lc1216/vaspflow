# AMIN

> 来源：[VASP Wiki · AMIN](https://vasp.at/wiki/AMIN)

**说明**：specifies the minimal mixing parameter in Kerker's initial approximation to the charge-dielectric function used in the Broyden/Pulay mixing scheme (4, 1).

| 字段 | 值 |
| --- | --- |
| 标签 | `AMIN` |
| 类型 | [real] |
| 默认值 | min(0.1, AMIX , AMIX_MAG ) |

## 官方文档

AMIN specifies the minimal mixing parameter in Kerker's initial approximation[[1]](https://vasp.at/wiki/#cite_note-kerker:prb:1981-1) to the charge-dielectric function used in the Broyden[[2]](https://vasp.at/wiki/#cite_note-bluegel:phd:1988-2)[[3]](https://vasp.at/wiki/#cite_note-johnson:prb:1988-3)/Pulay[[4]](https://vasp.at/wiki/#cite_note-pulay:cpl:1980-4) mixing scheme ([IMIX](https://vasp.at/wiki/IMIX)=4, [INIMIX](https://vasp.at/wiki/INIMIX)=1).

---

Kerker's initial approximation[[1]](https://vasp.at/wiki/#cite_note-kerker:prb:1981-1) for the charge-dielectric function is given by

${ \max\left(\frac{AG^2}{G^2+B^2},A_{\rm min}\right), }$

where ${ A }$=[AMIX](https://vasp.at/wiki/AMIX), ${ B }$=[BMIX](https://vasp.at/wiki/BMIX), and ${ A_{\rm min} }$=AMIN.

### Related tags and articles

[IMIX](https://vasp.at/wiki/IMIX),
[INIMIX](https://vasp.at/wiki/INIMIX),
[MAXMIX](https://vasp.at/wiki/MAXMIX),
[AMIX](https://vasp.at/wiki/AMIX),
[BMIX](https://vasp.at/wiki/BMIX),
[AMIX_MAG](https://vasp.at/wiki/AMIX_MAG),
[BMIX_MAG](https://vasp.at/wiki/BMIX_MAG),
[MIXPRE](https://vasp.at/wiki/MIXPRE),
[WC](https://vasp.at/wiki/WC)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22AMIN%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-kerker:prb:1981_1-0) [b](https://vasp.at/wiki/#cite_ref-kerker:prb:1981_1-1) [G. P. Kerker, *Efficient iteration scheme for self-consistent pseudopotential calculations*, Phys. Rev. B **23**, 3082 (1981).](https://doi.org/10.1103/PhysRevB.23.3082)

- [↑](https://vasp.at/wiki/#cite_ref-bluegel:phd:1988_2-0) [S. Blügel, PhD Thesis, RWTH Aachen (1988).](http://hdl.handle.net/2128/18476)

- [↑](https://vasp.at/wiki/#cite_ref-johnson:prb:1988_3-0) [D. D. Johnson, Phys. Rev. B **38**, 12807 (1988)](https://doi.org/10.1103/PhysRevB.38.12807)

- [↑](https://vasp.at/wiki/#cite_ref-pulay:cpl:1980_4-0) [P. Pulay, Chem. Phys. Lett. **73**, 393 (1980).](https://doi.org/10.1016/0009-2614(80)80396-4)

---

分类：Density mixing、INCAR tag
