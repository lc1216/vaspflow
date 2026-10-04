# BSEELECTRON

> 来源：[VASP Wiki · BSEELECTRON](https://vasp.at/wiki/BSEELECTRON)

**说明**：sets the coordinates of the fixed electron of the exciton wavefunction

| 字段 | 值 |
| --- | --- |
| 标签 | `BSEELECTRON` |
| 类型 | [real array] |
| 默认值 | — |

## 官方文档

BSEELECTRON sets the coordinates of the fixed electron of the exciton wavefunction

---

If BSEELECTRON is set in a BSE calculation, VASP computes exciton wavefunction for the first [NBSEEIG](https://vasp.at/wiki/NBSEEIG) states.
The coordinates are provided in direct (fractional) coordinates.

When fixing the position of the particle, ensure that it is not fixed exactly at the center of an atom or coincides with a node of the wavefunction. To avoid that, shift the fixed coordinate slightly away from the center of the atom. Furthermore, the wavefunction of the fixed particle is taken at the nearest ${ \mathbf{G} }$-vector, whose exact position is written in the [OUTCAR](https://vasp.at/wiki/OUTCAR) file

```
hole position is fixed at:
```

or

```
electron position is fixed at:
```

### Related tags and sections

[BSEHOLE](https://vasp.at/wiki/BSEHOLE), [NBSEEIG](https://vasp.at/wiki/NBSEEIG), [BSE calculations](https://vasp.at/wiki/BSE_calculations), [Plotting exciton wavefunction](https://vasp.at/wiki/Plotting_exciton_wavefunction)

---

---

分类：Bethe-Salpeter equations、INCAR tag、Many-body perturbation theory
