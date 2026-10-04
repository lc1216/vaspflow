# ML GRACE MODEL

> 来源：[VASP Wiki · ML GRACE MODEL](https://vasp.at/wiki/ML_GRACE_MODEL)

**说明**：String-based tag specifying the GRACE force field name or path.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML GRACE MODEL` |
| 类型 | [string] |
| 默认值 | ./SavedModel |

## 官方文档

String-based tag specifying the GRACE force field name or path.

> **Mind**: Available as of VASP 6.6.0

---

If [GRACE force fields](https://vasp.at/wiki/Running_GRACE_force_fields_in_VASP) are requested via `ML_TYPE = grace` this tag allows to select the actual model to use in two ways:

- The ML_GRACE_MODEL tag may be used to provide just the model name. In this case the model is assumed to reside in the default `tensorpotential` download directory `~/.cache/grace`.

- If a full path is provided in the ML_GRACE_MODEL tag then the model at this exact location is used.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_TYPE](https://vasp.at/wiki/ML_TYPE)

---

---

分类：INCAR tag、Machine-learned force fields
