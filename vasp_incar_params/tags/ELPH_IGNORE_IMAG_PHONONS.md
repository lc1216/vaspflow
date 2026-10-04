# ELPH IGNORE IMAG PHONONS

> 来源：[VASP Wiki · ELPH IGNORE IMAG PHONONS](https://vasp.at/wiki/ELPH_IGNORE_IMAG_PHONONS)

**说明**：If enabled, VASP ignores imaginary phonon frequencies during electron-phonon calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH IGNORE IMAG PHONONS` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

If enabled, VASP ignores imaginary phonon frequencies during electron-phonon calculations.

> **Mind**: Available as of VASP 6.5.0

---

Imaginary phonon frequencies are often a sign that the system in question is not well-converged or not well-described by the simulation.
In this case, the system should first be properly converged until stable (real) phonons are obtained.

> **Mind**: Imaginary phonon frequencies can also appear at phase transitions or other lattice instabilities. However, for perturbative electron-phonon calculations, you should always choose a stable equilibrium structure.

If imaginary phonon frequencies are encountered during an electron-phonon calculation, VASP simply stops.
This can be useful since even a stable system can sometimes exhibit small imaginary phonon frequencies around the ${ \Gamma }$-point due to numerical inaccuracies.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [IFC_ASR](https://vasp.at/wiki/IFC_ASR)

- [ELPH_SELFEN_FAN](https://vasp.at/wiki/ELPH_SELFEN_FAN)

- [ELPH_SELFEN_DW](https://vasp.at/wiki/ELPH_SELFEN_DW)

---

分类：Electron-phonon_interactions、INCAR tag
