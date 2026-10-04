# ELPH SELFEN BAND STOP KP

> 来源：[VASP Wiki · ELPH SELFEN BAND STOP KP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP_KP)

**说明**：Index of the last $k'$ band included in the electron self-energy sum; -1 uses all bands up to, and -2 activates automatic determination based on energy conservation.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN BAND STOP KP` |
| 类型 | [integer] |
| 默认值 | -1 |

## 官方文档

Index of the last ${ k' }$ band included in the electron self-energy sum; -1 uses all bands up to [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS), and -2 activates automatic determination based on energy conservation.

> **Mind**: Available as of VASP 6.6.0

---

The Fan-Migdal self-energy involves a sum over intermediate scattering states at ${ k' = k + q }$:

${ \Sigma^{\text{FM}}_{n\mathbf{k}}(T) = \frac{1}{N_q}\sum_{m\nu\mathbf{q}} |g_{mn\mathbf{k},\nu\mathbf{q}}|^2 \left[\frac{\cdots}{\varepsilon_{n\mathbf{k}} - \varepsilon_{m\mathbf{k}+\mathbf{q}} \pm \omega_{\nu\mathbf{q}} + i\delta}\right] }$

[ELPH_SELFEN_BAND_START_KP](https://vasp.at/wiki/ELPH_SELFEN_BAND_START_KP) and ELPH_SELFEN_BAND_STOP_KP control the range of band indices ${ m }$ (at ${ k' }$) included in this sum.
This is distinct from [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START) and [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP), which select the bands ${ v }$ at ${ k }$for which the self-energy is computed.

The following values are accepted:

- `-1` (default): include all bands up to [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS).

- `-2`: determine the upper bound automatically from energy conservation. Only ${ k' }$ bands whose eigenvalues fall within ±ωmax of the target ${ k }$ bands are included, where ωmax is the maximum phonon energy. This can significantly reduce the cost when [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS) is large.

- Positive integer: use the specified band index as the upper bound.

Setting both [ELPH_SELFEN_BAND_START_KP](https://vasp.at/wiki/ELPH_SELFEN_BAND_START_KP) and ELPH_SELFEN_BAND_STOP_KP to `-2` is recommended when a large number of bands is required for convergence but most of them lie far from the relevant energy window.

### Related tags and articles

- [ELPH_SELFEN_BAND_START_KP](https://vasp.at/wiki/ELPH_SELFEN_BAND_START_KP)

- [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP)

- [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

---

分类：Electron-phonon_interactions、INCAR tag
