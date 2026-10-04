# VDW S9

> 来源：[VASP Wiki · VDW S9](https://vasp.at/wiki/VDW_S9)

**说明**：sets the contribution of the three-body term to the dispersion energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `VDW S9` |
| 类型 | [real] |
| 默认值 | 1 if IVDW =13 (DFT-D4 package) = 0 if IVDW =15 (simple DFT-D3 package) = 0 if IVDW =11 or 12 ( cannot be changed ) |
| 默认值条件 | if 13 (DFT-D4 package) → 0；if 15 (simple DFT-D3 package) → 0 |

## 官方文档

VDW_S9 sets the contribution of the three-body term to the dispersion energy.

---

VDW_S9 allows to set the coefficient ${ s_{9} }$ that multiplies the three-body (Axilrod–Teller–Muto) term in the DFT-D3 and DFT-D4 methods implemented in the [simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3) ([IVDW](https://vasp.at/wiki/IVDW)=15) and [DFT-D4](https://vasp.at/wiki/DFT-D4) ([IVDW](https://vasp.at/wiki/IVDW)=13) external packages, respectively.

> **Mind**: • The VDW_S9 tag is available from VASP.6.6.0 onwards. • ${ s_{9}=0 }$ for IVDW=11 and 12 (VASP implementation of DFT-D3) and cannot be changed with VDW_S9.

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[VDW_S6](https://vasp.at/wiki/VDW_S6),
[VDW_S8](https://vasp.at/wiki/VDW_S8),
[simple-DFT-D3](https://vasp.at/wiki/Simple-DFT-D3),
[DFT-D4](https://vasp.at/wiki/DFT-D4)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22VDW_S9%22_incategory:%22Examples%22)

---

---

分类：Exchange-correlation functionals、INCAR tag、van der Waals functionals
