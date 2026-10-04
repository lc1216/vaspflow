# KERNEL TRUNCATION/ISURFACE

> 来源：[VASP Wiki · KERNEL TRUNCATION/ISURFACE](https://vasp.at/wiki/KERNEL_TRUNCATION/ISURFACE)

**说明**：Specifies the non-periodic dimension when performing calculations with the Coulomb-kernel-truncation method for 2D materials.

| 字段 | 值 |
| --- | --- |
| 标签 | `KERNEL TRUNCATION/ISURFACE` |
| 类型 | 1 2 3 |
| 默认值 | KERNEL_TRUNCATION/ISURFACE |

## 官方文档

Specifies the non-periodic dimension when performing calculations with the Coulomb-kernel-truncation method for [2D materials](https://vasp.at/wiki/2D_materials).

---

When performing Coulomb-kernel truncation (`KERNEL_TRUNCATION/LTRUNCATE = T`) with `KERNEL_TRUNCATION/IDIMENSIONALITY = 2`, KERNEL_TRUNCATION/ISURFACE specifies which direction is non-periodic.

> **Mind**: • IF `KERNEL_TRUNCATION/LTRUNCATE = F`, all other KERNEL_TRUNCATION tags including KERNEL_TRUNCATION/ISURFACE are ignored. • Available as of VASP.6.5.0.

### Related tags and articles

[KERNEL_TRUNCATION/LTRUNCATE](https://vasp.at/wiki/KERNEL_TRUNCATION/LTRUNCATE),
[KERNEL_TRUNCATION/LCOARSEN](https://vasp.at/wiki/KERNEL_TRUNCATION/LCOARSEN),
[KERNEL_TRUNCATION/IDIMENSIONALITY](https://vasp.at/wiki/KERNEL_TRUNCATION/IDIMENSIONALITY),
[KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD),
[KERNEL_TRUNCATION/FACTOR](https://vasp.at/wiki/KERNEL_TRUNCATION/FACTOR)

---

分类：2D materials、Electrostatics、INCAR tag
