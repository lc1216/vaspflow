# ENAUG

> 来源：[VASP Wiki · ENAUG](https://vasp.at/wiki/ENAUG)

**说明**：Specifies the cutoff energy of the plane-wave representation of the augmentation charges in eV.

| 字段 | 值 |
| --- | --- |
| 标签 | `ENAUG` |
| 类型 | [real] |
| 默认值 | largest EAUG read from the POTCAR file |

## 官方文档

Specifies the cutoff energy of the plane-wave representation of the augmentation charges in eV.

---

ENAUG determines [NGXF](https://vasp.at/wiki/NGXF), [NGYF](https://vasp.at/wiki/NGYF), and [NGZF](https://vasp.at/wiki/NGZF) in accordance with the [PREC](https://vasp.at/wiki/PREC) tag.

> **Deprecated**: ENAUG is considered as deprecated and should not be used anymore.

> **Warning**: Setting ENAUG has an effect only if PREC is set to one of the old settings (Low, Medium or High), otherwise it is ignored.

### Related tags and articles

[NGXF](https://vasp.at/wiki/NGXF),
[NGYF](https://vasp.at/wiki/NGYF),
[NGZF](https://vasp.at/wiki/NGZF),
[ENCUT](https://vasp.at/wiki/ENCUT),
[PREC](https://vasp.at/wiki/PREC),
[PRECFOCK](https://vasp.at/wiki/PRECFOCK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ENAUG%22_incategory:%22Examples%22)

---

分类：INCAR tag、Projector-augmented-wave method
