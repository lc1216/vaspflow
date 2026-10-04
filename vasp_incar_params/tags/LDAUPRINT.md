# LDAUPRINT

> 来源：[VASP Wiki · LDAUPRINT](https://vasp.at/wiki/LDAUPRINT)

**说明**：controls the verbosity of a DFT+U calculation.

| 字段 | 值 |
| --- | --- |
| 标签 | `LDAUPRINT` |
| 类型 | 0 1 |
| 默认值 | 0 |

## 官方文档

LDAUPRINT controls the verbosity of a DFT+U calculation.

---


- LDAUPRINT=1: The spin up and spin down onsite occupancy matrices of the atoms types to which a ${ U }$ is applied are written to the [OUTCAR](https://vasp.at/wiki/OUTCAR) file at each iteration (below "onsite density matrix"). The eigenvalues and eigenvectors of the total (spin up + spin down) onsite matrix is also written (below "occupancies and eigenvectors").

### Related tags and articles

[LDAU](https://vasp.at/wiki/LDAU),
[LDAUTYPE](https://vasp.at/wiki/LDAUTYPE),
[LDAUL](https://vasp.at/wiki/LDAUL),
[LDAUU](https://vasp.at/wiki/LDAUU),
[LDAUJ](https://vasp.at/wiki/LDAUJ),
[LMAXMIX](https://vasp.at/wiki/LMAXMIX)

[Examples that use this tag](https://vasp.at/wiki/Special:Search/%22LDAUPRINT%22_incategory:%22Examples%22)

---

---

分类：DFT+U、Exchange-correlation functionals、INCAR tag、Strongly correlated electrons
