# IMAGE 1

> 来源：[VASP Wiki · IMAGE 1](https://vasp.at/wiki/IMAGE_1)

**说明**：Group settings for calculations using.

| 字段 | 值 |
| --- | --- |
| 标签 | `IMAGE 1` |
| 类型 | block construct |
| 默认值 | None |

## 官方文档

Group [INCAR](https://vasp.at/wiki/INCAR) settings for calculations using [IMAGES](https://vasp.at/wiki/IMAGES).

---

IMAGE_1 defines the [INCAR](https://vasp.at/wiki/INCAR) settings used for a calculation in an image calculation, e.g., `01` for [nudged elastic band](https://vasp.at/wiki/Nudged_elastic_bands) calculations, [parallel tempering](https://vasp.at/wiki/LTEMPER), and [thermodynamic integration](https://vasp.at/wiki/VCAIMAGES), cf. [IMAGES](https://vasp.at/wiki/IMAGES) for use cases of the tag.

> **Important**: Replace `_1`, `_2`, ... with the desired image index (the same index VASP uses for the per-image subdirectories `01`, `02`, ...). The number of usable indices is bounded by IMAGES.

### Related tags and articles

[IMAGES](https://vasp.at/wiki/IMAGES), [NCORE_IN_IMAGE1](https://vasp.at/wiki/NCORE_IN_IMAGE1), [IMAGES](https://vasp.at/wiki/IMAGES), [VCAIMAGES](https://vasp.at/wiki/VCAIMAGES)

### References

---

分类：Advanced molecular-dynamics sampling、INCAR tag
