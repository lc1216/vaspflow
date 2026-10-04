# RANDOM GENERATOR

> 来源：[VASP Wiki · RANDOM GENERATOR](https://vasp.at/wiki/RANDOM_GENERATOR)

**说明**：Specifies the random-number generator used to initialize the wavefunction (see) for electronic minimization, initialize atomic velocities for molecular dynamics, etc.

| 字段 | 值 |
| --- | --- |
| 标签 | `RANDOM GENERATOR` |
| 类型 | default pcg_32 |
| 默认值 | RANDOM_GENERATOR |

## 官方文档

Specifies the random-number generator used to initialize the wavefunction (see [INIWAV](https://vasp.at/wiki/INIWAV)) for [electronic minimization](https://vasp.at/wiki/Electronic_minimization), initialize atomic velocities for [molecular dynamics](https://vasp.at/wiki/Molecular_dynamics), etc.

---

The random-number generator (RNG) generates a sequence of random numbers, which is initialized by the tag [RANDOM_SEED](https://vasp.at/wiki/RANDOM_SEED). By default the random number generator uses a very stable, compiler and platform independent algorithm. It is based on the work: "Toward a Universal Random Number Generator" by George Marsaglia and Arif Zaman. Florida State University Report: FSU-SCRI-87-50 (1987) and was later modified by F. James and publisheed [[1]](https://vasp.at/wiki/#cite_note-james:rpng:1990-1). This algorithm is programmed in serial, not utilizing any threading or parallelism. For normal system the time to initialize wave functions is negligible, but for large systems with many bands `NBANDS > 1000`, and plane wave coefficients this can take several seconds to minutes.


### Related tags and articles

[RANDOM_SEED](https://vasp.at/wiki/RANDOM_SEED), [INIWAV](https://vasp.at/wiki/INIWAV)

[Workflows that use this tag](https://vasp.at/wiki/Special:Search/%22RANDOM_GENERATOR%22_incategory:%22Howto%22)

### References

- [↑](https://vasp.at/wiki/#cite_ref-james:rpng:1990_1-0) [F. James, Computer Physics Comm. **49**, 329 (1990).](https://doi.org/10.1016/0010-4655(90)90032-V)

---

分类：Calculation setup、INCAR tag
