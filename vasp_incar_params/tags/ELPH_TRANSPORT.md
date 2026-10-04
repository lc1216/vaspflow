# ELPH TRANSPORT

> 来源：[VASP Wiki · ELPH TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

**说明**：Activates transport calculation involving electron-phonon coupling

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH TRANSPORT` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Activates transport calculation involving electron-phonon coupling

> **Mind**: Available as of VASP 6.5.0

---

In this framework, the transport coefficients are calculated from various relaxation-time approximations selectable via [ELPH_SCATTERING_APPROX](https://vasp.at/wiki/ELPH_SCATTERING_APPROX).
A convenient way to start transport calculations is to set `ELPH_MODE = transport`, which automatically provides reasonable default values for the required [INCAR](https://vasp.at/wiki/INCAR) tags.

For more information, visit the how-to page on [transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_MODE](https://vasp.at/wiki/ELPH_MODE)

- [ELPH_SCATTERING_APPROX](https://vasp.at/wiki/ELPH_SCATTERING_APPROX)

- [ELPH_TRANSPORT_DRIVER](https://vasp.at/wiki/ELPH_TRANSPORT_DRIVER)

---

分类：Electron-phonon_interactions、INCAR tag
