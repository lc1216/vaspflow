# PARAM2

> 来源：[VASP Wiki · PARAM2](https://vasp.at/wiki/PARAM2)

**说明**：$\kappa$ for MK, or $\mu$ for BO.

| 字段 | 值 |
| --- | --- |
| 标签 | `PARAM2` |
| 类型 | [real] |
| 默认值 | 1.0 |

## 官方文档

${ \kappa }$ for [GGA](https://vasp.at/wiki/GGA)=MK, or ${ \mu }$ for [GGA](https://vasp.at/wiki/GGA)=BO.

---

The PARAM2 tag determines the value corresponding to different parameters depending on the [GGA](https://vasp.at/wiki/GGA) functional that is chosen:

- ${ \kappa }$ in the optB86b[[1]](https://vasp.at/wiki/#cite_note-klimes:prb:2011-1) (${ \kappa }$ is not shown in this work since implicitly set to 1.0), B86R[[2]](https://vasp.at/wiki/#cite_note-hamada:prb:2014-2), and DF3-opt2[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) exchange functionals, which have the same analytical form and correspond to [GGA](https://vasp.at/wiki/GGA)=MK. PARAM2 should in principle be set to 1.0 for the nonlocal optB86b-vdW functional[[1]](https://vasp.at/wiki/#cite_note-klimes:prb:2011-1), to 0.711357 for the nonlocal rev-vdW-DF2[[2]](https://vasp.at/wiki/#cite_note-hamada:prb:2014-2) functional, or to ${ 0.58 }$ for the vdW-DF3-opt2 nonlocal functional[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3).

- ${ \mu }$ in the optB88[[4]](https://vasp.at/wiki/#cite_note-klimes:jpcm:2010-4) and DF3-opt1[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) exchange functionals, which have the same analytical form and correspond to [GGA](https://vasp.at/wiki/GGA)=BO. PARAM2 should in principle be set to 0.22 for the nonlocal optB88-vdW functional[[4]](https://vasp.at/wiki/#cite_note-klimes:jpcm:2010-4) or to ${ 10/81\approx0.1234568 }$ for the vdW-DF3-opt1[[3]](https://vasp.at/wiki/#cite_note-chakraborty:jctc:2020-3) nonlocal functional.

The complete [INCAR](https://vasp.at/wiki/INCAR) file for the nonlocal van der Waals functionals mentioned above can be found at [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals).

### Related tags and articles

[PARAM1](https://vasp.at/wiki/PARAM1), [GGA](https://vasp.at/wiki/GGA), [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22PARAM2%22_incategory:%22Examples%22)

### References

- ↑ [a](https://vasp.at/wiki/#cite_ref-klimes:prb:2011_1-0) [b](https://vasp.at/wiki/#cite_ref-klimes:prb:2011_1-1) [J. Klimeš, D. R. Bowler, and A. Michaelides, Phys. Rev. B **83**, 195131 (2011).](https://doi.org/10.1103/PhysRevB.83.195131)

- ↑ [a](https://vasp.at/wiki/#cite_ref-hamada:prb:2014_2-0) [b](https://vasp.at/wiki/#cite_ref-hamada:prb:2014_2-1) [I. Hamada, Phys. Rev. B **89**, 121103(R) (2014).](https://doi.org/10.1103/PhysRevB.89.121103)

- ↑ [a](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-0) [b](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-1) [c](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-2) [d](https://vasp.at/wiki/#cite_ref-chakraborty:jctc:2020_3-3) [D. Chakraborty, K. Berland, and T. Thonhauser, *Next-Generation Nonlocal van der Waals Density Functional*, J. Chem. Theory Comput. **16**, 5893 (2020).](https://doi.org/10.1021/acs.jctc.0c00471)

- ↑ [a](https://vasp.at/wiki/#cite_ref-klimes:jpcm:2010_4-0) [b](https://vasp.at/wiki/#cite_ref-klimes:jpcm:2010_4-1) [J. Klimeš, D. R. Bowler, and A. Michaelides, J. Phys.: Condens. Matter **22**, 022201 (2010).](https://doi.org/10.1088/0953-8984/22/2/022201)

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
