# ELPH WF COMM OPT

> 来源：[VASP Wiki · ELPH WF COMM OPT](https://vasp.at/wiki/ELPH_WF_COMM_OPT)

**说明**：Selects the MPI communication pattern used to exchange orbitals between different MPI ranks.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WF COMM OPT` |
| 类型 | [integer] |
| 默认值 | 0 |

## 官方文档

Selects the MPI communication pattern used to exchange orbitals between different MPI ranks.

> **Mind**: Available as of VASP 6.5.0

---

The available options are:

- **0** — Use two-sided MPI communication (default)

- **1** — Use one-sided MPI communication

Some MPI libraries have shown instability or performance issues when using one-sided communication.

### Related tags and articles

- [ELPH_WF_CACHE_PREFILL](https://vasp.at/wiki/ELPH_WF_CACHE_PREFILL)

- [ELPH_WF_REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE)

---

分类：Electron-phonon_interactions、INCAR tag
