# ML TYPE

> 来源：[VASP Wiki · ML TYPE](https://vasp.at/wiki/ML_TYPE)

**说明**：String-based tag selecting type of machine-learned force field to use.

| 字段 | 值 |
| --- | --- |
| 标签 | `ML TYPE` |
| 类型 | kernel vasp grace |
| 默认值 | kernel |

## 官方文档

String-based tag selecting type of machine-learned force field to use.

> **Mind**: Available as of VASP 6.6.0

---

Given that machine-learned force fields are enabled (`ML_LMLFF = .TRUE.`) this tag selects which type of force field is used.

Use VASP's native [machine-learned force fields](https://vasp.at/wiki/#Category:Machine-learned_force_fields) with theoretical background described [here](https://vasp.at/wiki/Machine_learning_force_field:_Theory). The strings `kernel` and `vasp` are synonymous in this context.

- `ML_TYPE = grace`:
Use [GRACE force fields](https://vasp.at/wiki/Running_GRACE_force_fields_in_VASP), available only for `ML_MODE = run` if [GRACE support](https://vasp.at/wiki/Makefile.include#GRACE_support) is enabled at compile time.

### Related tags and articles

[ML_LMLFF](https://vasp.at/wiki/ML_LMLFF), [ML_MODE](https://vasp.at/wiki/ML_MODE), [ML_GRACE_MODEL](https://vasp.at/wiki/ML_GRACE_MODEL)

---

---

分类：INCAR tag、Machine-learned force fields
