# VDW S6

> 来源：[VASP Wiki · VDW S6](https://vasp.at/wiki/VDW_S6)

**说明**：sets a parameter in the damping function of van der Waals methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW S6` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

VDW_S6 sets a parameter in the damping function of van der Waals methods.

---

VDW_S6 allows to set the value of a parameter in the following methods:

- Scaling ${ s_{6} }$ of the dipole-dipole dispersion of the [DFT-D2](https://vasp.at/wiki/DFT-D2) ([IVDW](https://vasp.at/wiki/IVDW)=1), DFT-D3, [DFT-D4](https://vasp.at/wiki/DFT-D4) ([IVDW](https://vasp.at/wiki/IVDW)=13), [DFT-ulg](https://vasp.at/wiki/DFT-ulg) ([IVDW](https://vasp.at/wiki/IVDW)=3), and Tkatchenko-Scheffler methods  ([IVDW](https://vasp.at/wiki/IVDW)=2 and 21). VDW_S6 can be used for both implementations of DFT-D3: [DFT-D3](https://vasp.at/wiki/DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=11 or 12) and [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=15).

- Steepness factor ${ a_0 }$ in [DDsC](https://vasp.at/wiki/DDsC_dispersion_correction) ([IVDW](https://vasp.at/wiki/IVDW)=4).


### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[VDW_S8](https://vasp.at/wiki/VDW_S8),
[DFT-D2](https://vasp.at/wiki/DFT-D2),
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[DFT-D4](https://vasp.at/wiki/DFT-D4),
[DFT-ulg](https://vasp.at/wiki/DFT-ulg),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Tkatchenko-Scheffler method with iterative Hirshfeld partitioning](https://vasp.at/wiki/Tkatchenko-Scheffler_method_with_iterative_Hirshfeld_partitioning),
[DDsC](https://vasp.at/wiki/DDsC_dispersion_correction)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_S6%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
