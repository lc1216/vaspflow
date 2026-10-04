# ELPH WRITE HDF5VEL

> 来源：[VASP Wiki · ELPH WRITE HDF5VEL](https://vasp.at/wiki/ELPH_WRITE_HDF5VEL)

**说明**：If set, writes the electron group velocities to the file.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WRITE HDF5VEL` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

If set, writes the electron group velocities to the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file.

> **Mind**: Available as of VASP 6.5.0

---

The dataset is stored in the [vaspout.h5](https://vasp.at/wiki/Vaspout.h5) file

```
 $ h5ls -r vaspout.h5 | grep velocity
 /results/electron_phonon/electrons/velocity Dataset {3, 1, 20, 8}
```

The group velocities are written in ev Å units in cartesian coordinates.
This tag can be used independently of [ELPH_WRITE_TEXTVEL](https://vasp.at/wiki/ELPH_WRITE_TEXTVEL).
The number of bands is the one set by [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS) which can in some cases be different from [NBANDS](https://vasp.at/wiki/NBANDS).
If both are set, both outputs are written.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_WRITE_TEXTVEL](https://vasp.at/wiki/ELPH_WRITE_TEXTVEL)

---

分类：Electron-phonon_interactions、INCAR tag
