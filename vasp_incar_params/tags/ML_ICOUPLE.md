# ML ICOUPLE

> 来源：[VASP Wiki · ML ICOUPLE](https://vasp.at/wiki/ML_ICOUPLE)

**说明**：This tag specifies the atoms where the coupling parameter is introduced to calculate the chemical potential within the machine learning force field method.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML ICOUPLE` |
| 类型 | [integer array] |
| 默认值 | — |

## 官方文档

This tag specifies the atoms where the coupling parameter is introduced to calculate the chemical potential within the machine learning force field method.

---

Atom are ordered according to the [POSCAR](https://vasp.at/wiki/POSCAR) file and indices start with index 1. For thermodynamic integration calculations please have a look at the tag [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE).

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_LCOUPLE](https://vasp.at/wiki/ML_LCOUPLE), [ML_NATOM_COUPLED](https://vasp.at/wiki/ML_NATOM_COUPLED), [ML_RCOUPLE](https://vasp.at/wiki/ML_RCOUPLE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_ICOUPLE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
