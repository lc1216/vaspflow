# VDW BETA

> 来源：[VASP Wiki · VDW BETA](https://vasp.at/wiki/VDW_BETA)

**说明**：sets the offset for the damping radius or the power for the zero-damping component in the DFT-D3 methods implemented in the simple-DFT-D3 package.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW BETA` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

VDW_BETA sets the offset for the damping radius or the power for the zero-damping component in the DFT-D3 methods implemented in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) package.

> **Mind**: Available as of VASP 6.6.0

---

VDW_BETA allows to set the value of a parameter in the following versions of DFT-D3 (only available in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) package):

- Offset ${ \beta }$ for the damping radius in the modified zero-damping function ([IVDW](https://vasp.at/wiki/IVDW)=15 with [SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING)=mzero).

- Power ${ \beta }$ for the zero-damping component in the optimized-power damping function ([IVDW](https://vasp.at/wiki/IVDW)=15 with [SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING)=optimizedpower). Note that ${ \beta-6 }$ corresponds to the values of ${ \beta }$ reported in Ref.[[1]](https://vasp.at/wiki/#cite_note-witte:jctc:2017-1).

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_BETA%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-witte:jctc:2017_1-0) [J. Witte, N. Mardirossian, J. B. Neaton, and M. Head-Gordon, *Assessing DFT-D3 Damping Functions Across Widely Used Density Functionals: Can We Do Better?*, J. Chem. Theory Comput. **13**, 2043 (2017).](http://dx.doi.org/10.1021/acs.jctc.7b00176)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
