# VACPOTFLAT

> 来源：[VASP Wiki · VACPOTFLAT](https://vasp.at/wiki/VACPOTFLAT)

**说明**：Maximum permissible 2D-averaged electric field for a region considered to be field-free in eV/Å.

| 字段 | 值 |
| --- | --- |
| 标签 | `VACPOTFLAT` |
| 类型 | [real] |
| 默认值 | 0.1 |

## 官方文档

Maximum permissible 2D-averaged electric field for a region considered to be field-free in eV/Å.

---

A region of space is considered to be field-free if the 2D-averaged electric field ([LVACPOTAV](https://vasp.at/wiki/LVACPOTAV)=True) is smaller than VACPOTFLAT.

> **Tip**: Increase VACPOTFLAT for a quick estimation of the vacuum potential and decrease for a precise value. If the cell is large and EDIFF small, the final result of LVACPOTAV should be independent of VACPOTFLAT.

### Related tags and articles

[LVACPOTAV](https://vasp.at/wiki/LVACPOTAV),
[LVTOT](https://vasp.at/wiki/LVTOT),
[LVHAR](https://vasp.at/wiki/LVHAR),
[WRT_POTENTIAL](https://vasp.at/wiki/WRT_POTENTIAL),
[DIPOL](https://vasp.at/wiki/DIPOL),
[LDIPOL](https://vasp.at/wiki/LDIPOL),
[IDIPOL](https://vasp.at/wiki/IDIPOL)

---

分类：Electrostatics、INCAR tag
