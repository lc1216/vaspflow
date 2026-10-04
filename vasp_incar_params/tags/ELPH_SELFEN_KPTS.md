# ELPH SELFEN KPTS

> 来源：[VASP Wiki · ELPH SELFEN KPTS](https://vasp.at/wiki/ELPH_SELFEN_KPTS)

**说明**：Computes the electron self-energy due to electron-phonon for a list of k-points specified by their fractional coordinates.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH SELFEN KPTS` |
| 类型 | [real array] |
| 默认值 | All k-points |

## 官方文档

Computes the electron self-energy due to electron-phonon for a list of k-points specified by their fractional coordinates.

> **Mind**: Available as of VASP 6.5.0

---

For example, to select 4 different **k**-points we specify their coordinates in the [INCAR](https://vasp.at/wiki/INCAR) file

```
  0.0  0.0  0.0 \
  0.5  0.5  0.0 \
  0.5  0.5  0.0 \
  0.5  0.75 0.25
```

The matching of the user input coordinates with the ones generated from the [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH) file in VASP is done by looking at the closest point in the full Brillouin zone, which is then mapped to the point in the irreducible Brillouin zone.
The user should always check whether the matching found and reported in the [OUTCAR](https://vasp.at/wiki/OUTCAR) is correct.

This tag can be used in combination with [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START) and [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP) to select the calculation of the electron-phonon self-energy for a particular set of **k** points and bands.

Instead of specifying the reduced coordinates, one can specify the index of the **k** point appearing the in irreducible Brillouin zone list using [ELPH_SELFEN_IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT).

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH)

- [ELPH_SELFEN_GAPS](https://vasp.at/wiki/ELPH_SELFEN_GAPS)

- [ELPH_SELFEN_BAND_START](https://vasp.at/wiki/ELPH_SELFEN_BAND_START)

- [ELPH_SELFEN_BAND_STOP](https://vasp.at/wiki/ELPH_SELFEN_BAND_STOP)

- [ELPH_SELFEN_IKPT](https://vasp.at/wiki/ELPH_SELFEN_IKPT)

---

分类：Electron-phonon_interactions、INCAR tag
