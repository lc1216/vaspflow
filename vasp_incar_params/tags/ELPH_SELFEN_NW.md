# ELPH SELFEN NW

> 来源：[VASP Wiki · ELPH SELFEN NW](https://vasp.at/wiki/ELPH_SELFEN_NW)

**说明**：Number of energies to use when computing the phonon-induced electron self-energy.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN NW` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

Number of energies to use when computing the phonon-induced electron self-energy.

> **Mind**: Available as of VASP 6.5.0

---

The electron self-energy, ${ \Sigma_{n \mathbf{k}}(\omega) }$, depends on the frequency ${ \omega }$ (or energy ${ \hbar \omega }$).
ELPH_SELFEN_NW controls the number and location of frequencies when computing the self-energy in the following way:

`ELPH_SELFEN_NW > 0`

The self-energy is computed at ELPH_SELFEN_NW equally spaced energies between ${ \varepsilon_{n \mathbf{k}} - \frac{1}{2} E^{\text{W}} }$ and ${ \varepsilon_{n \mathbf{k}} + \frac{1}{2} E^{\text{W}} }$. The interval is centered around each Kohn-Sham eigenvalue, ${ \varepsilon_{n \mathbf{k}} }$, and its width, ${ E^{\text{W}} }$, is controlled via [ELPH_SELFEN_WRANGE](https://vasp.at/wiki/ELPH_SELFEN_WRANGE). If ELPH_SELFEN_NW is an even number, it is automatically increased by one so that the center-most energy in each interval always coincides with the corresponding Kohn-Sham eigenvalue.

`ELPH_SELFEN_NW < 0`

The self-energy is computed at |ELPH_SELFEN_NW| equally spaced energies between ${ \varepsilon^{\text{min}}_{\mathbf{k}} - \frac{1}{2} E^{\text{W}} }$ and ${ \varepsilon^{\text{max}}_{\mathbf{k}} + \frac{1}{2} E^{\text{W}} }$, where ${ \varepsilon^{\text{min}}_{\mathbf{k}} }$ and ${ \varepsilon^{\text{max}}_{\mathbf{k}} }$ are the minimum and maximum Kohn-Sham eigenvalues of the calculation, respectively. Once again, ${ E^{\text{W}} }$ is controlled via [ELPH_SELFEN_WRANGE](https://vasp.at/wiki/ELPH_SELFEN_WRANGE) and allows to extend the interval in both directions.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

- [ELPH_SELFEN_WRANGE](https://vasp.at/wiki/ELPH_SELFEN_WRANGE)

---

分类：Electron-phonon_interactions、INCAR tag
