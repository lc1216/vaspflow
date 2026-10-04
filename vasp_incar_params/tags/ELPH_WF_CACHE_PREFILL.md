# ELPH WF CACHE PREFILL

> 来源：[VASP Wiki · ELPH WF CACHE PREFILL](https://vasp.at/wiki/ELPH_WF_CACHE_PREFILL)

**说明**：Pre-fills the wavefunction cache before the main electron-phonon loop begins.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WF CACHE PREFILL` |
| 类型 | logical |
| 默认值 | .TRUE. |

## 官方文档

Pre-fills the wavefunction cache before the main electron-phonon loop begins.

> **Mind**: Available as of VASP 6.5.0

---


Setting `ELPH_WF_CACHE_PREFILL = .FALSE.` disables pre-filling; wavefunctions are then fetched on demand during the loop. This reduces the upfront communication cost but increases total MPI traffic and is generally slower.

### Related tags and articles

- [ELPH_WF_CACHE_MB](https://vasp.at/wiki/ELPH_WF_CACHE_MB)

- [ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE)

- [ELPH_WF_COMM_OPT](https://vasp.at/wiki/ELPH_WF_COMM_OPT)

---

分类：Electron-phonon_interactions、INCAR tag
