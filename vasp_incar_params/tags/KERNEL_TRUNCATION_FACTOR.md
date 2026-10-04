# KERNEL TRUNCATION/FACTOR

> 来源：[VASP Wiki · KERNEL TRUNCATION/FACTOR](https://vasp.at/wiki/KERNEL_TRUNCATION/FACTOR)

**说明**：Determines the spatial extent of the truncated Coulomb interaction relative to the computational cell dimension along the truncation direction.

| 字段 | 值 |
| --- | --- |
| 标签 | `KERNEL TRUNCATION/FACTOR` |
| 类型 | real |
| 默认值 | $\sqrt{3}$ if KERNEL_TRUNCATION/IDIMENSIONALITY = 0 = 1 if KERNEL_TRUNCATION/IDIMENSIONALITY = 2 |
| 默认值条件 | if → 1 |

## 官方文档

**
Determines the spatial extent of the truncated Coulomb interaction relative to the computational cell dimension along the truncation direction.

---

KERNEL_TRUNCATION/FACTOR defines the cutoff distance of the Coulomb-kernel-truncation boundary. It is expressed as a fraction of the simulation-cell length along the truncated axis (e.g., the surface normal for 2D systems [KERNEL_TRUNCATION/ISURFACE](https://vasp.at/wiki/KERNEL_TRUNCATION/ISURFACE)).

> **Mind**: • If`KERNEL_TRUNCATION/LTRUNCATE = F`, KERNEL_TRUNCATION/FACTOR is ignored. • Available as of VASP.6.5.0.

### Related tags and articles

[KERNEL_TRUNCATION/LTRUNCATE](https://vasp.at/wiki/KERNEL_TRUNCATION/LTRUNCATE),
[KERNEL_TRUNCATION/IDIMENSIONALITY](https://vasp.at/wiki/KERNEL_TRUNCATION/IDIMENSIONALITY),
[KERNEL_TRUNCATION/LCOARSEN](https://vasp.at/wiki/KERNEL_TRUNCATION/LCOARSEN),
[KERNEL_TRUNCATION/IPAD](https://vasp.at/wiki/KERNEL_TRUNCATION/IPAD),
[KERNEL_TRUNCATION/ISURFACE](https://vasp.at/wiki/KERNEL_TRUNCATION/ISURFACE)

---

分类：Electrostatics、INCAR tag
