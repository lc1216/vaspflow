# ELPH SELFEN G SKIP

> 来源：[VASP Wiki · ELPH SELFEN G SKIP](https://vasp.at/wiki/ELPH_SELFEN_G_SKIP)

**说明**：Skip the computation of the electron-phonon matrix elements and instead assume their numerical value is 1.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN G SKIP` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Skip the computation of the electron-phonon matrix elements and instead assume their numerical value is 1.

> **Mind**: Available as of VASP 6.5.0

---

This option is intended for debugging purposes, as it allows testing the self-energy and transport routines without performing the full evaluation of the coupling matrix elements.

### Related tags and articles

- [ELPH_SELFEN_IMAG_SKIP](https://vasp.at/wiki/ELPH_SELFEN_IMAG_SKIP)

- [ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

---

分类：Electron-phonon_interactions、INCAR tag
