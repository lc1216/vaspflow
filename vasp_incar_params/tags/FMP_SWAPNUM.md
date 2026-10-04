# FMP SWAPNUM

> 来源：[VASP Wiki · FMP SWAPNUM](https://vasp.at/wiki/FMP_SWAPNUM)

**说明**：Number of pairs that are exchanged in a single swapping event in the Müller-Plathe method.

| 字段 | 值 |
| --- | --- |
| 标签 | `FMP SWAPNUM` |
| 类型 | integer |
| 默认值 | 1 |

## 官方文档

Number of pairs that are exchanged in a single swapping event in the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

---

FMP_SWAPNUM defines the number of pairs of particles exchanged in a single swapping event of the reverse nonequilibrium molecular dynamics run using the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method). Only the particles of the same type are selected.

> **Mind**: This tag will only be available from VASP 6.4.4

### Related tags and articles

[Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method),
[FMP_DIRECTION](https://vasp.at/wiki/FMP_DIRECTION),
[FMP_ACTIVE](https://vasp.at/wiki/FMP_ACTIVE),
[FMP_SNUMBER](https://vasp.at/wiki/FMP_SNUMBER),
[FMP_PERIOD](https://vasp.at/wiki/FMP_PERIOD)

---

分类：Ensemble properties、INCAR tag、Molecular dynamics
