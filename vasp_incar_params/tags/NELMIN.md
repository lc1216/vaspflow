# NELMIN

> 来源：[VASP Wiki · NELMIN](https://vasp.at/wiki/NELMIN)

**说明**：specifies the minimum number of electronic self-consistency steps.

| 字段 | 值 |
| --- | --- |
| 标签 | `NELMIN` |
| 类型 | [integer] |
| 默认值 | 2 |

## 官方文档

NELMIN specifies the minimum number of electronic self-consistency steps.

---

It is rarely necessary to change the value of the NELMIN tag. In some cases, e.g., in [molecular-dynamics](https://vasp.at/wiki/Category:Molecular_dynamics) runs, or [ionic-minimization](https://vasp.at/wiki/Category:Ionic_minimization) methods, we recommend increasing the NELMIN tag to a value between 4 and 8.

### Related tags and articles

[NELM](https://vasp.at/wiki/NELM),
[NELMDL](https://vasp.at/wiki/NELMDL)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NELMIN%22_incategory:%22Examples%22)

---

---

分类：Electronic minimization、INCAR tag
