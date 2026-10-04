# ELPH WF REDISTRIBUTE

> 来源：[VASP Wiki · ELPH WF REDISTRIBUTE](https://vasp.at/wiki/ELPH_WF_REDISTRIBUTE)

**说明**：After computing the electronic states, they are redistributed among the CPUs such that the workload to compute the electron self-energy is similar among the different CPUs.

| 字段 | 值 |
| --- | --- |
| 标签 | `ELPH WF REDISTRIBUTE` |
| 类型 | [logical] |
| 默认值 | .FALSE. |

## 官方文档

After computing the electronic states, they are redistributed among the CPUs such that the workload to compute the electron self-energy is similar among the different CPUs.

> **Mind**: Available as of VASP 6.5.0

---

The computational effort for each Kohn–Sham state is first estimated, and then the states are distributed among MPI ranks to balance the workload as evenly as possible.  This redistribution is most relevant when used in combination with `ELPH_SELFEN_IMAG_SKIP = .TRUE.`.

### Related tags and articles

[ELPH_MODE](https://vasp.at/wiki/ELPH_MODE),
[ELPH_SELFEN_IMAG_SKIP](https://vasp.at/wiki/ELPH_SELFEN_IMAG_SKIP),
[ELPH_RUN](https://vasp.at/wiki/ELPH_RUN),
[ELPH_WF_COMM_OPT](https://vasp.at/wiki/ELPH_WF_COMM_OPT),
[ELPH_WF_CACHE_PREFILL](https://vasp.at/wiki/ELPH_WF_CACHE_PREFILL)

---

分类：Electron-phonon_interactions、INCAR tag
