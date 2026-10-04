# IFC ASR

> 来源：[VASP Wiki · IFC ASR](https://vasp.at/wiki/IFC_ASR)

**说明**：If positive, enforces the acoustic sum rule on the interatomic force constants during an electron-phonon calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `IFC ASR` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

If positive, enforces the acoustic sum rule on the interatomic force constants during an electron-phonon calculation.

> **Mind**: Available as of VASP 6.5.0

---

The matrix of interatomic force constants (IFC) should obey the so-called acoustic sum rule (ASR).
However, due to numerical inaccuracies, it is possible that the ASR is slightly broken in practice.
In such cases, the phonons obtained from the [Fourier interpolation of the IFC matrix](https://vasp.at/wiki/Computing_the_phonon_dispersion_and_DOS) can become imaginary.

By setting `IFC_ASR > 0`, the ASR is explicitly enforced on the IFC matrix via an iterative scheme.
The number of iterations is also given by IFC_ASR.


### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_IGNORE_IMAG_PHONONS](https://vasp.at/wiki/ELPH_IGNORE_IMAG_PHONONS)

---

分类：Electron-phonon_interactions、INCAR tag
