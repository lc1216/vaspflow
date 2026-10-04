# ELPH KSPACING

> 来源：[VASP Wiki · ELPH KSPACING](https://vasp.at/wiki/ELPH_KSPACING)

**说明**：The tag determines the k point mesh if the file is not present.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH KSPACING` |
| 类型 | [real] |
| 默认值 | 0.5 |

## 官方文档

The tag ELPH_KSPACING determines the **k** point mesh if the [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH) file
is not present.

> **Mind**: Available as of VASP 6.5.0

---

For additional details of how the **k** point mesh is generated, see the documentation of the [KSPACING](https://vasp.at/wiki/KSPACING) tag.

### Related tags and articles

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

- [KPOINTS_ELPH](https://vasp.at/wiki/KPOINTS_ELPH)

- [KPOINTS_OPT_MODE](https://vasp.at/wiki/KPOINTS_OPT_MODE)

---

分类：Electron-phonon_interactions、INCAR tag
