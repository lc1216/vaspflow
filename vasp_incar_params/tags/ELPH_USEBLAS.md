# ELPH USEBLAS

> 来源：[VASP Wiki · ELPH USEBLAS](https://vasp.at/wiki/ELPH_USEBLAS)

**说明**：Toggles the use of BLAS routines for computing electron-phonon matrix elements.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH USEBLAS` |
| 类型 | [logical] |
| 默认值 | .TRUE. |

## 官方文档

Toggles the use of BLAS routines for computing electron-phonon matrix elements.

> **Mind**: Available as of VASP 6.5.0

---

This is a performance setting that can offer a significant performance boost.
Otherwise, VASP-internal routines are used.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_DECOMPOSE](https://vasp.at/wiki/ELPH_DECOMPOSE)

---

分类：Electron-phonon_interactions、INCAR tag
