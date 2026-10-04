# ELPH WF CACHE MB

> 来源：[VASP Wiki · ELPH WF CACHE MB](https://vasp.at/wiki/ELPH_WF_CACHE_MB)

**说明**：Maximum memory (in MB) allocated for caching wavefunctions during electron-phonon matrix element calculations.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WF CACHE MB` |
| 类型 | real |
| 默认值 | 1000 |

## 官方文档

Maximum memory (in MB) allocated for caching wavefunctions during electron-phonon matrix element calculations.

> **Mind**: Available as of VASP 6.5.1

---

Electron-phonon matrix elements are sandwiches of the form

${ \langle \psi_{n\mathbf{k}} | \Delta V_{\mathbf{q}} | \psi_{m\mathbf{k}'} \rangle, }$

where ${ \mathbf{k}' = \mathbf{k} + \mathbf{q} }$. Because k-points are distributed across MPI ranks, the wavefunction ${ \psi_{n\mathbf{k}} }$ needed to form the bra may reside on a different rank than the one computing the matrix element. ELPH_WF_CACHE_MB sets the maximum memory (in megabytes) used to cache these remotely fetched wavefunctions locally, avoiding repeated inter-rank MPI communication.

A separate cache for the PAW projections is also sized proportionally to ELPH_WF_CACHE_MB.

The wavefunction cache works together with [ELPH_WF_CACHE_PREFILL](https://vasp.at/wiki/ELPH_WF_CACHE_PREFILL) (default: `.TRUE.`), which pre-populates the cache before the main electron-phonon loop begins. When pre-fill succeeds, almost all subsequent wavefunction accesses are served from the cache without MPI communication.

### Related tags and articles

- [ELPH_WF_CACHE_PREFILL](https://vasp.at/wiki/ELPH_WF_CACHE_PREFILL)

- [ELPH_WF_COMM_OPT](https://vasp.at/wiki/ELPH_WF_COMM_OPT)

- [ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE)

- [ELPH_RUN](https://vasp.at/wiki/ELPH_RUN)

---

分类：Electron-phonon interactions、INCAR tag
