# ELPH SELFEN BAND START

> 来源：[VASP Wiki · ELPH SELFEN BAND START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START)

**说明**：Compute the electron self-energy due to electron-phonon coupling only for bands with indices starting from.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN BAND START` |
| 类型 | [real] |
| 默认值 | 1 |

## 官方文档

Compute the electron self-energy due to electron-phonon coupling only for bands with indices starting from ELPH_SELFEN_BAND_START.

> **Mind**: Available as of VASP 6.5.0

---

This tag can be used in combination with [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS), [ELPH_SELFEN_IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT) or [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP) to limit the calculation of the electron-phonon self-energy to a particular set of **k**-points and bands.

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS)

- [ELPH_SELFEN_IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT)

- [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP)

---

分类：Electron-phonon_interactions、INCAR tag
