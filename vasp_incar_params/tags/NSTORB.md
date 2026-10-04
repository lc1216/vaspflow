# NSTORB

> 来源：[VASP Wiki · NSTORB](https://vasp.at/wiki/NSTORB)

**说明**：specifies the number of stochastic orbitals per cycle in the stochastic MP2 algorithm.

| 字段 | 值 |
| --- | --- |
| 标签 | `NSTORB` |
| 类型 | [integer] |
| 默认值 | -1 |

## 官方文档

NSTORB specifies the number of stochastic orbitals per cycle in the stochastic MP2 algorithm.

---

NSTORB defines the number of stochastic orbitals per cycle, i.e., the number of stochastic orbitals that define one stochastic sample. If the sample is not large enough, the calculations are repeated until the accuracy, defined by ESTOP, is reached.

As a rule of thumb, we recommend setting

${
 }$

See [here](https://vasp.at/wiki/Stochastic_LTMP2) for a small tutorial on stochastic Laplace transformed MP2 calculations.

### Related tags and articles

[NOMEGA](https://vasp.at/wiki/NOMEGA),
[ESTOP](https://vasp.at/wiki/ESTOP),
[LSMP2LT](https://vasp.at/wiki/LSMP2LT),
[LMP2LT](https://vasp.at/wiki/LMP2LT),
[NBANDS](https://vasp.at/wiki/NBANDS),
[KPAR](https://vasp.at/wiki/KPAR),
[ALGO](https://vasp.at/wiki/ALGO)

---

---

分类：INCAR tag、MP2、Many-body perturbation theory
