# ELPH SELFEN IKPT

> 来源：[VASP Wiki · ELPH SELFEN IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT)

**说明**：Compute the electron self-energy due to electron-phonon for a list of k-points specified by their index in the irreducible Brillouin zone generated from.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN IKPT` |
| 类型 | [real array] |
| 默认值 | All k-points |

## 官方文档

Compute the electron self-energy due to electron-phonon for a list of k-points specified by their index in the irreducible Brillouin zone generated from [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH).

> **Mind**: Available as of VASP 6.5.0

---

For example, to select to compute for 4 different **k** points we specify their index in the [INCAR](https://vasp.at/wiki/INCAR) file

```
```

This tag can be used in combination with
[ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START) and [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP) to select the calculation of the electron-phonon self-energy for a particular set of **k** points and bands.
Instead of specifying the indexes of the **k** points in the irreducible Brillouin zone, one can specify their reduced coordinates with [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS).

Instead of specifying the index of the **k** point appearing the in irreducible Brillouin zone, one can specify the reduced coordinates of the desired k-points using [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS).

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH)

- [ELPH_SELFEN_GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

- [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START)

- [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP)

- [ELPH_SELFEN_KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS)

---

分类：Electron-phonon_interactions、INCAR tag
