# LVGVAPPL

> 来源：[VASP Wiki · LVGVAPPL](https://vasp.at/wiki/LVGVAPPL)

**说明**：determines whether the vGv orbital magnetic susceptibility is applied in the calculation of the CSA tensor.

| 字段 | 值 |
| --- | --- |
| 标签 | `LVGVAPPL` |
| 类型 | .TRUE..FALSE. |
| 默认值 | .FALSE. |

## 官方文档

LVGVAPPL determines whether the *vGv* orbital magnetic susceptibility is applied in the calculation of the CSA tensor.

LVGVAPPL is available as of VASP.6.4.0.

---

When performing a chemical shift calculation the standard *pGv* susceptibility is used to calculate the ${ \mathbf{G=0} }$ contribution to the CSA tensor by default.
This can be overruled with LVGVAPPL.
In case LVGVAPPL is true, the *vGv* susceptibility is applied for the calculation of the ${ \mathbf{G=0} }$ contribution to the CSA tensor. For details see [LVGVCALC](https://vasp.at/wiki/LVGVCALC).

### Related tags and articles

[LCHIMAG](https://vasp.at/wiki/LCHIMAG), [LVGVCALC](https://vasp.at/wiki/LVGVCALC)

---

---

分类：INCAR tag、NMR
