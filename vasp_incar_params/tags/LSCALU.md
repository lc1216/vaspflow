# LSCALU

> 来源：[VASP Wiki · LSCALU](https://vasp.at/wiki/LSCALU)

**说明**：switches on the parallel LU decomposition (using scaLAPACK) in the orthonormalization of the wave functions.

| 字段 | 值 |
| --- | --- |
| 标签 | `LSCALU` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

LSCALU switches on the parallel LU decomposition (using scaLAPACK) in the orthonormalization of the wave functions.

---

Provided, of course, [LSCALAPACK](https://vasp.at/wiki/LSCALAPACK)=.TRUE. and VASP was compiled with scaLAPACK support ([precompiler flag](https://vasp.at/wiki/Precompiler_flags): -DscaLAPACK).

In many cases, the scaLAPACK LU decomposition based is *slower* than the serial LU decomposition (compare the timing ORTHCH in the respective [OUTCAR](https://vasp.at/wiki/OUTCAR) files). Hence the default is LSCALU=.FALSE.
(subspace rotations, however, are still done using scaLAPACK).

### Related tags and articles

[NPAR](https://vasp.at/wiki/NPAR),
[NCORE](https://vasp.at/wiki/NCORE),
[LPLANE](https://vasp.at/wiki/LPLANE),
[NSIM](https://vasp.at/wiki/NSIM),
[KPAR](https://vasp.at/wiki/KPAR),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LSCALU%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、Performance、parallelization
