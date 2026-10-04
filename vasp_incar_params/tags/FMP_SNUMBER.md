# FMP SNUMBER

> 来源：[VASP Wiki · FMP SNUMBER](https://vasp.at/wiki/FMP_SNUMBER)

**说明**：Number of slabs perpendicular to the temperature gradient in the Müller-Plathe method.

| 字段 | 值 |
| --- | --- |
| 标签 | `FMP SNUMBER` |
| 类型 | integer |
| 默认值 | 10 |

## 官方文档

Number of slabs perpendicular to the temperature gradient in the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

---

FMP_SNUMBER defines the number of slabs perpendicular to the lattice vector ${ \mathbf{a}_i }$ along which the gradient ${ \partial T/\partial \mathbf{a}_i  }$ is created during the reverse nonequilibrium molecular dynamics run using the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

> **Mind**: This tag will only be available from VASP 6.4.4

### Related tags and articles

[Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method),
[FMP_ACTIVE](https://vasp.at/wiki/FMP_ACTIVE),
[FMP_DIRECTION](https://vasp.at/wiki/FMP_DIRECTION),
[FMP_SWAPNUM](https://vasp.at/wiki/FMP_SWAPNUM),
[FMP_PERIOD](https://vasp.at/wiki/FMP_PERIOD)

---

分类：Ensemble properties、INCAR tag、Molecular dynamics
