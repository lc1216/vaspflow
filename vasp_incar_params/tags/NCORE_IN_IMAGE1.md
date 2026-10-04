# NCORE IN IMAGE1

> 来源：[VASP Wiki · NCORE IN IMAGE1](https://vasp.at/wiki/NCORE_IN_IMAGE1)

**说明**：This tag specifies the number of cores in the first image.

| 字段 | 值 |
| --- | --- |
| 标签 | `NCORE IN IMAGE1` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

This tag specifies the number of cores in the first image.

---

This tag works for two images, specifically, if [VCAIMAGES](https://vasp.at/wiki/VCAIMAGES) is set (this also sets [IMAGES](https://vasp.at/wiki/IMAGES)=2).
[VCAIMAGES](https://vasp.at/wiki/VCAIMAGES) splits the available cores into two groups both working independently in the subdirectories
01 and 02.
The tag NCORE_IN_IMAGE1 defines how many of cores are used for the first image (01). The remainder of the cores is used for the second image (working in the subdirectory 02).

### Related tags and articles

[VCAIMAGES](https://vasp.at/wiki/VCAIMAGES), [IMAGES](https://vasp.at/wiki/IMAGES), [SCALEE](https://vasp.at/wiki/SCALEE)

---

---

分类：Advanced molecular-dynamics sampling、INCAR tag、Parallelization
