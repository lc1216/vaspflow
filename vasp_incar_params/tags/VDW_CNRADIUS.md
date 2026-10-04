# VDW CNRADIUS

> 来源：[VASP Wiki · VDW CNRADIUS](https://vasp.at/wiki/VDW_CNRADIUS)

**说明**：(in Å) sets the coordination number cutoff of the DFT-D3 and DFT-D4 methods.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW CNRADIUS` |
| 类型 | [real] |
| 默认值 | 21.17 if IVDW =11, 12 or 15 = 15.88 if IVDW =13 |
| 默认值条件 | if 11, 12 or 15 → 15.88 |

## 官方文档

VDW_CNRADIUS (in Å) sets the coordination number cutoff of the DFT-D3 and [DFT-D4](https://vasp.at/wiki/DFT-D4) methods.

---

VDW_CNRADIUS (in Å) allows to set the coordination number cutoff for the DFT-D3 ([DFT-D3](https://vasp.at/wiki/DFT-D3) and [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) implementations) and [DFT-D4](https://vasp.at/wiki/DFT-D4) methods.

> **Mind**: Available for the DFT-D4 and simple-DFT-D3 packages since VASP.6.6.0.

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[VDW_RADIUS](https://vasp.at/wiki/VDW_RADIUS),
[DFT-D3](https://vasp.at/wiki/DFT-D3),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[DFT-D4](https://vasp.at/wiki/DFT-D4)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_CNRADIUS%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
