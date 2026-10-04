# ELPH MODE

> 来源：[VASP Wiki · ELPH MODE](https://vasp.at/wiki/ELPH_MODE)

**说明**：Meta tag that selects reasonable defaults for electron-phonon calculations

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH MODE` |
| 类型 | [string] |
| 默认值 | — |

## 官方文档

Meta tag that selects reasonable defaults for electron-phonon calculations

> **Mind**: Available as of VASP 6.5.0

---

The required [INCAR](https://vasp.at/wiki/INCAR) settings for electron-phonon calculations depend on the type of calculation.
For example, computing the [renormalization of the electronic band structure](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling) requires a different set of options than computing [transport properties](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).
The ELPH_MODE tag can help you get started with electron-phonon calculations by selecting reasonable default values for other [INCAR](https://vasp.at/wiki/INCAR) tags based on the type of calculation.

The individual tags that are set by ELPH_MODE can still be overwritten by specifying them explicitly in the [INCAR](https://vasp.at/wiki/INCAR) file.

- [1 Tag options](https://vasp.at/wiki/#Tag_options)


- [1.2 ELPH_MODE = transport - Transport calculation](https://vasp.at/wiki/#ELPH_MODE_=_transport_-_Transport_calculation)

- [2 Related tags and articles](https://vasp.at/wiki/#Related_tags_and_articles)

### Tag options

#### `ELPH_MODE = renorm` - Band-gap renormalization

- `ELPH_RUN = True`

- `ELPH_SELFEN_FAN = True`

- `ELPH_SELFEN_DW = True`

- `ELPH_SELFEN_GAPS = True`

- `ELPH_NBANDS = -2`

- `ELPH_SELFEN_DELTA = 0.01`

#### `ELPH_MODE = transport` - Transport calculation

- `ELPH_RUN = True`

- `ELPH_TRANSPORT = True`

- `ELPH_SELFEN_FAN = True`

- `ELPH_SELFEN_DW = False`

- `ELPH_SCATTERING_APPROX = serta mrta_lambda`

- `ELPH_SELFEN_CARRIER_DEN = -1e21 -1e20 -1e19 -1e18 -1e17 -1e16 0 1e16 1e17 1e18 1e19 1e20 1e21`

- `ELPH_SELFEN_DELTA = 0`

- `ELPH_SELFEN_IMAG_SKIP = True`

- `ELPH_SELFEN_BROAD_TOL = 1e-4`

- `ELPH_WF_REDISTRIBUTE = True`

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_TRANSPORT_DRIVER](https://vasp.at/wiki/ELPH_TRANSPORT_DRIVER)

- [ELPH_DRIVER](https://vasp.at/wiki/ELPH_DRIVER)

---

分类：Electron-phonon_interactions、INCAR tag
