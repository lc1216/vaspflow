# NOMEGA

> 来源：[VASP Wiki · NOMEGA](https://vasp.at/wiki/NOMEGA)

**说明**：specifies the number of (imaginary) frequency and imaginary time grid points.

| 字段 | 值 |
| --- | --- |
| 标签 | `NOMEGA` |
| 类型 | [integer] |
| 默认值 | 100 for GW calculations = 12 for ACFDT calculations |
| 默认值条件 | for GW calculations → 12 |

## 官方文档

NOMEGA specifies the number of (imaginary) frequency and imaginary time grid points.

---


Note that the spectral method (see [LSPECTRAL](https://vasp.at/wiki/LSPECTRAL)) scales very favorable with respect to the number of frequency points hence NOMEGA=30 is usually only slightly faster than NOMEGA=100.

> **Mind**: Low-scaling GW and RPA/ACFDT calculations require considerably fewer imaginary frequency (and time) points.

### Related tags and articles

[NOMEGAR](https://vasp.at/wiki/NOMEGAR),
[NTAUPAR](https://vasp.at/wiki/NTAUPAR),
[LSPECTRAL](https://vasp.at/wiki/LSPECTRAL)
[NOMEGA_DUMP](https://vasp.at/wiki/NOMEGA_DUMP)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NOMEGA%22_incategory:%22Examples%22)

---

---

分类：ACFDT、GW、INCAR tag、Low-scaling GW and RPA、Many-body perturbation theory
