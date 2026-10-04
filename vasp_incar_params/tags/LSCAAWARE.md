# LSCAAWARE

> 来源：[VASP Wiki · LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

**说明**：controls the distribution of the Hamilton matrix.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCAAWARE` |
| 类型 | [logical] |
| 默认值 | .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) = .FALSE. otherwise |
| 默认值条件 | if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) → .FALSE. |

## 官方文档

LSCAAWARE controls the distribution of the Hamilton matrix.

---

For LSCAAWARE=.FALSE., each MPI ranks allocates the complete Hamiltonain. In both cases [LSCALAPACK](https://vasp.at/wiki/LSCALAPACK) decides if ScaLAPACK routines are used for diagonalization.

### Related tags and articles

[NPAR](https://vasp.at/wiki/NPAR),
[NCORE](https://vasp.at/wiki/NCORE),
[LPLANE](https://vasp.at/wiki/LPLANE),
[NSIM](https://vasp.at/wiki/NSIM),
[KPAR](https://vasp.at/wiki/KPAR),
[LSCALU](https://vasp.at/wiki/LSCALU),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSCAAWARE%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
