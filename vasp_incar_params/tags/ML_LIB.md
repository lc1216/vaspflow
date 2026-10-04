# ML LIB

> 来源：[VASP Wiki · ML LIB](https://vasp.at/wiki/ML_LIB)

**说明**：enables/disables the use of the VASPml C++ library for machine-learning features.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML LIB` |
| 类型 | [logical] |
| 默认值 | .TRUE. if compiled with VASPml library (precompiler flag -Dlibvaspml ) = .FALSE. else |
| 默认值条件 | if compiled with VASPml library (precompiler flag -Dlibvaspml) → .FALSE. |

## 官方文档

ML_LIB enables/disables the use of the [VASPml C++ library](https://vasp.at/wiki/VASPml_library) for machine-learning features.

> **Mind**: Available as of VASP 6.5.0

---

Some machine learning modes of operation ([ML_MODE](https://vasp.at/wiki/ML_MODE)) are implemented twice in VASP, once in the original Fortran code and again in a C++ rewrite as part of the VASPml library. However, the supported features and [INCAR](https://vasp.at/wiki/INCAR) tags may be [different](https://vasp.at/wiki/VASPml_library#Restrictions). For example, the C++ library does not yet implement the thermodynamic integration method. The ML_LIB tag allows to switch seamlessly between the two code paths without the need to recompile VASP.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF),
[ML_MODE](https://vasp.at/wiki/ML_MODE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22ML_LIB%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Machine-learned force fields
