# FMP ACTIVE

> 来源：[VASP Wiki · FMP ACTIVE](https://vasp.at/wiki/FMP_ACTIVE)

**说明**：Select which atom types in the -file participate in swapping within the Müller-Plathe method.

| 字段 | 值 |
| --- | --- |
| 标签 | `FMP ACTIVE` |
| 类型 | logical (aray) |
| 默认值 | NIONS * False |

## 官方文档

Select which atom types in the [POSCAR](https://vasp.at/wiki/POSCAR)-file participate in swapping within the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

---

FMP_ACTIVE specifies whether or not (.TRUE. or .FALSE., respectively) an atomic type allowed for swapping within the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method). One item for each of the atomic types defined in [POSCAR](https://vasp.at/wiki/POSCAR) must be supplied.

> **Mind**: This tag will only be available from VASP 6.4.4

### Related tags and articles

[Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method),
[FMP_DIRECTION](https://vasp.at/wiki/FMP_DIRECTION),
[FMP_SNUMBER](https://vasp.at/wiki/FMP_SNUMBER),
[FMP_SWAPNUM](https://vasp.at/wiki/FMP_SWAPNUM),
[FMP_PERIOD](https://vasp.at/wiki/FMP_PERIOD)

---

分类：Ensemble properties、INCAR tag、Molecular dynamics
