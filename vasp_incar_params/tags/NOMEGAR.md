# NOMEGAR

> 来源：[VASP Wiki · NOMEGAR](https://vasp.at/wiki/NOMEGAR)

**说明**：specifies the number of frequency grid points along the real axis.

| 字段 | 值 |
| --- | --- |
| 标签 | `NOMEGAR` |
| 类型 | [integer] |
| 默认值 | NOMEGA for GW calculations = 0 for ACFDT calculations |
| 默认值条件 | for GW calculations → 0 |

## 官方文档

NOMEGAR specifies the number of frequency grid points along the real axis.

---

Usually NOMEGAR equals [NOMEGA](https://vasp.at/wiki/NOMEGA). If NOMEGAR is smaller than  [NOMEGA](https://vasp.at/wiki/NOMEGA) (for instance 0), frequencies along the imaginary time axis are included (this feature is currently not fully supported).

### Related tags and articles

[NOMEGA](https://vasp.at/wiki/NOMEGA)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NOMEGAR%22_incategory:%22Examples%22)

---

---

分类：ACFDT、GW、INCAR tag
