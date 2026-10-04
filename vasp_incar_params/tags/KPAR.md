# KPAR

> 来源：[VASP Wiki · KPAR](https://vasp.at/wiki/KPAR)

**说明**：determines the number of k-points that are to be treated in parallel (available as of VASP.5.3.2). Also, is used as parallelization tag for Laplace transformed MP2 calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `KPAR` |
| 类型 | [integer] |
| 默认值 | 1 |

## 官方文档

KPAR determines the number of **k**-points that are to be treated in parallel (available as of VASP.5.3.2). Also, KPAR is used as parallelization tag for [Laplace transformed MP2 calculations](https://vasp.at/wiki/LTMP2_-_Tutorial).

---

VASP currently offers parallelization and data distribution over bands and/or over plane wave coefficients (see [NCORE](https://vasp.at/wiki/NCORE) and [NPAR](https://vasp.at/wiki/NPAR)), and as of VASP.5.3.2, parallelization over **k**-points.
To obtain high efficiency on massively parallel systems or modern multi-core machines, it is strongly recommended to use all at the same time. Most algorithms work with any data distribution (except for the single band conjugated gradient, which is considered to be obsolete).

The set of **k**-points is distributed over KPAR groups of compute cores, in a round-robin fashion.
This means that a group of *N*=(# of cores/KPAR) compute cores together work on an individual **k**-point (choose KPAR such that it is an integer divisor of the total number of cores).
Within this group of *N* cores that share the work on an individual **k**-point, the usual parallelism over bands and/or plane wave coefficients applies (as set by means of the [NCORE](https://vasp.at/wiki/NCORE) and [NPAR](https://vasp.at/wiki/NPAR) tags).

This is especially powerful for reducing MPI communication. In electronic minimizations, MPI communication mainly occurs between ranks working on the same **k**-point. Hence, dividing ranks into groups that each handle separate **k**-points greatly reduces MPI communication. This is particularly important for the blocked-Davidson algorithm [ALGO](https://vasp.at/wiki/ALGO)=Normal, and less so for [ALGO](https://vasp.at/wiki/ALGO)=Fast or [ALGO](https://vasp.at/wiki/ALGO)=VeryFast.


> **Mind**: The data is not distributed additionally over k-points.

> **Important**: KPAR becomes obsolete if LMP2LT or LSMP2LT are set and specifies the number of plane-waves treated in parallel, see here for more information.

### Related tags and articles

[NCORE](https://vasp.at/wiki/NCORE),
[NPAR](https://vasp.at/wiki/NPAR),
[LPLANE](https://vasp.at/wiki/LPLANE),
[LSCALU](https://vasp.at/wiki/LSCALU),
[NSIM](https://vasp.at/wiki/NSIM),
[LSCALAPACK](https://vasp.at/wiki/LSCALAPACK),
[LSCAAWARE](https://vasp.at/wiki/LSCAAWARE),
[LSMP2LT](https://vasp.at/wiki/LSMP2LT),
[LMP2LT](https://vasp.at/wiki/LMP2LT)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22KPAR%22_incategory:%22Examples%22)

---

---

分类：INCAR tag、MP2、Performance、parallelization
