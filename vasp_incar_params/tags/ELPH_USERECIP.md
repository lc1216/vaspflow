# ELPH USERECIP

> 来源：[VASP Wiki · ELPH USERECIP](https://vasp.at/wiki/ELPH_USERECIP)

**说明**：Computes electron-phonon matrix elements in reciprocal space instead of real space.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH USERECIP` |
| 类型 | logical |
| 默认值 | .FALSE. |

## 官方文档

Computes electron-phonon matrix elements in reciprocal space instead of real space.

> **Mind**: Available as of VASP 6.6.0

---

The electron-phonon matrix element

${ \langle \psi_{n\mathbf{k}} | \Delta V_{\mathbf{q}} | \psi_{m\mathbf{k}'} \rangle }$


**Automatic activation for meta-GGAs.** When a meta-GGA functional is used, VASP sets `ELPH_USERECIP = .TRUE.` automatically. This is required because the kinetic-energy density contribution to the electron-phonon potential is non-local in real space and can only be evaluated in reciprocal space.

**Band structure renormalization.** The reciprocal-space path can also be beneficial for calculations where the number of bra k-points (${ n_\mathbf{k} }$) is much smaller than the number of ket k-points (${ n_{\mathbf{k}'} }$), such as band structure renormalization along high-symmetry lines. In this case the real-space path would require an FFT for each bra state, whereas the reciprocal-space path works directly with the stored plane-wave coefficients and avoids these transforms.

### Related tags and articles

- [ELPH_USEBLAS](https://vasp.at/wiki/ELPH_USEBLAS)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

---

分类：Electron-phonon interactions、INCAR tag
