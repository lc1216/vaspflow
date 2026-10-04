# LSCALAPACK

> 来源：[VASP Wiki · LSCALAPACK](https://vasp.at/wiki/LSCALAPACK)

**说明**：controls the use of scaLAPACK.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCALAPACK` |
| 类型 | [logical] |
| 默认值 | .TRUE. if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) = .FALSE. otherwise |
| 默认值条件 | if VASP is compiled with scaLAPACK support (precompiler flag -DscaLAPACK) → .FALSE. |

## 官方文档

LSCALAPACK controls the use of scaLAPACK.

---


The use of scaLAPACK for the LU decomposition in the orthonormalization of the wave functions may be independently switched off ([LSCALU](https://vasp.at/wiki/LSCALU)=.FALSE.).

### Related tags and articles

[NPAR](https://vasp.at/wiki/NPAR),
[NCORE](https://vasp.at/wiki/NCORE),
[LPLANE](https://vasp.at/wiki/LPLANE),
[NSIM](https://vasp.at/wiki/NSIM),
[KPAR](https://vasp.at/wiki/KPAR),
[LSCALU](https://vasp.at/wiki/LSCALU),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSCALAPACK%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
