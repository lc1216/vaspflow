# SDFTD3 DAMPING

> 来源：[VASP Wiki · SDFTD3 DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING)

**说明**：sets the type of damping function in the DFT-D3 method implemented in the simple-DFT-D3 package.

| 字段 | 值 |
| --- | --- |
| 标签 | `SDFTD3 DAMPING` |
| 类型 | zero rational mzero mrational optimizedpower |
| 默认值 | SDFTD3_DAMPING |

## 官方文档

SDFTD3_DAMPING sets the type of damping function in the DFT-D3 method implemented in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) package.

---


> **Mind**: • The SDFTD3_DAMPING tag is available from VASP.6.6.0 onwards. • The SDFTD3_DAMPING can be used only for the simple-DFT-D3 package (IVDW=15).

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22SDFTD3_DAMPING%22_incategory:%22Examples%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-grimme:jcp:10_1-0) [S. Grimme, J. Antony, S. Ehrlich, and S. Krieg, J. Chem. Phys. **132**, 154104 (2010).](https://doi.org/10.1063/1.3382344)

- [↑](https://vasp.at/wiki/#cite_ref-grimme:jcc:11_2-0) [S. Grimme, S. Ehrlich, and L. Goerigk, J. Comput. Chem. **32**, 1456 (2011).](https://doi.org/10.1002/jcc.21759)

- ↑ [a](https://vasp.at/wiki/#cite_ref-smith:jpcl:2016_3-0) [b](https://vasp.at/wiki/#cite_ref-smith:jpcl:2016_3-1) [D. G. A. Smith, L. A. Burns, K. Patkowski, and C. D. Sherrill, *Revised Damping Parameters for the D3 Dispersion Correction to Density Functional Theory*, J. Phys. Chem. Lett. **7**, 2197 (2016).](http://dx.doi.org/10.1021/acs.jpclett.6b00780)

- [↑](https://vasp.at/wiki/#cite_ref-witte:jctc:2017_4-0) [J. Witte, N. Mardirossian, J. B. Neaton, and M. Head-Gordon, *Assessing DFT-D3 Damping Functions Across Widely Used Density Functionals: Can We Do Better?*, J. Chem. Theory Comput. **13**, 2043 (2017).](http://dx.doi.org/10.1021/acs.jctc.7b00176)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
