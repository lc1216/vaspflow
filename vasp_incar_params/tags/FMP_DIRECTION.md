# FMP DIRECTION

> 来源：[VASP Wiki · FMP DIRECTION](https://vasp.at/wiki/FMP_DIRECTION)

**说明**：Index of the lattice vector $\mathbf{a}_i$ along which the temperature gradient is created in the (Müller-Plathe method).

| 字段 | 值 |
| --- | --- |
| 标签 | `FMP DIRECTION` |
| 类型 | 1 2 3 |
| 默认值 | 3 |

## 官方文档

Index of the lattice vector ${ \mathbf{a}_i }$ along which the temperature gradient is created in the ([Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method)).

---

FMP_DIRECTION defines the index of the lattice vector ${ \mathbf{a}_i }$ along which the gradient ${ \partial T/\partial \mathbf{a}_i  }$ is created during the reverse nonequilibrium molecular-dynamics run using the [Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method).

> **Mind**: This tag will only be available from VASP 6.4.4

### Related tags and articles

[Müller-Plathe method](https://vasp.at/wiki/M%C3%BCller-Plathe_method),
[FMP_ACTIVE](https://vasp.at/wiki/FMP_ACTIVE),
[FMP_SNUMBER](https://vasp.at/wiki/FMP_SNUMBER),
[FMP_SWAPNUM](https://vasp.at/wiki/FMP_SWAPNUM),
[FMP_PERIOD](https://vasp.at/wiki/FMP_PERIOD)

---

分类：Ensemble properties、INCAR tag、Molecular dynamics
