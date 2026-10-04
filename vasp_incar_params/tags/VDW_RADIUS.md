# VDW RADIUS

> 来源：[VASP Wiki · VDW RADIUS](https://vasp.at/wiki/VDW_RADIUS)

**说明**：(in Å) sets the two-body interaction cutoff in van der Waals methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW RADIUS` |
| 类型 | [real] |
| 默认值 | 50 if IVDW =1, 2, 3, 4, or 21 = 50.20 if IVDW =11, 12, or 15 = 31.75 if IVDW =13 |
| 默认值条件 | if 1, 2, 3, 4, or 21 → 50.20；if 11, 12, or 15 → 31.75 |

## 官方文档

VDW_RADIUS (in Å) sets the two-body interaction cutoff in van der Waals methods.

---

VDW_RADIUS (in Å) allows to set the two-body interaction cutoff for the [DFT-D2](https://vasp.at/wiki/DFT-D2), DFT-D3 ([DFT-D3](https://vasp.at/wiki/DFT-D3) and [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) implementations), [DFT-D4](https://vasp.at/wiki/DFT-D4), [DFT-ulg](https://vasp.at/wiki/DFT-ulg), [DDsC](https://vasp.at/wiki/DDsC_dispersion_correction), and Tkatchenko-Scheffler methods.

> **Mind**: Available for the DFT-D4 and simple-DFT-D3 packages since VASP.6.6.0.

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[VDW_CNRADIUS](https://vasp.at/wiki/VDW_CNRADIUS),
[DFT-D2](https://vasp.at/wiki/DFT-D2),
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[DFT-D4](https://vasp.at/wiki/DFT-D4),
[DFT-ulg](https://vasp.at/wiki/DFT-ulg),
[DDsC](https://vasp.at/wiki/DDsC_dispersion_correction),
[Tkatchenko-Scheffler method](https://vasp.at/wiki/Tkatchenko-Scheffler_method),
[Tkatchenko-Scheffler method with iterative Hirshfeld partitioning](https://vasp.at/wiki/Tkatchenko-Scheffler_method_with_iterative_Hirshfeld_partitioning)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_RADIUS%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
