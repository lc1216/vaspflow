# LWRITE WANPROJ

> 来源：[VASP Wiki · LWRITE WANPROJ](https://vasp.at/wiki/LWRITE_WANPROJ)

**说明**：determines whether the Wannier projection file is written.

| 字段 | 值 |
| --- | --- |
| 标签 | `LWRITE WANPROJ` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LWRITE_WANPROJ determines whether the Wannier projection file [WANPROJ](https://vasp.at/wiki/WANPROJ) is written.

---

If [WANPROJ](https://vasp.at/wiki/WANPROJ) is present, VASP skips the Wannier projection and reads the effective projectors Unk from the [WANPROJ](https://vasp.at/wiki/WANPROJ) file for each k point.

### Related tags and articles

[LWANNIER90](https://vasp.at/wiki/LWANNIER90),
[LWANNIER90_RUN](https://vasp.at/wiki/LWANNIER90_RUN),
[LDOWNSAMPLE](https://vasp.at/wiki/LDOWNSAMPLE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LWRITE_WANPROJ%22_incategory:%22Examples%22)

---

---

分类：Constrained-random-phase approximation、INCAR tag、Wannier functions
