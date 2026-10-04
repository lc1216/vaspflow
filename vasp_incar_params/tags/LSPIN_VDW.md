# LSPIN VDW

> 来源：[VASP Wiki · LSPIN VDW](https://vasp.at/wiki/LSPIN_VDW)

**说明**：.TRUE. switches on the use of the spin-polarized formulation for the nonlocal part of a van der Waals functional (available as of VASP.6.4.0).

| 字段 | 值 |
| --- | --- |
| 标签 | `LSPIN VDW` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

---

> **Mind**: LSPIN_VDW=.TRUE. is possible only for van der Waals functionals that consist of a GGA for the semilocal part and the kernel type of Dion et al.[2] (IVDW_NL=1) for the nonlocal part.

### Related tags and articles

[LUSE_VDW](https://vasp.at/wiki/LUSE_VDW), [IVDW_NL](https://vasp.at/wiki/IVDW_NL), [Nonlocal vdW-DF functionals](https://vasp.at/wiki/Nonlocal_vdW-DF_functionals)

### References

- [↑](https://vasp.at/wiki/#cite_ref-thonhauser:prl:2015_1-0) [T. Thonhauser, S. Zuluaga, C. A. Arter, K. Berland, E. Schröder, and P. Hyldgaard, Phys. Rev. Lett. **115**, 136402 (2015).](http://doi.org/10.1103/PhysRevLett.115.136402)

- [↑](https://vasp.at/wiki/#cite_ref-dion:prl:2004_2-0) [M. Dion, H. Rydberg, E. Schröder, D. C. Langreth, and B. I. Lundqvist, Phys. Rev. Lett. **92**, 246401 (2004).](https://doi.org/10.1103/PhysRevLett.92.246401)

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
