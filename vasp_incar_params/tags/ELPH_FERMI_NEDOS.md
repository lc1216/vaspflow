# ELPH FERMI NEDOS

> 来源：[VASP Wiki · ELPH FERMI NEDOS](https://vasp.at/wiki/ELPH_FERMI_NEDOS)

**说明**：Number of Gauss–Legendre integration points used to evaluate the Fermi–Dirac distribution and determine the electronic Fermi level at finite temperature in the context of electron–phonon (el–ph) coupling calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH FERMI NEDOS` |
| 类型 | [integer] |
| 默认值 | 501 |

## 官方文档

Number of Gauss–Legendre integration points used to evaluate the Fermi–Dirac distribution and determine the electronic Fermi level at finite temperature in the context of electron–phonon (el–ph) coupling calculations.

> **Mind**: Available as of VASP 6.5.0

---

**ELPH_FERMI_NEDOS** plays the same role as [EFERMI_NEDOS](https://vasp.at/wiki/EFERMI_NEDOS), but specifically in the context of electron-phonon coupling calculations.
It defines the number of points in the Gauss–Legendre grid used when integrating the Fermi–Dirac distribution to determine the Fermi level within the el–ph workflow.

Larger values yield more accurate Fermi–Dirac occupations and energy derivatives, particularly at low temperatures or when evaluating sharp features in the electronic density of states near the Fermi energy.
A short convergence test is recommended for systems with narrow bands or strong temperature dependence in el–ph properties.

For details of the numerical integration scheme, see [EFERMI_NEDOS](https://vasp.at/wiki/EFERMI_NEDOS).

### Related tags and articles

- [EFERMI_NEDOS](https://vasp.at/wiki/EFERMI_NEDOS)

- [TRANSPORT_NEDOS](https://vasp.at/wiki/TRANSPORT_NEDOS)

- [ISMEAR](https://vasp.at/wiki/ISMEAR)

- [Transport coefficients including electron-phonon scattering](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [Smearing technique](https://vasp.at/wiki/Smearing_technique)

---

分类：Electron-phonon interactions、Electronic occupancy、INCAR tag
