# PARAM1

> 来源：[VASP Wiki · PARAM1](https://vasp.at/wiki/PARAM1)

**说明**：$\mu$ for MK, $\beta$ for BO.

| 字段 | 值 |
| --- | --- |
| 标签 | `PARAM1` |
| 类型 | [real] |
| 默认值 | 0.1234 |

## 官方文档

${ \mu }$ for [GGA](https://vasp.at/wiki/GGA)=MK, ${ \beta }$ for [GGA](https://vasp.at/wiki/GGA)=BO.

---

The PARAM1 tag determines the value corresponding to different parameters depending on the [GGA](https://vasp.at/wiki/GGA) functional that is chosen:

- ${ \mu }$ in the optB86b[[1]](https://vasp.at/wiki/#cite_note-klimes:prb:2011-1), B86R[[2]](https://vasp.at/wiki/#cite_note-hamada:prb:2014-2), and DF3-opt2[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) exchange functionals, which have the same analytical form and correspond to [GGA](https://vasp.at/wiki/GGA)=MK. PARAM1 should in principle be set to 0.1234 for the optB86b-vdW nonlocal functional[[1]](https://vasp.at/wiki/#cite_note-klimes:prb:2011-1) or to ${ 10/81\approx0.1234568 }$ for the rev-vdW-DF2[[2]](https://vasp.at/wiki/#cite_note-hamada:prb:2014-2) and vdW-DF3-opt2[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) nonlocal functionals.

- ${ \beta }$ in the optB88[[4]](https://vasp.at/wiki/#cite_note-klimes:jpcm:2010-4) exchange functional or ${ \mu/\kappa }$ in the DF3-opt1[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) exchange functional, which have the same analytical form and correspond to [GGA](https://vasp.at/wiki/GGA)=BO. PARAM1 should in principle be set to ${ 0.22/1.2\approx0.1833333333 }$ for the optB88-vdW nonlocal functional[[4]](https://vasp.at/wiki/#cite_note-klimes:jpcm:2010-4) or to ${ (10/81)/1.1\approx0.1122334456 }$ for the vdW-DF3-opt1[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) nonlocal functional.

The complete [INCAR](https://vasp.at/wiki/INCAR) file for the nonlocal van der Waals functionals mentioned above can be found at [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals).

### Related tags and articles

[PARAM2](https://vasp.at/wiki/PARAM2), [GGA](https://vasp.at/wiki/GGA), [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PARAM1%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-klimes:prb:2011_1-0) [b](https://vasp.at/wiki/#cite_ref-klimes:prb:2011_1-1) [J. Klimeš, D. R. Bowler, and A. Michaelides, Phys. Rev. B **83**, 195131 (2011).](https://doi.org/10.1103/PhysRevB.83.195131)

- ↑ [a](https://vasp.at/wiki/#cite_ref-hamada:prb:2014_2-0) [b](https://vasp.at/wiki/#cite_ref-hamada:prb:2014_2-1) [I. Hamada, Phys. Rev. B **89**, 121103(R) (2014).](https://doi.org/10.1103/PhysRevB.89.121103)

- ↑ [a](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-0) [b](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-1) [c](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-2) [d](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-3) [D. Chakraborty, K. Berland, and T. Thonhauser, *Next-Generation Nonlocal van der Waals Density Functional*, J. Chem. Theory Comput. **16**, 5893 (2020).](https://doi.org/10.1021/acs.jctc.0c00471)

- ↑ [a](https://vasp.at/wiki/#cite_ref-klimes:jpcm:2010_4-0) [b](https://vasp.at/wiki/#cite_ref-klimes:jpcm:2010_4-1) [J. Klimeš, D. R. Bowler, and A. Michaelides, J. Phys.: Condens. Matter **22**, 022201 (2010).](https://doi.org/10.1088/0953-8984/22/2/022201)

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
