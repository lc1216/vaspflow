# ELPH TRANSPORT EMAX

> 来源：[VASP Wiki · ELPH TRANSPORT EMAX](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX)

**说明**：Upper bound of the energy window in which states are considered for transport calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH TRANSPORT EMAX` |
| 类型 | [real] |
| 默认值 | — |

## 官方文档

Upper bound of the energy window in which states are considered for transport calculations.

> **Mind**: Available as of VASP 6.5.0

---

In transport calculations, only a small amount of electronic states around the chemical potential have a sizeable contribution.
Therefore, in order to improve performance, only states inside an energy window centered around the chemical potential are considered during the calculation.
By default, the location and width of the energy window are determined automatically by VASP.
By setting [ELPH_TRANSPORT_EMIN](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN) and ELPH_TRANSPORT_EMAX, one can control the energy window manually.

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_TRANSPORT_EMIN](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN)

---

分类：Electron-phonon_interactions、INCAR tag
