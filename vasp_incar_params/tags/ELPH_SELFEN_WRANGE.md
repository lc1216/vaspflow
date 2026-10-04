# ELPH SELFEN WRANGE

> 来源：[VASP Wiki · ELPH SELFEN WRANGE](https://vasp.at/wiki/ELPH_SELFEN_WRANGE)

**说明**：Together with specifies the energy window in which to evaluate the phonon-induced electron self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN WRANGE` |
| 类型 | [real] |
| 默认值 | 0 |

## 官方文档

Together with [ELPH_SELFEN_NW](https://vasp.at/wiki/ELPH_SELFEN_NW) specifies the energy window in which to evaluate the phonon-induced electron self-energy.

> **Mind**: Available as of VASP 6.5.0

---

The electron self-energy, ${ \Sigma_{n \mathbf{k}}(\omega) }$, depends on the frequency ${ \omega }$ (or energy ${ \hbar \omega }$).
The tag ELPH_SELFEN_WRANGE determines the width of the energy window in which to evaluate the self-energy.
However, the location and width of the energy window is also influenced by the sign of [ELPH_SELFEN_NW](https://vasp.at/wiki/ELPH_SELFEN_NW).
For more information, we refer to the documentation of [ELPH_SELFEN_NW](https://vasp.at/wiki/ELPH_SELFEN_NW).

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

- [ELPH_SELFEN_NW](https://vasp.at/wiki/ELPH_SELFEN_NW)

---

分类：Electron-phonon_interactions、INCAR tag
