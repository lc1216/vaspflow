# NBLOCK FOCK

> 来源：[VASP Wiki · NBLOCK FOCK](https://vasp.at/wiki/NBLOCK_FOCK)

**说明**：Sets the number of orbitals that are processed simultaneously when computing the action of the Fock potential.

| 字段 | 值 |
| --- | --- |
| 标签 | `NBLOCK FOCK` |
| 类型 | [integer] |
| 默认值 | 64 CPU build = 32 GPU build (OpenACC/OpenMP offload)) = OMP_NUM_THREADS CPU build that is compiled with OpenMP support and threading is active ( OMP_NUM_THREADS > 1) |
| 默认值条件 | CPU build → 32；GPU build (OpenACC/OpenMP offload)) → OMP_NUM_THREADS |

## 官方文档

Sets the number of orbitals that are processed simultaneously when computing the action of the Fock potential.

---

Instead of computing the action of the Fock potential on one orbital at a time, up to NBLOCK_FOCK orbitals are gathered and processed at once. This enables the use of matrix-matrix operations rather than matrix-vector operations, which is beneficial for performance on modern hardware.

Tuning NBLOCK_FOCK can significantly affect both the performance and memory consumption of hybrid functional calculations. Especially on GPUs, NBLOCK_FOCK should be tuned carefully to achieve optimal performance.

> **Tip**: On GPU architectures, the optimal value of NBLOCK_FOCK depends strongly on the specific hardware and the number of bands. It is recommended to experiment with values in the range 16-64.

### Related tags and articles

[NSIM](https://vasp.at/wiki/NSIM),
[LHFCALC](https://vasp.at/wiki/LHFCALC),
[AEXX](https://vasp.at/wiki/AEXX),
[HFSCREEN](https://vasp.at/wiki/HFSCREEN),
[NCORE](https://vasp.at/wiki/NCORE),
[NPAR](https://vasp.at/wiki/NPAR),
[KPAR](https://vasp.at/wiki/KPAR),
[PRECFOCK](https://vasp.at/wiki/PRECFOCK)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22NBLOCK_FOCK%22_incategory:%22HowTo%22)

---

分类：Hybrid functionals、INCAR tag、Performance、parallelization
