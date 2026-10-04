# NSIM

> 来源：[VASP Wiki · NSIM](https://vasp.at/wiki/NSIM)

**说明**：sets the number of bands that are optimized simultaneously by the RMM-DIIS algorithm. This also controls for the blocked-Davidson at certain places how many orbitals are worked on simultaneously as well as in the calculation of forces. Especially, GPUs benefit from increasing.

| 字段 | 值 |
| --- | --- |
| 标签 | `NSIM` |
| 类型 | [integer] |
| 默认值 | 4 |

## 官方文档

NSIM sets the number of bands that are optimized simultaneously by the RMM-DIIS algorithm. This also controls for the blocked-Davidson at certain places how many orbitals are worked on simultaneously as well as in the calculation of forces. Especially, GPUs benefit from increasing NSIM.

---


### Related tags and articles

[IALGO](https://vasp.at/wiki/IALGO),
[NCORE](https://vasp.at/wiki/NCORE),
[NPAR](https://vasp.at/wiki/NPAR),
[LPLANE](https://vasp.at/wiki/LPLANE),
[LSCALU](https://vasp.at/wiki/LSCALU),
[KPAR](https://vasp.at/wiki/KPAR),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22NSIM%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
