# ELPH RUN

> 来源：[VASP Wiki · ELPH RUN](https://vasp.at/wiki/ELPH_RUN)

**说明**：Select whether to run and electron-phonon calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH RUN` |
| 类型 | [logical] |
| 默认值 | .false. |

## 官方文档

Select whether to run and electron-phonon calculation.

> **Mind**: Available as of VASP 6.5.0

---

This flag determined whether an electron-phonon calculation should be performed.
The most fundamental quantity we compute are the electron-phonon matrix elements.

These can simply be written to file when `ELPH_DRIVER = MELS` for further post-processing.
Additionally, one can directly use these matrix elements to compute the electron self-energy due to electron-phonon coupling `ELPH_DRIVER = EL`.
The self-energy can in turn be used to compute the [renormalization of the electronic bandstructure](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling) or [transport coefficients involving electron-phonon scattering](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering).

Additionally, the tag [ELPH_MODE](https://vasp.at/wiki/ELPH_MODE) sets defaults for other [INCAR](https://vasp.at/wiki/INCAR) tags depending on the quantities of interest.

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Chemical potential in electron-phonon interactions](https://vasp.at/wiki/Chemical_potential_in_electron-phonon_interactions)

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_MODE](https://vasp.at/wiki/ELPH_MODE)

- [ELPH_DRIVER](https://vasp.at/wiki/ELPH_DRIVER)

---

分类：Electron-phonon_interactions、INCAR tag
