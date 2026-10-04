# VDW SR

> 来源：[VASP Wiki · VDW SR](https://vasp.at/wiki/VDW_SR)

**说明**：sets a parameter in the damping function of van der Waals methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW SR` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

VDW_SR sets a parameter in the damping function of van der Waals methods.

---

VDW_SR allows to set the value of a parameter in the following methods:

- Radii scaling ${ s_{r,6} }$ in the dipole-dipole zero-damping function of DFT-D3. VDW_SR can be used for both implementations of DFT-D3: [DFT-D3](https://vasp.at/wiki/DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=11) and [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=15 with [SDFTD3_DAMPING](https://vasp.at/wiki/SDFTD3_DAMPING)=zero or mzero).

- Radii scaling ${ s_{R} }$ in the damping function of the Tkatchenko-Scheffler methods ([IVDW](https://vasp.at/wiki/IVDW)=2 and 21).

- Radii scaling ${ \beta }$ in the damping function of the many-body dispersion energy methods ([IVDW](https://vasp.at/wiki/IVDW)=202 and 263).

- TT-damping factor ${ b_0 }$ in [DDsC](https://vasp.at/wiki/DDsC_dispersion_correction) ([IVDW](https://vasp.at/wiki/IVDW)=4).

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
VDW_SR,
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Tkatchenko-Scheffler method with iterative Hirshfeld partitioning](https://vasp.at/wiki/Tkatchenko-Scheffler_method_with_iterative_Hirshfeld_partitioning),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy),
[Many-body dispersion energy with fractionally ionic model for polarizability](https://vasp.at/wiki/Many-body_dispersion_energy_with_fractionally_ionic_model_for_polarizability),
[DDsC](https://vasp.at/wiki/DDsC_dispersion_correction)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_SR%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
