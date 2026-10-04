# ELPH WRITE TEXTVEL

> 来源：[VASP Wiki · ELPH WRITE TEXTVEL](https://vasp.at/wiki/ELPH_WRITE_TEXTVEL)

**说明**：If set, writes the electron group velocities to a human-readable text file.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WRITE TEXTVEL` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

If set, writes the electron group velocities to a [velocity](https://vasp.at/wiki/index.php?title=Velocity&action=edit&redlink=1) human-readable text file.

> **Mind**: Available as of VASP 6.5.0

---

The [velocity](https://vasp.at/wiki/index.php?title=Velocity&action=edit&redlink=1) file contains the following information:

```
# band kpoint spin direction energy(eV)  velocity
 1 1 1 1 e1 vel1
 2 1 1 1 e2 vel2
 ...
 8 1 1 1 e8 vel8
 ...
```

The group velocities are written in ev Å units in cartesian coordinates.
This tag can be used independently of [ELPH_WRITE_HDF5VEL](https://vasp.at/wiki/ELPH_WRITE_HDF5VEL).
The number of bands is the one set by [ELPH_NBANDS](https://vasp.at/wiki/ELPH_NBANDS) which can in some cases be different from [NBANDS](https://vasp.at/wiki/NBANDS).
If both are set, both outputs are written.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [ELPH_WRITE_HDF5VEL](https://vasp.at/wiki/ELPH_WRITE_HDF5VEL)

---

分类：Electron-phonon_interactions、INCAR tag
