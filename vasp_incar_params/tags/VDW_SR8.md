# VDW SR8

> 来源：[VASP Wiki · VDW SR8](https://vasp.at/wiki/VDW_SR8)

**说明**：sets the radii scaling $s_{r,8}$ in the dipole-quadrupole zero-damping function of the DFT-D3 method.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW SR8` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

VDW_SR8 sets the radii scaling ${ s_{r,8} }$ in the dipole-quadrupole zero-damping function of the DFT-D3 method.

> **Mind**: Available as of VASP 6.6.0

---

VDW_SR8 allows to set the radii scaling ${ s_{r,8} }$ in the dipole-quadrupole zero-damping function of the DFT-D3 method. VDW_SR8 can be used for both implementations of DFT-D3: [DFT-D3](https://vasp.at/wiki/DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=11) and [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=15 with [SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING)=zero or mzero).

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[VDW_SR](https://vasp.at/wiki/VDW_SR),
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_SR8%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
