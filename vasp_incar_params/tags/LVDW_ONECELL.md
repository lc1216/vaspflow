# LVDW ONECELL

> 来源：[VASP Wiki · LVDW ONECELL](https://vasp.at/wiki/LVDW_ONECELL)

**说明**：can be used to disable vdW interaction with mirror image in X Y Z direction. This is advisable for molecular calculations in the gas phase. In all other cases, use the default.

| 字段 | 值 |
| --- | --- |
| 标签 | `LVDW ONECELL` |
| 类型 | [logical][logical][logical] |
| 默认值 | .FALSE. .FALSE. .FALSE. |

## 官方文档

LVDW_ONECELL  can be used to disable vdW interaction with mirror image in X Y Z direction. This is advisable for molecular calculations in the gas phase. In all other cases, use the default.

Note: There is some confusing documentation on the ASE pages, which states that ".TRUE. .TRUE. .TRUE." enables the interaction with neighboring cells. However, the opposite is the case and *.TRUE.* disables the interaction (".FALSE. .FALSE. .FALSE." = interactions switched on, ".TRUE. .TRUE. .TRUE." = interactions switched off).

---

### Related tags and articles

[IVDW](https://vasp.at/wiki/IVDW),
[Many-body dispersion energy](https://vasp.at/wiki/Many-body_dispersion_energy),

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LVD_ONECELL%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、van der Waals functionals
