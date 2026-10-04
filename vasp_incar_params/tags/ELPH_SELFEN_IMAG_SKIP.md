# ELPH SELFEN IMAG SKIP

> 来源：[VASP Wiki · ELPH SELFEN IMAG SKIP](https://vasp.at/wiki/ELPH_SELFEN_IMAG_SKIP)

**说明**：Use the tetrahedron method to skip the computation of electron-phonon matrix elements for which the energy-conserving delta functions are zero.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN IMAG SKIP` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Use the tetrahedron method to skip the computation of electron-phonon matrix elements for which the energy-conserving delta functions are zero.

> **Mind**: Available as of VASP 6.5.0

---

It is strongly recommended to enable this option when only the imaginary part of the electron self-energy (linewidths) are required, for instance in transport or scattering rate calculations.
Using this tag can reduce the computational cost by orders of magnitude, depending on the electronic band structure.

When using this option, it is also recommended to set [ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE) = .TRUE.

### Related tags and articles

[ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE),
[ELPH_SCATTERING_APPROX](https://vasp.at/wiki/ELPH_SCATTERING_APPROX),
[ELPH_RUN](https://vasp.at/wiki/ELPH_RUN),
((TAG|ELPH_SELFEN_G_SKIP}}

---

分类：Electron-phonon_interactions、INCAR tag
