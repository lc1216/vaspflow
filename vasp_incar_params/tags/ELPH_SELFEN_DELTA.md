# ELPH SELFEN DELTA

> 来源：[VASP Wiki · ELPH SELFEN DELTA](https://vasp.at/wiki/ELPH_SELFEN_DELTA)

**说明**：Complex imaginary shift to use when computing the self-energy due to electron-phonon coupling.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN DELTA` |
| 类型 | [real array] |
| 默认值 | 0.01 |

## 官方文档

Complex imaginary shift to use when computing the self-energy due to electron-phonon coupling.

> **Mind**: Available as of VASP 6.5.0

---

If the value is set to 0.0 then the tetrahedron method is used to perform the Brillouin zone integrals and evaluate only the imaginary part of the electron self-energy. This is the recommended option for [transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering). A finite value instead replaces the exact tetrahedron integration with a Lorentzian smearing of width ELPH_SELFEN_DELTA around the [Fan self-energy](https://vasp.at/wiki/Electron-phonon_interactions_theory#Electron_self-energy) pole, which can likewise be used for transport calculations.

For [bandgap renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling) since one is mainly interested in the real part of the self-energy due to electron-phonon coupling, a small finite value should be used and a dense **k** point mesh used.

If more than one value is specified, the number of self-energy accumulators is increased such that one exists for each value in this array.
It is possible to compute the self-energy using the tetrahedron method and a finite complex shift in the same run.

### Related tags and articles

- [Bandstructure renormalization](https://vasp.at/wiki/Bandgap_renormalization_due_to_electron-phonon_coupling)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_STATIC](https://vasp.at/wiki/ELPH_SELFEN_STATIC)

---

分类：Electron-phonon_interactions、INCAR tag
