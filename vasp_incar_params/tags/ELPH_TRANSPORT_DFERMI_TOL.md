# ELPH TRANSPORT DFERMI TOL

> 来源：[VASP Wiki · ELPH TRANSPORT DFERMI TOL](https://vasp.at/wiki/ELPH_TRANSPORT_DFERMI_TOL)

**说明**：choose the fraction of the integral weight of the derivative of the Fermi–Dirac distribution that is excluded when defining the energy window for the Onsager coefficients. Must be between 0 and 1, and is only used when 1.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH TRANSPORT DFERMI TOL` |
| 类型 | [real] |
| 默认值 | 1e-6 |

## 官方文档

choose the fraction of the integral weight of the derivative of the Fermi–Dirac distribution that is excluded when defining the energy window for the Onsager coefficients. Must be between 0 and 1, and is only used when [ELPH_TRANSPORT_DRIVER](https://vasp.at/wiki/ELPH_TRANSPORT_DRIVER)=1.

> **Mind**: Available as of VASP 6.5.0

---

Using this parameter, [ELPH_TRANSPORT_EMIN](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN) and [ELPH_TRANSPORT_EMAX](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX) are automatically computed from the chemical potentials and the distribution ${ -\partial f^0/\partial \epsilon }$.
Formally, the integration window ${ [\mu-e,\mu+e] }$ is chosen such that

${
\int_{\mu-e}^{\mu+e} \left(-\frac{\partial f^0}{\partial \epsilon}\right) d\epsilon
= 1 - \alpha,
 }$

where ${ \alpha \equiv }$ ELPH_TRANSPORT_DFERMI_TOL.
This gives

${
e = k_B T \, \ln\!\left(\tfrac{2-\alpha}{\alpha}\right).
 }$

A small value means that only the tails of the derivative of the Fermi-dirac distribution are excluded from the integral.
A large value means that only a small energy window around the chemical potential is used.

The integral is then discretized with a number of energy points set by [TRANSPORT_NEDOS](https://vasp.at/wiki/TRANSPORT_NEDOS) and evaluated using the Simpson's rule.

### Related tags and articles

- [Transport calculations](https://vasp.at/wiki/Transport_coefficients_including_electron-phonon_scattering)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_TRANSPORT](https://vasp.at/wiki/ELPH_TRANSPORT)

- [ELPH_TRANSPORT_DRIVER](https://vasp.at/wiki/ELPH_TRANSPORT_DRIVER)

- [ELPH_TRANSPORT_EMIN](https://vasp.at/wiki/ELPH_TRANSPORT_EMIN)

- [ELPH_TRANSPORT_EMAX](https://vasp.at/wiki/ELPH_TRANSPORT_EMAX)

- [TRANSPORT_NEDOS](https://vasp.at/wiki/TRANSPORT_NEDOS)

---

分类：Electron-phonon_interactions、INCAR tag
