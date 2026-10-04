# FMP PERIOD

> 来源：[VASP Wiki · FMP PERIOD](https://vasp.at/wiki/FMP_PERIOD)

**说明**：Number of time steps between two swapping events in the Müller-Plathe method.

| 字段 | 值 |
| --- | --- |
| 标签 | `FMP PERIOD` |
| 类型 | integer |
| 默认值 | 10 |

## 官方文档

Number of time steps between two swapping events in the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

---

This tag defines how many MD steps are done between two consecutive velocity-swapping events. The period is counted in MD steps and not in simulation time.

> **Mind**: This tag will only be available from VASP 6.4.4

### Related tags and articles

[Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method),
[FMP_ACTIVE](https://vasp.at/wiki/FMP_ACTIVE),
[FMP_DIRECTION](https://vasp.at/wiki/FMP_DIRECTION),
[FMP_SNUMBER](https://vasp.at/wiki/FMP_SNUMBER),
[FMP_SWAPNUM](https://vasp.at/wiki/FMP_SWAPNUM)

---

分类：Ensemble properties、INCAR tag、Molecular dynamics
