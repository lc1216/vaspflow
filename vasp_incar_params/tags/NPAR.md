# NPAR

> 来源：[VASP Wiki · NPAR](https://vasp.at/wiki/NPAR)

**说明**：determines the number of bands that are treated in parallel. This is a legacy tag; use instead.

| 字段 | 值 |
| --- | --- |
| 标签 | `NPAR` |
| 类型 | [integer] |
| 默认值 | available ranks |

## 官方文档

NPAR determines the number of bands that are treated in parallel. This is a legacy tag; use [NCORE](https://vasp.at/wiki/NCORE) instead.

---

> **Warning**: NCORE is the recommended tag for controlling band-level parallelization and has been available since VASP.5.2.13. It is more intuitive and directly expresses the size of each band group. Only use NPAR if you have a specific reason to prefer it. If both NPAR and NCORE are specified in the INCAR file, NPAR takes precedence.

### Relationship to NCORE

VASP distributes the available MPI ranks into band groups that each work on one band, parallelizing the [FFTs](https://vasp.at/wiki/Energy_cutoff_and_FFT_meshes#FFT_mesh) for that band. For the common case that `IMAGES = 1` and no other algorithm-dependent parallelization (e.g., [NOMEGAPAR](https://vasp.at/wiki/NOMEGAPAR)) is active::

${ \text{available ranks} = \frac{\text{total MPI ranks}}{\text{KPAR}} }$

NPAR sets the number of band groups; [NCORE](https://vasp.at/wiki/NCORE) sets the size of each band group. They are strict inverses:


The default (NPAR = available ranks) is equivalent to `NCORE = 1`: each band is handled by a single rank.

> **Warning**: Setting `NPAR = 1` means all available ranks collaborate on a single band (plane-wave coefficient distribution only). No band parallelization occurs. This is almost always very slow and should be avoided.

> **Tip**: See the optimizing the parallelization page for a step-by-step guide to finding the best parallelization setup for your system, and NCORE for information on how to parallelize over FFTs in particular.

### Related tags and articles

[NCORE](https://vasp.at/wiki/NCORE),
[KPAR](https://vasp.at/wiki/KPAR),
[LPLANE](https://vasp.at/wiki/LPLANE),
[LSCALU](https://vasp.at/wiki/LSCALU),
[NSIM](https://vasp.at/wiki/NSIM),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

[GPU ports of VASP](https://vasp.at/wiki/GPU_ports_of_VASP),
[Combining MPI and OpenMP](https://vasp.at/wiki/Combining_MPI_and_OpenMP),

[Optimizing the parallelization](https://vasp.at/wiki/Optimizing_the_parallelization),
[Parallelization](https://vasp.at/wiki/Parallelization),
[Energy cutoff and FFT meshes](https://vasp.at/wiki/Energy_cutoff_and_FFT_meshes)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22NPAR%22_incategory:%22HowTo%22)

---

分类：INCAR tag、Parallelization、Performance
