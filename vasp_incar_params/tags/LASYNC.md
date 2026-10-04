# LASYNC

> 来源：[VASP Wiki · LASYNC](https://vasp.at/wiki/LASYNC)

**说明**：Controls the overlap in communication.

| 字段 | 值 |
| --- | --- |
| 标签 | `LASYNC` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

Controls the overlap in communication.

---

This might improve performance or degrade it depending on the MPI library and hardware you are running on.
Please do your own testing and compare the runtimes and results before using this tag in production runs.
Compiling VASP using the [-DPROFILING](https://vasp.at/wiki/Precompiler_options#-DPROFILING) precompiler switch provides a detailed timing of the different VASP routines which helps in determining if there is a performance gain.
Please report any issues in the [VASP forum](https://www.vasp.at/forum/).

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LASYNC%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
